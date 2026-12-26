#!/usr/bin/env python3
"""Validate MuseSkills and build reproducible skill archives.

Usage:
    python3 build_skills.py --check   # validate only
    python3 build_skills.py           # validate and build dist/<skill>.zip

Validation fails when:
- a skill folder has no SKILL.md, or its frontmatter is missing, unclosed
  or not a plain list of key: value settings;
- the frontmatter name does not match the folder name, or breaks the format
  (lowercase letters, digits and hyphens, at most 64 characters);
- the description is missing or longer than 1024 characters;
- a skill has no human README.md, or the README does not declare a
  portability label and the data levels;
- a bundled .json file is not valid JSON;
- a text file contains a personal-data pattern: an entry from the local
  denylist (see below), a personal absolute path, an email address, or a
  secret-shaped string;
- a skill mentions a Muse capability (Space, messaging channel, scheduled
  job, device calendar) without declaring it in its portability label or
  prerequisites;
- a skill does not carry the output quality core, word for word as written
  in explain-clearly, between the output-core markers: selective install
  must never lose the minimum output contract;
- a catalog item declares an enhanced_by relation that is not a list of
  known item ids, names itself, or duplicates a hard dependency;
- the generalisation method is not codified where it must live: WORKFLOW.md
  without the classified loss inventory, equivalence evals, double review
  gate and recreation-from-zero closing gate; a pull request template
  without the generalisation gate checkboxes; or a catalog item without a
  provenance note carrying its Generalisation inventory summary (counts
  with zero unclassified and a recreation outcome, or an explicit legacy
  status). The validator enforces the structure; the equivalence reviewer
  enforces that the counts are true against the local source.

The denylist is a local file that is never published, because the list
itself would contain the data it protects. Point MUSESKILLS_DENYLIST at it,
or place it next to this repository as musesskills-local/denylist.txt.
One entry per line; blank lines and lines starting with # are ignored.
Matching is case-insensitive on word boundaries. The author's public
attribution lines and the LICENSE file are allowlisted.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILLS_DIR = ROOT / "skills"
DIST_DIR = ROOT / "dist"

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PERSONAL_PATH_RES = [
    re.compile(r"/home/[a-z][a-z0-9_-]*/"),
    re.compile(r"/Users/[A-Za-z][A-Za-z0-9_-]*/"),
    re.compile(r"[A-Za-z]:\\Users\\"),
    re.compile(r"/" + r"root/"),
    re.compile(r"~/" + r"workspace/"),
]
SECRET_RES = [
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-(?:proj-)?[A-Za-z0-9_-]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"(?i)\b(password|api[_-]?key|secret)\s*[:=]\s*\S{8,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"(?i)\b(api[_-]?key|access[_-]?token|password)\s*[:=]\s*['\"][^'\"]{8,}['\"]"),
]
CAPABILITY_KEYWORDS = [
    "space template",
    "whatsapp",
    "telegram",
    "scheduled job",
    "cron job",
    "device calendar",
    "phone calendar",
]
PORTABILITY_LABELS = ("muse only", "portable core", "portable")
ALLOWLIST_SUBSTRINGS = ("Stefano Zaghi", "StefanoZaghi1987")
TEXT_SUFFIXES = None  # every file is scanned: lint perimeter equals archive perimeter
SKIP_DIRS = {".git", "dist", "__pycache__"}


def load_denylist() -> list[str]:
    candidates = []
    env = os.environ.get("MUSESKILLS_DENYLIST")
    if env:
        if not Path(env).is_file():
            raise SystemExit(
                f"MUSESKILLS_DENYLIST points to a missing file: {env}")
        candidates.append(Path(env))
    candidates.append(ROOT.parent / "musesskills-local" / "denylist.txt")
    for path in candidates:
        if path.is_file():
            entries = []
            for line in path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    entries.append(line)
            if not entries:
                # A denylist that exists but names nothing (empty, or
                # comments only) must never pass as a green check: the
                # personal-data lint would be silently disabled.
                raise SystemExit(
                    "Denylist file exists but contains no entries "
                    "(empty or comments only); refusing to validate "
                    "with the personal-data check disabled."
                )
            return entries
    print(
        "Warning: no local denylist found; personal-data check is partial "
        "(email, personal paths and secret shapes only)."
    )
    return []


def parse_frontmatter(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    data: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return data
        if not line.strip():
            continue
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not match:
            return None
        if match.group(1) in data:
            return None
        value = match.group(2).strip().strip('"').strip("'")
        data[match.group(1)] = value
    return None


def iter_text_files() -> list[Path]:
    files = []
    for path in sorted(ROOT.rglob("*")):
        rel_parts = path.relative_to(ROOT).parts
        if (len(rel_parts) > 1 and rel_parts[0] in SKIP_DIRS) or "__pycache__" in rel_parts or path.suffix == ".pyc":
            continue
        if path.is_file() and not path.is_symlink():
            files.append(path)
    return files


def check_symlinks(errors: list[str]) -> None:
    """No symlink may hide inside an item: archives refuse them, so
    --check refuses them too instead of skipping them in the lint."""
    for path in sorted(ROOT.rglob("*")):
        rel_parts = path.relative_to(ROOT).parts
        if (len(rel_parts) > 1 and rel_parts[0] in SKIP_DIRS) or "__pycache__" in rel_parts:
            continue
        if path.is_symlink():
            errors.append(
                f"{path.relative_to(ROOT)}: symlink inside the repository; "
                "archives refuse symlinks, so validation does too"
            )


def check_personal_data(errors: list[str]) -> None:
    denylist = load_denylist()
    deny_res = []
    for entry in denylist:
        left = r"\b" if entry[:1].isalnum() else ""
        right = r"\b" if entry[-1:].isalnum() else ""
        deny_res.append((entry, re.compile(left + re.escape(entry) + right, re.IGNORECASE)))
    for path in iter_text_files():
        raw = path.read_bytes()
        text = raw.decode("utf-8", errors="replace")
        if b"\x00" in raw[:4096]:
            text += "\n" + raw.decode("utf-16", errors="replace")
        rel = path.relative_to(ROOT)
        text = str(rel) + "\n" + text
        for lineno, line in enumerate(text.splitlines(), start=1):
            for allowed in ALLOWLIST_SUBSTRINGS:
                line = line.replace(allowed, "")
            for entry, pattern in deny_res:
                if pattern.search(line):
                    errors.append(
                        f"{rel}:{lineno}: denylisted personal data ({entry!r})"
                    )
            if EMAIL_RE.search(line):
                errors.append(f"{rel}:{lineno}: email address")
            for pattern in PERSONAL_PATH_RES:
                if pattern.search(line):
                    errors.append(f"{rel}:{lineno}: personal absolute path")
                    break
            for pattern in SECRET_RES:
                if pattern.search(line):
                    errors.append(f"{rel}:{lineno}: secret-shaped string")
                    break


def check_json(errors: list[str]) -> None:
    for path in sorted(ROOT.rglob("*.json")):
        rel_parts = path.relative_to(ROOT).parts
        if (len(rel_parts) > 1 and rel_parts[0] in SKIP_DIRS) or "__pycache__" in rel_parts or path.suffix == ".pyc":
            continue
        rel = path.relative_to(ROOT)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            errors.append(f"{rel}: invalid JSON ({exc})")
            continue
        if rel.parts[-2:] == ("evals", "cases.json"):
            if not isinstance(data, list) or not data:
                errors.append(f"{rel}: eval cases must be a non-empty list")
            else:
                ids = [case.get("id") for case in data if isinstance(case, dict)]
                if (len(ids) != len(data)
                        or not all(isinstance(i, str) and i.strip() for i in ids)
                        or len(set(ids)) != len(ids)):
                    errors.append(f"{rel}: eval case ids must be non-empty strings and unique")
                for case in data:
                    expect = case.get("expect") if isinstance(case, dict) else None
                    prompt = case.get("prompt") if isinstance(case, dict) else None
                    if (not isinstance(case, dict)
                            or not isinstance(prompt, str) or not prompt.strip()
                            or not isinstance(expect, list) or not expect
                            or not all(isinstance(item, str) and item.strip()
                                       for item in expect)):
                        errors.append(f"{rel}: every eval case needs a prompt and non-empty expect list")
                        break
        if rel.as_posix() == "automations/repository-watch/config.example.json":
            if not isinstance(data, dict):
                errors.append(f"{rel}: top level must be an object")
                data = {}
            canonical = data.get("canonical_prompt", {})
            if not isinstance(canonical, dict):
                errors.append(f"{rel}: canonical_prompt must be an object")
                canonical = {}
            if canonical.get("read_each_run") is not True:
                errors.append(f"{rel}: canonical_prompt.read_each_run must be true")
            for key in ("canonical_prompt", "decided_boundaries_archive"):
                section = data.get(key, {})
                if not isinstance(section, dict):
                    errors.append(f"{rel}: {key} must be an object")
                    continue
                value = section.get("path", "")
                if (not isinstance(value, str) or not value.strip()
                        or value != value.strip()
                        or value.startswith(("/", "~", "./", "../"))
                        or any(char in value for char in "\\:$%")
                        or ".." in Path(value).parts):
                    errors.append(f"{rel}: {key}.path must be a non-empty path inside the instance folder")
            archive = data.get("decided_boundaries_archive", {})
            categories = archive.get("categories", []) if isinstance(archive, dict) else []
            expected = ["deliberate_separations", "refused_feature_classes",
                        "declared_non_obligations", "archived_proposals_with_date"]
            if categories != expected:
                errors.append(f"{rel}: decided-boundaries categories must be the four typed categories")
            entry_fields = archive.get("entry_fields") if isinstance(archive, dict) else None
            if entry_fields != ["category", "boundary_or_proposal", "decision",
                                "reason", "date", "reopen_condition"]:
                errors.append(f"{rel}: decided-boundaries entry_fields are incomplete")
            repositories = data.get("repositories")
            if not isinstance(repositories, list) or not repositories:
                errors.append(f"{rel}: repositories must be a non-empty list")
            else:
                repo_ids = [r.get("id") for r in repositories if isinstance(r, dict)]
                roles = [r.get("role") for r in repositories if isinstance(r, dict)]
                if (len(repo_ids) != len(repositories)
                        or not all(isinstance(i, str) and i.strip() for i in repo_ids)
                        or len(set(repo_ids)) != len(repo_ids)
                        or roles.count("focal") != 1
                        or not set(roles) <= {"focal", "comparison"}
                        or not all(re.fullmatch(r"[\w][\w.-]*/[\w][\w.-]*", i)
                                   and ".." not in i for i in repo_ids)
                        or not all(r.get("owner_kind") in ("mine", "theirs")
                                   for r in repositories if isinstance(r, dict))):
                    errors.append(f"{rel}: repositories need unique ids, one focal, comparison roles")
            focus = data.get("focus_topics", [])
            if (not isinstance(focus, list)
                    or not all(isinstance(f, str) and f.strip() == f and f
                               for f in focus)
                    or len(set(focus)) != len(focus)):
                errors.append(f"{rel}: focus_topics must be unique non-empty strings")
            recipients = data.get("proposal_recipients", [])
            if (not isinstance(recipients, list)
                    or not all(isinstance(r, str) and r.strip() == r and r
                               for r in recipients)
                    or len(set(recipients)) != len(recipients)):
                errors.append(f"{rel}: proposal_recipients must be a list of names")
            budget = data.get("budget", {})
            comments = budget.get("comments", {}) if isinstance(budget, dict) else {}
            if not isinstance(budget, dict) or not isinstance(comments, dict):
                errors.append(f"{rel}: budget and budget.comments must be objects")
            else:
                cap = comments.get("max_per_repository")
                if not isinstance(cap, int) or isinstance(cap, bool) or cap <= 0:
                    errors.append(f"{rel}: comment cap must be a positive integer")
                for flag in ("exclude_bots", "exclude_own_account"):
                    if not isinstance(comments.get(flag), bool):
                        errors.append(f"{rel}: budget.comments.{flag} must be boolean")
            delivery = data.get("delivery")
            if not isinstance(delivery, dict) or not delivery:
                errors.append(f"{rel}: delivery must be a non-empty object")
            elif not all(isinstance(v, str) and v.strip() for v in delivery.values()):
                errors.append(f"{rel}: delivery values must be non-empty strings")
            commits = budget.get("per_repository_commits") if isinstance(budget, dict) else None
            if not isinstance(commits, int) or isinstance(commits, bool) or commits <= 0:
                errors.append(f"{rel}: per_repository_commits must be a positive integer")


def skill_dirs() -> list[Path]:
    if not SKILLS_DIR.is_dir():
        return []
    return sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())


def check_skills(errors: list[str]) -> list[Path]:
    dirs = skill_dirs()
    for folder in dirs:
        rel = folder.relative_to(ROOT)
        skill_md = folder / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{rel}: missing SKILL.md")
            continue
        frontmatter = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        if frontmatter is None:
            errors.append(f"{rel}/SKILL.md: missing or invalid frontmatter")
            continue
        name = frontmatter.get("name", "")
        if name != folder.name:
            errors.append(
                f"{rel}/SKILL.md: frontmatter name {name!r} != folder {folder.name!r}"
            )
        if not NAME_RE.match(folder.name):
            errors.append(f"{rel}: folder name breaks the skill name format")
        description = frontmatter.get("description", "")
        if not description:
            errors.append(f"{rel}/SKILL.md: missing description")
        elif len(description) > 1024:
            errors.append(f"{rel}/SKILL.md: description longer than 1024 characters")

        readme = folder / "README.md"
        if not readme.is_file():
            errors.append(f"{rel}: missing human README.md")
            continue
        readme_text = readme.read_text(encoding="utf-8")
        lowered = readme_text.lower()
        if "portability" not in lowered or not any(
            label in lowered for label in PORTABILITY_LABELS
        ):
            errors.append(f"{rel}/README.md: portability label not declared")
        if "data levels" not in lowered and "zero data" not in lowered:
            errors.append(f"{rel}/README.md: data levels not declared")

        body = skill_md.read_text(encoding="utf-8").lower()
        declared = lowered
        for keyword in CAPABILITY_KEYWORDS:
            if keyword in body and keyword not in declared:
                errors.append(
                    f"{rel}: capability {keyword!r} used in SKILL.md but not "
                    "declared in README prerequisites/portability"
                )
    return dirs


OUTPUT_CORE_START = "<!-- output-core:start -->"
OUTPUT_CORE_END = "<!-- output-core:end -->"


def extract_output_cores(text: str) -> list[str]:
    """All output-core blocks in a file, line endings normalised.

    Returns every block between the markers, so a second divergent core
    cannot hide behind the first. Unmatched or nested markers yield a
    block that will not match the canonical core.
    """
    normalised = text.replace("\r\n", "\n").replace("\r", "\n")
    cores = []
    pos = 0
    while True:
        start = normalised.find(OUTPUT_CORE_START, pos)
        if start < 0:
            break
        end = normalised.find(OUTPUT_CORE_END, start)
        if end < 0:
            cores.append(normalised[start:])
            break
        cores.append(normalised[start : end + len(OUTPUT_CORE_END)])
        pos = end + len(OUTPUT_CORE_END)
    return cores


def extract_output_core(text: str) -> str | None:
    cores = extract_output_cores(text)
    return cores[0] if cores else None


def check_one_core(errors: list[str], rel: str, text: str, core: str) -> None:
    cores = extract_output_cores(text)
    if not cores:
        errors.append(f"{rel}: output quality core missing")
    elif len(cores) > 1:
        errors.append(
            f"{rel}: {len(cores)} output quality cores found; exactly one, "
            "identical word for word, is allowed"
        )
    elif cores[0] != core:
        errors.append(
            f"{rel}: output quality core differs from "
            "skills/explain-clearly/SKILL.md; the core is identical word for word"
        )


def check_output_core(errors: list[str], dirs: list[Path]) -> None:
    """Every skill carries the output quality core, identical word for word.

    explain-clearly holds the full contract and is the source of the core;
    every other skill repeats the core verbatim so selective install keeps
    the minimum contract, and points at explain-clearly for the full text.
    The repository-watch analysis prompt carries it too, inside its
    copyable block, so a pasted prompt never loses it.
    """
    source = SKILLS_DIR / "explain-clearly" / "SKILL.md"
    if not source.is_file():
        return  # check_skills already reports the missing skill
    source_cores = extract_output_cores(source.read_text(encoding="utf-8"))
    if len(source_cores) != 1:
        errors.append(
            "skills/explain-clearly/SKILL.md: exactly one output quality "
            f"core required, found {len(source_cores)}"
        )
        return
    core = source_cores[0]
    bullets = [line for line in core.splitlines() if line.startswith("- ")]
    delivery_line = '- Delivery: every object promised to the user arrives in the native, openable form of its surface, checked before sending — a document or file as a native attachment on its own line, after verifying the file exists; a Space or page as the working Space or page object itself; a ready link verified to resolve; copy-ready text in the message or in its copy control. A raw workspace path, a bare file name or an inline link to a raw path is not delivery: delivery is complete only when the user can open the object, and download it where that makes sense, from the message or surface that promises it.'
    if delivery_line not in core.splitlines():
        errors.append(
            "skills/explain-clearly/SKILL.md: output quality core must "
            "carry the exact delivery rule line; a core without it "
            "promises documents it does not deliver"
        )
        return
    if "explain-clearly" not in core or len(bullets) < 6 or len(core) < 800:
        errors.append(
            "skills/explain-clearly/SKILL.md: output quality core is too "
            "short or has no pointer to the full contract; the canonical "
            "core must carry every rule, not a stub"
        )
        return
    for folder in dirs:
        skill_md = folder / "SKILL.md"
        if not skill_md.is_file():
            continue
        rel = folder.relative_to(ROOT).as_posix()
        check_one_core(
            errors, f"{rel}/SKILL.md", skill_md.read_text(encoding="utf-8"), core
        )
    prompt = ROOT / "automations" / "repository-watch" / "analysis-prompt.md"
    if prompt.is_file():
        text = prompt.read_text(encoding="utf-8")
        rel = "automations/repository-watch/analysis-prompt.md"
        check_one_core(errors, rel, text, core)
        normalised = text.replace("\r\n", "\n").replace("\r", "\n")
        fence_open = normalised.find("```text")
        fence_close = normalised.rfind("```")
        core_at = normalised.find(OUTPUT_CORE_START)
        if not (0 <= fence_open < core_at < fence_close):
            errors.append(
                f"{rel}: output quality core must sit inside the copyable "
                "prompt block, markers included, so pasting the prompt "
                "carries it"
            )


def check_delivery_surfaces(errors: list[str]) -> None:
    """Space templates and automation recipes state their delivery form.

    They carry no output core, so without this check their delivery
    sections could be deleted silently and the promise would return
    to prose only.
    """
    for section in ("spaces", "automations"):
        base = ROOT / section
        if not base.is_dir():
            continue
        for folder in sorted(p for p in base.iterdir() if p.is_dir()):
            readme = folder / "README.md"
            if not readme.is_file():
                continue
            text = readme.read_text(encoding="utf-8")
            rel = readme.relative_to(ROOT).as_posix()
            if section == "spaces" and "## Delivery" not in text:
                errors.append(
                    f"{rel}: Space template must carry a Delivery section "
                    "stating the built Space is presented as the working "
                    "object; naming it is not delivery"
                )
            if "is not delivery" not in text:
                errors.append(
                    f"{rel}: must state its native delivery form and that "
                    "a raw path, bare name or unverified link is not delivery"
                )



WORKFLOW_METHOD_MARKERS = (
    "classified loss inventory",
    "zero unclassified",
    "equivalence evals",
    "equivalence review",
    "fresh-eyes",
    "recreation from zero",
    "closing gate",
)
PR_TEMPLATE_MARKERS = (
    "classified loss inventory",
    "unclassified: 0",
    "equivalence evals",
    "equivalence review",
    "recreation from zero",
)
INVENTORY_COUNT_LABELS = (
    "Preserved with pointer",
    "Personal or platform, excluded",
    "Deliberate simplification, approved trade-off",
    "Obsolete, dropped",
    "General logic lost, still to recover",
    "Unclassified",
)
# Items generalised before the inventory method existed. Only these may
# declare a legacy inventory status; a new item must record real counts.
# Removing an id from this list is how a recovery closes its legacy debt.
LEGACY_INVENTORY_ITEMS = frozenset({
    "verify-codified-routine",
    "quiet-autonomous-work",
})


def strip_fenced_blocks(text: str) -> str:
    """Remove fenced and indented code blocks, line by line.

    A fence closes only on a line of the same character, at least as
    long as the opening fence, with no info string. Indented code
    lines (four spaces or a tab) are removed too, so quoted examples
    never count as live content.
    """
    kept = []
    fence_char = None
    fence_len = 0
    for line in text.splitlines():
        if fence_char is None:
            opening = re.match(r"^[ ]{0,3}(`{3,}|~{3,})(.*)$", line)
            if opening and not (opening.group(1)[0] == "`" and "`" in opening.group(2)):
                fence_char = opening.group(1)[0]
                fence_len = len(opening.group(1))
                continue
            if line.startswith(("    ", "\t")):
                continue
            kept.append(line)
        else:
            closing = re.match(r"^[ ]{0,3}(`{3,}|~{3,})[ ]*$", line)
            if (closing and closing.group(1)[0] == fence_char
                    and len(closing.group(1)) >= fence_len):
                fence_char = None
    return "\n".join(kept)


def _inventory_section(text: str) -> str | None:
    """The Generalisation inventory section, or None.

    Fenced code blocks are stripped first, so a heading quoted as an
    example does not count, and the section ends at the next level-2
    heading, so counts elsewhere in the note do not count either.
    """
    stripped = re.sub(r"<!--.*?-->", "", strip_fenced_blocks(text), flags=re.DOTALL)
    match = re.search(
        r"^## Generalisation inventory\s*$", stripped, re.MULTILINE
    )
    if match is None:
        return None
    rest = stripped[match.end():]
    following = re.search(r"^## ", rest, re.MULTILINE)
    return rest[: following.start()] if following else rest


def _catalog_item_ids(dirs: list[Path]) -> list[str]:
    catalog_path = ROOT / "catalog.json"
    if catalog_path.is_file():
        try:
            catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            catalog = None
        if isinstance(catalog, dict) and isinstance(catalog.get("items"), list):
            ids = [
                item["id"]
                for item in catalog["items"]
                if isinstance(item, dict) and isinstance(item.get("id"), str)
            ]
            if ids:
                return ids
    return [folder.name for folder in dirs]


def check_generalisation_method(errors: list[str], dirs: list[Path]) -> None:
    """The loss-inventory method must stay codified, not just remembered.

    Generalisation once lost general logics silently because fidelity to
    the source was no phase's completion criterion. These checks are the
    mechanisable part: the method section in WORKFLOW.md, the gate
    checkboxes in the pull request template, and a Generalisation
    inventory summary in every catalog item's provenance note — skills,
    Space templates and automations alike. A recorded inventory needs
    each count exactly once, preserved above zero, unclassified and
    still-to-recover at zero, and a recreation outcome anchored to
    "passed". A legacy status is an anchored line, never combined with
    counts, and only for the allowlisted pre-method items. The
    equivalence reviewer enforces that the counts are true.
    """
    workflow = ROOT / "WORKFLOW.md"
    if not workflow.is_file():
        errors.append("WORKFLOW.md: missing; the generalisation method lives there")
    else:
        text = workflow.read_text(encoding="utf-8").lower()
        for marker in WORKFLOW_METHOD_MARKERS:
            if marker not in text:
                errors.append(
                    f"WORKFLOW.md: generalisation method marker missing: {marker!r}"
                )
    template = ROOT / ".github" / "pull_request_template.md"
    if not template.is_file():
        errors.append(
            ".github/pull_request_template.md: missing; the generalisation "
            "gate checkboxes live there"
        )
    else:
        text = template.read_text(encoding="utf-8").lower()
        for marker in PR_TEMPLATE_MARKERS:
            if marker not in text:
                errors.append(
                    ".github/pull_request_template.md: generalisation gate "
                    f"marker missing: {marker!r}"
                )
    for item_id in _catalog_item_ids(dirs):
        note = ROOT / "provenance" / item_id / "README.md"
        rel = f"provenance/{item_id}/README.md"
        if not note.is_file():
            errors.append(
                f"{rel}: missing provenance note with a Generalisation "
                "inventory summary"
            )
            continue
        section = _inventory_section(note.read_text(encoding="utf-8"))
        if section is None:
            errors.append(
                f"{rel}: Generalisation inventory section missing; state "
                "counts with zero unclassified, or an explicit legacy status"
            )
            continue
        count_lines = {
            label: re.findall(
                r"^-\s*" + re.escape(label) + r":\s*(\d+)\s*$",
                section,
                re.MULTILINE,
            )
            for label in INVENTORY_COUNT_LABELS
        }
        legacy = re.search(
            r"^-\s*Inventory status:\s*legacy\b", section, re.MULTILINE
        )
        if legacy:
            if any(count_lines.values()):
                errors.append(
                    f"{rel}: legacy inventory status combined with counts; "
                    "record the inventory or declare legacy, never both"
                )
            if item_id not in LEGACY_INVENTORY_ITEMS:
                errors.append(
                    f"{rel}: legacy inventory status is only for the "
                    "allowlisted pre-method items; a new item records "
                    "real counts"
                )
            continue
        counts = {}
        for label, found in count_lines.items():
            if len(found) > 1:
                errors.append(
                    f"{rel}: inventory count duplicated: {label!r} "
                    f"appears {len(found)} times"
                )
            elif not found:
                errors.append(
                    f"{rel}: inventory count missing or not a number: {label!r}"
                )
            else:
                counts[label] = int(found[0])
        if counts.get("Preserved with pointer", 1) == 0:
            errors.append(
                f"{rel}: recorded inventory preserves nothing; an "
                "all-zero inventory is not a generalisation record"
            )
        if counts.get("Unclassified", 0) != 0:
            errors.append(
                f"{rel}: inventory has {counts['Unclassified']} unclassified "
                "unit(s); a generalisation closes at zero unclassified"
            )
        if counts.get("General logic lost, still to recover", 0) != 0:
            errors.append(
                f"{rel}: inventory still lists general logic lost to "
                "recover; recover it or reclassify it with approval"
            )
        recreation_lines = re.findall(
            r"^-\s*Recreation from zero:.*$", section, re.MULTILINE)
        if len(recreation_lines) != 1:
            errors.append(
                f"{rel}: exactly one recreation-from-zero outcome line "
                "is required"
            )
        if not re.search(
            r"^-\s*Recreation from zero:\s*passed\b", section, re.MULTILINE
        ):
            errors.append(
                f"{rel}: recreation-from-zero outcome must be anchored "
                "to 'passed'; failed, not run or absent does not close "
                "a generalisation"
            )
        passed_match = None
        if recreation_lines:
            passed_match = re.search(r"(\d+) of (\d+)", recreation_lines[0])
        if passed_match and (int(passed_match.group(1)) != int(passed_match.group(2))
                             or int(passed_match.group(1)) == 0):
            errors.append(f"{rel}: recreation numeric claim is incoherent")
        for referenced in re.findall(r"[^\s()]*recreation-from-zero\.md", section):
            referenced_item = referenced.split("/")[1] if referenced.startswith("provenance/") else item_id
            if (not re.fullmatch(r"(?:provenance/[\w-]+/)?recreation-from-zero\.md", referenced)
                    or not (item_id == referenced_item
                            or item_id.startswith(referenced_item + "-")
                            or item_id.split("-")[:2] == referenced_item.split("-")[:2])):
                errors.append(
                    f"{rel}: recreation record path is not a provenance record: {referenced}"
                )
                continue
            target = ROOT / referenced if referenced.startswith("provenance/") else note.parent / referenced
            try:
                record = target.read_text(encoding="utf-8") if target.is_file() else ""
            except UnicodeDecodeError:
                record = ""
            if not record.strip():
                errors.append(
                    f"{rel}: referenced recreation record missing or empty: {referenced}"
                )
            elif passed_match:
                passed, total = int(passed_match.group(1)), int(passed_match.group(2))
                unfenced = re.sub(r"<!--.*?-->", "", strip_fenced_blocks(record), flags=re.DOTALL)
                rows = 0
                in_table = False
                lines = unfenced.splitlines()
                for index, line in enumerate(lines):
                    if (line.lstrip().startswith("|") and index + 1 < len(lines)
                            and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[index + 1])):
                        in_table = True
                        continue
                    if in_table and line.lstrip().startswith("|"):
                        if re.search(r"\|\s*(?:passed|Pass)\b[^|]*\|?\s*$", line):
                            rows += 1
                    elif in_table:
                        in_table = False
                if passed != total or passed == 0 or rows != passed:
                    errors.append(
                        f"{rel}: recreation counts disagree with its record"
                    )


CATALOG_SECTIONS = {
    "skill": "skills",
    "space-template": "spaces",
    "automation": "automations",
}


def content_hash(folder: Path) -> str:
    """Hash of an item's files, so sync detects change without a version bump."""
    digest = hashlib.sha256()
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        if "__pycache__" in path.parts or any(part.startswith(".") for part in path.relative_to(folder).parts):
            continue
        rel = path.relative_to(folder).as_posix().encode()
        data = path.read_bytes()
        digest.update(len(rel).to_bytes(8, "big"))
        digest.update(rel)
        digest.update(len(data).to_bytes(8, "big"))
        digest.update(data)
    return "sha256:" + digest.hexdigest()


def check_catalog(errors: list[str]) -> None:
    """catalog.json must match the real contents, item by item."""
    catalog_path = ROOT / "catalog.json"
    if not catalog_path.is_file():
        errors.append("catalog.json: missing")
        return
    try:
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return  # check_json already reports it
    if not isinstance(catalog, dict) or not isinstance(catalog.get("items"), list):
        errors.append("catalog.json: top level must be an object with an items list")
        return
    items = catalog["items"]
    if not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", str(catalog.get("version", ""))):
        errors.append("catalog.json: package version is not semantic")
    readme = ROOT / "README.md"
    if not readme.is_file():
        errors.append("README.md: missing; the status version lives there")
    else:
        try:
            readme_text = readme.read_text(encoding="utf-8")
            readme_text = strip_fenced_blocks(readme_text)
            readme_text = re.sub(r"<!--.*?-->", "", readme_text, flags=re.DOTALL)
            readme_text = re.sub(r"`[^`\n]*`", "", readme_text)
        except UnicodeDecodeError:
            readme_text = ""
        matches = re.findall(r"Status: version (\d+\.\d+\.\d+)", readme_text)
        if len(matches) != 1:
            errors.append("README.md: exactly one status version line is required")
        elif matches[0] != catalog.get("version"):
            errors.append(
                "README.md: status version disagrees with catalog.json version"
            )
    if not items:
        errors.append("catalog.json: items is empty; a catalog with no "
                      "items validates nothing")
        return
    ids = [item.get("id") for item in items
           if isinstance(item, dict) and isinstance(item.get("id"), str)]
    if len(ids) != len(set(ids)):
        errors.append("catalog.json: duplicate item ids")
    paths = [item.get("path") for item in items
             if isinstance(item, dict) and isinstance(item.get("path"), str)]
    if len(paths) != len(set(paths)):
        errors.append("catalog.json: duplicate item paths")
    graph = {item.get("id"): [d for d in item.get("depends_on", []) if isinstance(d, str)]
             for item in items if isinstance(item, dict) and isinstance(item.get("id"), str)}
    visiting, visited = set(), set()
    def visit(node):
        if node in visiting:
            errors.append(f"catalog.json: dependency cycle at {node!r}")
            return
        if node in visited:
            return
        visiting.add(node)
        for dep in graph.get(node, []):
            visit(dep)
        visiting.discard(node)
        visited.add(node)
    for node in graph:
        visit(node)
    catalogued = set()
    for item in items:
        if not isinstance(item, dict):
            errors.append("catalog.json: every item must be an object")
            continue
        item_id, item_type, item_path = item.get("id"), item.get("type"), item.get("path", "")
        if not isinstance(item_path, str) or not isinstance(item.get("depends_on", []), list):
            errors.append(f"catalog.json: {item_id!r} path and depends_on must be string and list")
            continue
        if item_type not in CATALOG_SECTIONS:
            errors.append(f"catalog.json: {item_id!r} has unknown type {item_type!r}")
            continue
        expected_prefix = CATALOG_SECTIONS[item_type] + "/"
        if not item_path.startswith(expected_prefix):
            errors.append(f"catalog.json: {item_id!r} path {item_path!r} outside {expected_prefix}")
        resolved = (ROOT / item_path).resolve()
        section_root = (ROOT / CATALOG_SECTIONS[item_type]).resolve()
        if resolved.parent != section_root or not resolved.is_dir():
            errors.append(
                f"catalog.json: {item_id!r} path {item_path!r} is not a direct "
                f"child of {CATALOG_SECTIONS[item_type]}/"
            )
        elif item_id != resolved.name and not str(item_id).startswith(resolved.name + "-"):
            errors.append(f"catalog.json: {item_id!r} does not match folder {resolved.name!r}")
        else:
            digest = content_hash(resolved)
            if item.get("content_hash") != digest:
                errors.append(
                    f"catalog.json: {item_id!r} content_hash is stale; "
                    f"expected {digest}"
                )
        if not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", str(item.get("version", ""))):
            errors.append(f"catalog.json: {item_id!r} version is not semantic")
        elif re.match(r"^\d+\.\d+\.\d+$", str(catalog.get("version", ""))):
            item_version = tuple(int(part) for part in str(item["version"]).split("."))
            package_version = tuple(int(part) for part in str(catalog["version"]).split("."))
            if item_version > package_version:
                errors.append(f"catalog.json: {item_id!r} version is above the package version")
        if item.get("portability") not in ("Muse only", "portable core", "portable", "Muse only / portable core"):
            errors.append(f"catalog.json: {item_id!r} portability is not a known label")
        if not isinstance(item.get("prerequisites", []), list):
            errors.append(f"catalog.json: {item_id!r} prerequisites must be a list")
        deps = item.get("depends_on", [])
        if not isinstance(deps, list) or item_id in deps:
            errors.append(f"catalog.json: {item_id!r} depends_on invalid or self-dependency")
            deps = []
        for dependency in deps:
            if dependency not in ids:
                errors.append(f"catalog.json: {item_id!r} depends on unknown {dependency!r}")
        enhanced = item.get("enhanced_by", [])
        if not isinstance(enhanced, list) or item_id in enhanced:
            errors.append(f"catalog.json: {item_id!r} enhanced_by invalid or self-reference")
            enhanced = []
        for enhancer in enhanced:
            if enhancer not in ids:
                errors.append(f"catalog.json: {item_id!r} enhanced by unknown {enhancer!r}")
            elif enhancer in deps:
                errors.append(
                    f"catalog.json: {item_id!r} lists {enhancer!r} as both "
                    "dependency and enhancement; choose one relation"
                )
        catalogued.add(item_path)
    for section in CATALOG_SECTIONS.values():
        section_dir = ROOT / section
        if not section_dir.is_dir():
            continue
        for folder in sorted(p for p in section_dir.iterdir() if p.is_dir()):
            rel = folder.relative_to(ROOT).as_posix()
            if rel not in catalogued:
                errors.append(f"catalog.json: {rel} exists but is not catalogued")


ARCHIVE_EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".env", ".zip", ".key", ".pem", ".yaml", ".yml", ".tar", ".gz", ".bak"}
ARCHIVE_FORBIDDEN_NAMES = {"credentials.json", "secrets.json", "token.json", "notes.txt", "notes.md", "id_rsa", "id_ed25519"}
ARCHIVE_FORBIDDEN_SUBSTRINGS = ("credential", "secret", "token", ".env")


def build_archives(dirs: list[Path]) -> list[Path]:
    import shutil
    import tempfile

    staging = Path(tempfile.mkdtemp(prefix="musesskills-dist-"))
    built = []
    folders = list(dirs)
    catalog_path = ROOT / "catalog.json"
    if catalog_path.is_file():
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        for item in catalog.get("items", []):
            if item.get("type") != "skill":
                folders.append(ROOT / item["path"])
    for folder in folders:
        archive = staging / f"{folder.name}.zip"
        if archive.name in {p.name for p in built}:
            archive = staging / f"{folder.parent.name}-{folder.name}.zip"
        if archive.name in {p.name for p in built}:
            raise SystemExit(f"archive name collision: {archive.name}")
        files = []
        for path in sorted(folder.rglob("*")):
            if "__pycache__" in path.parts:
                continue
            if path.is_symlink():
                raise SystemExit(f"Refusing to archive symlink: {path}")
            if path.is_file():
                rel_parts = path.relative_to(folder).parts
                if any(part.startswith(".") or part in ("dist", ".git") for part in rel_parts) or path.suffix.lower() in ARCHIVE_EXCLUDED_SUFFIXES or path.name.lower() in ARCHIVE_FORBIDDEN_NAMES or any(s in path.name.lower() for s in ARCHIVE_FORBIDDEN_SUBSTRINGS):
                    raise SystemExit(f"Refusing to archive hidden or unsafe file: {path}")
                files.append(path)
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
            for path in files:
                info = zipfile.ZipInfo(
                    f"{folder.name}/{path.relative_to(folder).as_posix()}",
                    date_time=(1980, 1, 1, 0, 0, 0),
                )
                info.external_attr = 0o644 << 16
                zf.writestr(info, path.read_bytes())
        built.append(archive)
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    staging.replace(DIST_DIR)
    return [DIST_DIR / archive.name for archive in built]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate only")
    args = parser.parse_args()

    errors: list[str] = []
    dirs = check_skills(errors)
    check_output_core(errors, dirs)
    check_delivery_surfaces(errors)
    check_generalisation_method(errors, dirs)
    check_catalog(errors)
    check_symlinks(errors)
    check_json(errors)
    check_personal_data(errors)

    if errors:
        print("Validation failed:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(f"Validation passed: {len(dirs)} skill(s) checked.")
    if not args.check:
        for archive in build_archives(dirs):
            print(f"Built {archive.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
