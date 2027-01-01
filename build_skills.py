#!/usr/bin/env python3
"""Validate MuseSkills and build reproducible skill archives.

Usage:
    python3 build_skills.py --check        # validate only, never writes
    python3 build_skills.py --sync-cores   # regenerate core copies
    python3 build_skills.py --sync-cores --check
                                           # report stale copies, never writes
    python3 build_skills.py --sync-declarations
                                           # regenerate declaration blocks
    python3 build_skills.py --sync-declarations --check
                                           # report stale blocks, never writes
    python3 build_skills.py                # validate and build dist/<skill>.zip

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
  in explain-clearly, between the output-core markers, or that core is
  over its budget guard: selective install must never lose the minimum
  output contract, and a budget guard is a signal to declare growth,
  never a cap to compress operative clauses into;
- the one editable context-core source in shared/context-core.md is
  missing, over its single source budget guard (generated copies are
  protected by byte identity, not a second budget), missing a minimum
  logic or differs from its
  canonical hash, a designated long-work skill does not carry the
  generated copy byte-identical to that source between exactly one
  pair of context-core markers in live text, a core marker
  (context or output) appears anywhere else in the repository
  outside the designated surfaces and the baseline exceptions
  declared in this validator (this validator and the two test
  files that define and plant markers), the procedure pointer is
  missing, a designated
  selective-install declaration enumerated in this validator is
  missing, or a designated skill is not enhanced_by context-handover
  in the catalog: selective install must never lose the minimum
  context contract either. No semantic absence elsewhere is promised;
  a reformatted copy elsewhere is a quotation or drift to correct in
  review;
- a development run state present under docs/runs/ is incomplete,
  invalid, wrongly typed, or diverges from the narrative governed
  fields, its generated summary block, or the expected-returns
  register beside it: state.json and expected-returns.json are
  mandatory beside the narrative state, imposed with no flag. Run
  records are ephemeral and deleted before merge, so no specific
  finished run is hardcoded or required;
- an archive item carries a hidden or unsafe file or folder under the
  one archive perimeter shared by check and build, or a JSON file
  anywhere in the repository (extension case-insensitive) is not
  strict JSON with duplicate keys and non-standard constants refused;
- the context-transparency always-on fragment in docs/agent-behaviour.md
  is missing, duplicated, over its length budget guard, differs from its
  canonical hash (updated only consciously with a fragment change), or
  has lost a key logic (three meters, configuration forms, measurement
  points, context line, colour behaviour, quota override, state
  checkpointing, hand-over and compaction rules, review staffing,
  honest limits), or its user guide docs/context-transparency.md, the
  docs index link, or the installation protocol in docs/installation.md
  (both ready prompts, the conventions register schema and its state
  transitions) is missing a key logic, or a cut-under-pressure
  formulation survives in a governed document;
- the workflow-orchestration always-on fragment in
  docs/agent-behaviour.md is missing, duplicated, over its declared
  budget guard, differs from its canonical hash, or has lost a key
  logic (route declaration before Phase 1, signal-to-tool map with
  named fallbacks, full-logic pointer, decision sheet and artefact
  together at gates, merge and release as separate gates, checkable
  stop, independent consent from the context convention), or the
  installation protocol loses its separate proposal, register key,
  configuration fields or declared real size;
- the workflow-orchestration declarations lose their single source
  or their generated identity: an enhancer or companion declaration
  in catalog.json is incomplete or wrongly typed, a marked generated
  block (signal table, companions, counts, declared-exceptions copy,
  validation map) is missing, duplicated, hidden in a fence or
  comment beside a duplicated live copy or not, or differs byte
  for byte from what generation produces from its source, a
  generated-declaration marker appears outside its designated
  surface, the closed exceptions source table is malformed or
  hidden in a fence or comment, a governed surface is not plain
  UTF-8, a behavioural eval case is missing or malformed,
  third-party content is copied into the skill under a declared
  name, an enumerated contradictory formulation survives in a
  governed surface (exactly the set WORKFLOW_GOVERNED_SURFACES
  names, generated into the validation map), or the
  corrupt-register definition and the enumerated companion
  source documents leave the protocol. Narrative prose outside
  the generated blocks, including a governed field repeated
  there and readable surfaces outside the governed set, is
  declared semantic residual with review assigned in the
  skill's validation reference, never claimed here;
- a catalog item declares an enhanced_by relation that is not a list of
  known item ids, names itself, or duplicates a hard dependency;
- a catalog item declares external_enhancers that are malformed — not a
  list of objects with exactly id, layer, origin, path, licence and
  install as non-empty strings, plus, when any is present, all of
  level (1 or 2), phase, regime, artefact, signal, non_use, fallback
  and approved_pin (a full
  commit hash), a non-kebab id, an origin that is not a plain https
  URL with a host, a path escaping the origin repository, an
  install text that does not state optional/never copied/never
  required, a duplicate id, or an id that is also a catalog item — or
  a catalog item declares companions that are malformed — not a list
  of objects with exactly id, role, origin, path, licence,
  approved_pin, source_documents and install, where
  source_documents is a non-empty list of unique relative document
  paths inside the declared companion path, a licence that is not a
  licence name, a
  pin that is not a full commit hash, or an install text that does
  not state optional/never copied/never required/never installed
  silently — or an
  item carrying the output quality core does not declare both wait-what
  and show-me exactly as the canonical declaration (layer, origin,
  path, licence, install), or docs/external-tools.md and
  docs/installation.md lose the operative declaration clauses (origins,
  paths, licence, user-invoked originals, single-skill perimeter, pin,
  visibility and test-invocation verification): third-party enhancers
  are declared, never copied and never required;
- the consumer-scan realignment protocol is not codified where it must
  live: docs/installation.md without the changed-rule manifest,
  consumer discovery, register schema (consumers,
  external_enhancers, companions and local_overrides, schema version 3),
  search for superseded
  formulations, update-or-declared-exception, behavioural proof with
  controlled side effects and the closure state; WORKFLOW.md or the
  pull request template without the manifest and consumer-scan items;
  or verify-codified-routine without its realignment gate. Parity of
  installed items alone must never close a rule change, and a scan
  with unsearched consumers stays open;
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
import unicodedata
import urllib.parse
import tempfile
import zipfile
from dataclasses import dataclass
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
    "create a space",
    "open a muse space",
    "install a cron",
    "messaging channel",
    "whatsapp",
    "telegram",
    "scheduled job",
    "cron job",
    "schedule a cron",
    "device calendar",
    "phone calendar",
]
PORTABILITY_LABELS = ("muse only", "portable core", "portable")
ALLOWLIST_SUBSTRINGS = ("Stefano Zaghi", "StefanoZaghi1987")
TEXT_SUFFIXES = None  # every file is scanned: lint perimeter equals archive perimeter
SKIP_DIRS = {".git", "dist", "__pycache__"}


def _read_utf8_surface(rel, errors):
    """One validator surface as text, or None refusing by name.

    The single safe reading path for governed and declaration
    surfaces, reused by every check that reads one, whichever
    runs first: invalid UTF-8 is a named refusal, recorded once
    per surface, never a traceback and never decoded with
    replacement, which would let the surface pass silently. A
    missing surface is the caller's named error.
    """
    path = ROOT / rel
    if not path.is_file():
        return None
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        if not any(error.startswith(f"{rel}: not UTF-8")
                   for error in errors):
            errors.append(
                f"{rel}: not UTF-8 text; surfaces the validator "
                "reads are plain UTF-8")
        return None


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
    # Strict JSON everywhere in the repository, extension
    # case-insensitive: a DATA.JSON with duplicate keys or a NaN
    # constant refuses exactly as data.json does.
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.is_symlink():
            continue
        if path.suffix.lower() != ".json":
            continue
        rel_parts = path.relative_to(ROOT).parts
        if (len(rel_parts) > 1 and rel_parts[0] in SKIP_DIRS) or "__pycache__" in rel_parts:
            continue
        rel = path.relative_to(ROOT)
        try:
            data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_no_duplicate_json_keys, parse_constant=_reject_json_constant)
        except (json.JSONDecodeError, UnicodeDecodeError, ValueError, RecursionError) as exc:
            errors.append(f"{rel}: invalid JSON ({exc})")
            continue
        if tuple(part.lower() for part in rel.parts[-2:]) == ("evals", "cases.json"):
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
        if rel.as_posix().lower() == "automations/repository-watch/config.example.json":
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



# One archive perimeter, shared by check and build: the same function
# decides in --check and in archive building, over the same folders,
# so the two cannot diverge. Hidden parts, unsafe names and suffixes
# (case-insensitive), and folders named secret, secrets, token or
# credentials refuse. A legitimate twin such as a token-budget folder
# or config.example.json is not refused: folder names are exact,
# file-name substrings are the declared unsafe shapes.
ARCHIVE_EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".env", ".zip", ".key", ".pem", ".yaml", ".yml", ".tar", ".gz", ".tgz", ".bak", ".backup", ".orig", ".old", ".swp", ".save"}
ARCHIVE_FORBIDDEN_NAMES = {"credentials.json", "secrets.json", "token.json", "notes.txt", "notes.md", "id_rsa", "id_ed25519"}
ARCHIVE_FORBIDDEN_SUBSTRINGS = ("credential", "secret", "token", ".env")
ARCHIVE_FORBIDDEN_DIR_NAMES = {"secret", "secrets", "token", "credentials", "__pycache__"}


def archive_name_error(name) -> str | None:
    """The one unsafe-name predicate: files, folders and roots.

    A name refuses identically wherever it sits in an archive
    item: hidden, exact forbidden folder or file name, unsafe
    substring, environment or key shape, excluded suffix. A
    legitimate twin such as token-budget or config.example.json
    passes: substrings are the declared unsafe shapes only.
    """
    name = "".join(c for c in unicodedata.normalize("NFKC", name) if unicodedata.category(c) != "Cf" and not (0x034F==ord(c) or 0x115F<=ord(c)<=0x1160 or 0x17B4<=ord(c)<=0x17B5 or 0x180B<=ord(c)<=0x180F or ord(c) in (0x2800,0xFFA0) or 0xFE00<=ord(c)<=0xFE0F or 0xFE20<=ord(c)<=0xFE2F or 0xFFF0<=ord(c)<=0xFFFB or 0x1BCA0<=ord(c)<=0x1BCA3 or 0x1D173<=ord(c)<=0x1D17A or 0xE0000<=ord(c)<=0xE0FFF)).rstrip(" .\u00a0\n\r\t")
    if name in ("", ".", "..") or "\\" in name or ":" in name:
        return f"unsafe name {name!r}"
    if re.fullmatch(r"(CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|COM[1-9]|LPT[1-9])", name.split(".")[0].upper()):
        return f"unsafe reserved name {name!r}"
    if name.endswith("~"):
        return f"unsafe backup name {name!r}"
    lowered = name.lower()
    if name.startswith("."):
        return f"hidden name {name!r}"
    if lowered in ARCHIVE_FORBIDDEN_DIR_NAMES:
        return f"forbidden folder {name!r}"
    if lowered in ARCHIVE_FORBIDDEN_NAMES:
        return f"unsafe name {name!r}"
    components = re.split(r"[^a-z0-9]+", lowered)
    if any(re.fullmatch(r"(bak|backup|orig|old|save|swp|swo)[0-9]*", c) for c in components):
        return f"unsafe backup component {name!r}"
    if any(c in ("secret","secrets","token","credentials","credential","key","keys","env","envrc") or "id" in components for c in components):
        # legitimate compound twins are not exact components
        if not (lowered.split(".")[0].startswith(("token-budget","secret-keeping","credential-keeping")) and not any(c in ("secret","secrets","token","credentials","credential","key","keys","env","id","envrc") for c in components[2:])):
            return f"unsafe component {name!r}"
    if "env" in re.split(r"[._-]+", lowered):
        return f"unsafe environment name {name!r}"
    if any(k in lowered for k in ("id_rsa","id_ed25519","id_ecdsa","id_dsa","id_xmss")) or lowered.startswith(("envrc",".envrc")):
        return f"unsafe key name {name!r}"
    if any(fragment in lowered for fragment in ARCHIVE_FORBIDDEN_SUBSTRINGS):
        # Declared legitimate twins: token-budget, tokens and
        # secret-keeping style hyphenated words pass; the unsafe
        # shapes are the bare word, a dotted/suffixed form, or a
        # compound carrying the word as a component.
        stem = lowered.split(".")[0]
        if not re.fullmatch(r"(tokens|secrets|credentials|(token-budget|secret-keeping|credential-keeping)(-[a-z]+)*)", stem):
            return f"unsafe name {name!r}"
    if Path(name).suffix.lower() in ARCHIVE_EXCLUDED_SUFFIXES:
        return f"unsafe suffix {Path(name).suffix!r}"
    return None


def archive_perimeter_error(rel_parts) -> str | None:
    """Why a file inside an archive item refuses, or None.

    rel_parts is the path relative to the item folder. This is the
    single perimeter function: check_archive_perimeter and
    build_archives both call it, and content_hash hashes exactly the
    files it lets through.
    """
    parts = tuple(rel_parts)
    if not parts:
        return "empty archive path"
    for part in parts:
        reason = archive_name_error(part)
        if reason is not None:
            return reason
    return None



def archive_dir_perimeter_error(rel_parts) -> str | None:
    """Why a folder inside an archive item refuses, or None.

    Empty hidden or forbidden folders refuse too: the perimeter is
    the folder shape, not only the files that happen to be inside.
    Exact folder names, so a token-budget folder stays legitimate.
    """
    for part in tuple(rel_parts):
        reason = archive_name_error(part)
        if reason is not None:
            return reason
    return None


def archive_folders(dirs: list[Path]) -> list[Path]:
    """The folders archives are built from: skills plus catalog items.

    Shared by check and build so both walk the same perimeter.
    """
    folders = list(dirs)
    catalog_path = ROOT / "catalog.json"
    if catalog_path.is_file():
        try:
            catalog = json.loads(
                catalog_path.read_text(encoding="utf-8"),
                object_pairs_hook=_no_duplicate_json_keys,
                parse_constant=_reject_json_constant,
            )
        except (json.JSONDecodeError, UnicodeDecodeError, ValueError, RecursionError):
            catalog = None
        if isinstance(catalog, dict):
            for item in catalog.get("items", []):
                if (
                    isinstance(item, dict)
                    and item.get("type") != "skill"
                    and isinstance(item.get("path"), str)
                ):
                    folder = ROOT / item["path"]
                    if folder not in folders:
                        folders.append(folder)
    return folders


def check_archive_perimeter(errors: list[str], dirs: list[Path]) -> None:
    """--check refuses exactly what archive building refuses."""
    for folder in archive_folders(dirs):
        if not folder.is_dir():
            continue
        rel = folder.relative_to(ROOT).as_posix() if folder.is_relative_to(ROOT) else str(folder)
        root_reason = archive_dir_perimeter_error((folder.name,))
        if root_reason is not None:
            errors.append(
                f"{rel}: archive item root {folder.name!r} "
                f"({root_reason}) would be refused at archive "
                "build; the perimeter covers the root name too"
            )
            continue
        for path in sorted(folder.rglob("*")):
            if "__pycache__" in path.parts:
                continue
            if path.is_symlink():
                errors.append(
                    f"{rel}: symlink {path.name!r} would be refused at "
                    "archive build; remove it or declare it"
                )
                continue
            if path.is_dir():
                reason = archive_dir_perimeter_error(
                    path.relative_to(folder).parts
                )
                if reason is not None:
                    errors.append(
                        f"{rel}: hidden or unsafe folder "
                        f"{path.relative_to(folder).as_posix()!r} "
                        f"({reason}) would be refused at archive "
                        "build; remove it or declare it"
                    )
                continue
            if not path.is_file():
                errors.append(
                    f"{rel}: non-regular file {path.name!r} would be "
                    "refused at archive build; remove it or declare it"
                )
                continue
            reason = archive_perimeter_error(
                path.relative_to(folder).parts
            )
            if reason is not None:
                errors.append(
                    f"{rel}: hidden or unsafe file "
                    f"{path.relative_to(folder).as_posix()!r} ({reason}) "
                    "would be refused at archive build; remove it or "
                    "declare it"
                )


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
        skill_text = _read_utf8_surface(f"{rel}/SKILL.md", errors)
        if skill_text is None:
            continue
        frontmatter = parse_frontmatter(skill_text)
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
        readme_text = _read_utf8_surface(f"{rel}/README.md", errors)
        if readme_text is None:
            continue
        lowered = live_text(readme_text).lower()
        if "portability" not in lowered or not any(
            label in lowered for label in PORTABILITY_LABELS
        ):
            errors.append(f"{rel}/README.md: portability label not declared")
        if "data levels" not in lowered and "zero data" not in lowered:
            errors.append(f"{rel}/README.md: data levels not declared")

        body = live_text(skill_text).lower()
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
# Budget guard, not a cap: above this size the change stops and declares
# what enters, what it costs per skill load and what was not weakened,
# then raises the guard consciously in the same change with the
# equivalence inventory (WORKFLOW.md, "Budgets are guards, never caps").
# No operative clause is shortened, weakened or deleted to fit it.
OUTPUT_CORE_MAX_CHARS = 9600
# Regression markers only: clauses really weakened by compression in a
# real run, kept narrow. Semantic residue belongs to the equivalence
# review, never to a widened pattern.
OUTPUT_CORE_REGRESSION_MARKERS = (
    "registered alias whose origin and path match the register",
    "When no adapted sister skill is visible",
    "checker run on every delivered unit with every warning cluster "
    "dispositioned by declared reason, a mixed cluster split by "
    "reason, and zero undispositioned warnings where installed",
)


def extract_marked_cores(text: str, start_marker: str,
                         end_marker: str) -> list[str]:
    """All marked core blocks in a file, line endings normalised.

    Returns every block between the markers, so a second divergent core
    cannot hide behind the first. Unmatched or nested markers yield a
    block that will not match the canonical core.
    """
    normalised = text.replace("\r\n", "\n").replace("\r", "\n")
    cores = []
    pos = 0
    while True:
        start = normalised.find(start_marker, pos)
        if start < 0:
            break
        end = normalised.find(end_marker, start)
        if end < 0:
            cores.append(normalised[start:])
            break
        cores.append(normalised[start : end + len(end_marker)])
        pos = end + len(end_marker)
    return cores


def extract_output_cores(text: str) -> list[str]:
    return extract_marked_cores(text, OUTPUT_CORE_START, OUTPUT_CORE_END)


def extract_output_core(text: str) -> str | None:
    cores = extract_output_cores(text)
    return cores[0] if cores else None


def check_one_marked_core(errors: list[str], rel: str, text: str, core: str,
                          start_marker: str, end_marker: str, label: str,
                          source_rel: str, surface: str = "live") -> None:
    cores = extract_marked_cores(text, start_marker, end_marker)
    visible = live_text(text) if surface == "live" else copyable_text(text)
    if not cores:
        errors.append(f"{rel}: {label} missing")
    elif len(cores) > 1:
        errors.append(
            f"{rel}: {len(cores)} {label}s found; exactly one, "
            "identical word for word, is allowed"
        )
    elif not _exactly_one_marker_pair_in(
            visible, start_marker, end_marker):
        # The proof is on the designated block's own markers, never
        # on its content existing somewhere visible: a hidden block
        # beside a duplicated visible copy refuses.
        errors.append(
            f"{rel}: {label} is hidden in a comment or fence; "
            f"it must be present in {surface} text"
        )
    elif cores[0] != core:
        errors.append(
            f"{rel}: {label} differs from {source_rel}; "
            "the core is identical word for word"
        )


def check_one_core(errors: list[str], rel: str, text: str, core: str) -> None:
    check_one_marked_core(
        errors, rel, text, core, OUTPUT_CORE_START, OUTPUT_CORE_END,
        "output quality core", "skills/explain-clearly/SKILL.md",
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
    if len(core) > OUTPUT_CORE_MAX_CHARS:
        errors.append(
            "skills/explain-clearly/SKILL.md: output quality core is "
            f"{len(core)} characters, over its "
            f"{OUTPUT_CORE_MAX_CHARS}-character budget guard; do not "
            "compress or weaken operative clauses to fit: restore the "
            "logic and raise the guard consciously in the same change "
            "with the equivalence inventory and the four size/budget "
            "numbers, or move the detail into the full contract with "
            "a pointer from the core"
        )
        return
    missing = [marker for marker in OUTPUT_CORE_REGRESSION_MARKERS
               if marker not in core]
    if missing:
        errors.append(
            "skills/explain-clearly/SKILL.md: output quality core "
            f"regression clause missing or weakened: {missing!r}; "
            "these clauses were really weakened by compression in a "
            "real run and stay in full"
        )
        return
    bullets = [line for line in core.splitlines() if line.startswith("- ")]
    delivery_line = '- Delivery: every object promised to the user arrives in the native, openable form of its surface, checked before sending — a document or file as a native attachment on its own line, after verifying the file exists; a Space or page as the working Space or page object itself; a ready link verified to resolve; copy-ready text in the message or in its copy control. A raw workspace path, a bare file name or an inline link to a raw path is not delivery: delivery is complete only when the user can open the object, and download it where that makes sense, from the message or surface that promises it. On any user-openable surface, cite a deliverable only as delivered with the object present there, draft under review with the labelled openable draft present there and final destination named, or not at all (work state and destination only); a disk path is never presence, in announcements, tasks, verdicts or status either.'
    if delivery_line not in core.splitlines():
        errors.append(
            "skills/explain-clearly/SKILL.md: output quality core must "
            "carry the exact delivery rule line; a core without it "
            "promises documents it does not deliver"
        )
        return
    if ("fresh reader checked for a rich analysis or comparison" not in core
            or "an independent reader, never an inheriting subagent or "
            "self-check"
            not in core):
        errors.append(
            "skills/explain-clearly/SKILL.md: output quality core must "
            "carry the fresh-reader scope and independence rule; a "
            "subagent inheriting the coordinator context is not a "
            "fresh reader")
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
        skill_text = _read_utf8_surface(f"{rel}/SKILL.md", errors)
        if skill_text is not None:
            check_one_core(errors, f"{rel}/SKILL.md", skill_text, core)
    prompt = ROOT / "automations" / "repository-watch" / "analysis-prompt.md"
    if prompt.parent.is_dir() and not prompt.is_file():
        errors.append(
            "automations/repository-watch/analysis-prompt.md: missing; "
            "the inventoried copyable output core lives there"
        )
    if prompt.is_file():
        text = prompt.read_text(encoding="utf-8")
        rel = "automations/repository-watch/analysis-prompt.md"
        check_one_marked_core(errors, rel, text, core, OUTPUT_CORE_START, OUTPUT_CORE_END, "output quality core", "skills/explain-clearly/SKILL.md", surface="copyable")
        normalised = text.replace("\r\n", "\n").replace("\r", "\n")
        contained = False
        fence = None
        first_text_fence = True
        for line in normalised.splitlines():
            opening = re.match(r"^[ ]{0,3}(`{3,}|~{3,})(.*)$", line)
            if fence is None and opening:
                fence = (opening.group(1), opening.group(2).strip())
                continue
            if fence is not None:
                closing = re.match(r"^[ ]{0,3}(`{3,}|~{3,})[ \t]*$", line)
                if closing and closing.group(1)[0] == fence[0][0] and len(closing.group(1)) >= len(fence[0]):
                    if fence[1] == "text":
                        first_text_fence = False
                    fence = None
                    continue
                if first_text_fence and fence[1] == "text" and OUTPUT_CORE_START in line:
                    contained = True
        if not contained:
            errors.append(
                f"{rel}: output quality core must sit inside the copyable "
                "prompt block, markers included, so pasting the prompt "
                "carries it"
            )


# Generated cores: one editable source, generated identical copies.
#
# The registry is deliberately generic from the start: a core names its
# single editable source, its markers, the designated skills that carry
# a generated copy, the procedure pointer each designated skill must
# keep, its single source budget guard, the canonical hash of the
# source, the minimum
# logics the source must name, and the optional catalog enhancer. The
# context core is the first registered core. The output quality core
# has not migrated to this registry yet: explain-clearly still holds
# its source inside the full contract and every skill carries a copy
# checked for identity. That is declared debt, not a second silent
# architecture; migrating it is a later coherent change.
#
# The claim is only what can be proved: one editable source, generated
# copies byte-identical to that source in the designated skills, one
# marker pair per designated skill, no marked block in a non-designated
# skill, the procedure pointer present, and the catalog enhancement
# present. There is no semantic promise of absence anywhere: a
# reformatted copy elsewhere is a quotation or drift to correct in
# review, not a validator impossibility dressed as a guarantee.
@dataclass(frozen=True)
class CoreSpec:
    name: str
    source: str
    start_marker: str
    end_marker: str
    targets: tuple[str, ...]
    pointers: tuple[tuple[str, str], ...]
    source_max_lines: int
    source_max_chars: int
    sha256: str
    required_markers: tuple[str, ...]
    min_bullets: int
    enhancer: str | None
    provenance_phrase: str

    @property
    def generated_comment(self) -> str:
        return (
            f"<!-- Generated from {self.source} by "
            "build_skills.py --sync-cores. Do not edit this copy; "
            "edit the source and regenerate. -->"
        )

    @property
    def pointer_map(self) -> dict[str, str]:
        return dict(self.pointers)


# The designated long-work skills: a skill whose normal run is an
# open-ended work process across phases, sources or repositories, with
# decisions, approvals or a review gate the coordinator must carry
# across boundaries, so context, quota, compaction and hand-over can
# bite mid-run. Bounded single-deliverable skills (one explanation, one
# destination, one queue, one batch of notes) are not designated: the
# always-on convention and the context-handover skill itself cover
# them, and every core line is paid on every invocation. Adding a
# skill here is a conscious decision against that criterion, recorded
# with the change; the validator then requires a generated copy in it,
# refuses a marked block in a non-designated skill, and requires the
# catalog enhancement below.
CONTEXT_CORE_SPEC = CoreSpec(
    name="context core",
    source="shared/context-core.md",
    start_marker="<!-- context-core:start -->",
    end_marker="<!-- context-core:end -->",
    targets=(
        "context-handover",
        "quiet-autonomous-work",
        "verify-codified-routine",
        "repository-analysis",
        "workflow-orchestration",
    ),
    pointers=(
        ("context-handover", "context core at the end of this file"),
        ("quiet-autonomous-work", "context core at the end of this skill"),
        ("verify-codified-routine", "context core at the end of this skill"),
        ("repository-analysis", "context core at the end of this skill"),
        ("workflow-orchestration", "context core at the end of this skill"),
    ),
    # One budget guard, on the editable source only. The generated
    # copy adds fixed markers and a generation comment, so its length
    # is a deterministic consequence of the source and byte identity
    # already protects it; a second independent budget would only be
    # a second number to keep aligned, and a tighter one silently
    # pressures editors to compress operative clauses. The guard is
    # a signal, not a cap: above it, declare the growth with the
    # equivalence inventory and raise the guard consciously in the
    # same change, or move detail into the full skill with a pointer
    # from the core. Never shorten, weaken or delete a clause to fit.
    source_max_lines=11,
    source_max_chars=4900,
    # Canonical hash of the editable source: SHA-256 over its exact
    # UTF-8 bytes. The source form below fixes LF line endings and
    # exactly one trailing LF, so exact bytes are canonical. Deliberate
    # friction, updated only consciously with a source change and
    # declared as such in the same change: identity between copies
    # plus keyword markers proved too weak at fresh review, because a
    # weakening applied to the source and regenerated everywhere would
    # otherwise pass.
    sha256=(
        "8f63e39218b1c7a22adfd6123e4eb4c82d5ccd4f0980d00307a878c9be250cee"
    ),
    required_markers=(
        "three meters, never conflated",
        "estimates are never exact",
        "subagent cannot self-measure",
        "one context line",
        "one user interface",
        "decision package",
        "never block for a report",
        "worker lifecycle",
        "no gate declared while deletable chats remain",
        "preventive estimate",
        "provisional configurable guardrails",
        "required review as a non-optional line",
        "installed context-handover governs in full",
        "checkpoint canonical state in a durable location",
        "operational report to recorded origin, user only in "
        "coordination",
        "work plus required review",
        "checkpoint canonical state",
        "never a temporary folder",
        "state on disk is the truth",
        "resume contract/expected returns recorded",
        "automatic only inside approved run",
        "announce-and-ask default or declared manual",
        "claim exactly once",
        "reconcile expired returns",
        "watchdog armed and verified before work opens or waiting begins",
        "evidence before the return message",
        "manual-declared with user told first",
        "watchdog only while chain open",
        "default: stay and manage compaction",
        "decision test",
        "never threshold alone, never silently",
        "visibility protocol",
        "title front-loads run sequence, unit and role",
        "first user-visible message",
        "review is a quality gate, never cut",
        "never cut scope, quality, subagents or review",
        "unit is not done",
        "never propagate hand-over down to workers",
        "staffing by size",
        "behavioural, not deterministic",
        "no compaction hook exists",
        "no pending citation",
        "chat fate, intermediate object state",
        "draft labelled under review",
        "silence is not invisibility",
        "context-handover",
    ),
    min_bullets=6,
    enhancer="context-handover",
    provenance_phrase="context core",
)
CORE_REGISTRY = (CONTEXT_CORE_SPEC,)
CONTEXT_CORE_START = CONTEXT_CORE_SPEC.start_marker
CONTEXT_CORE_END = CONTEXT_CORE_SPEC.end_marker
CONTEXT_CORE_SKILLS = CONTEXT_CORE_SPEC.targets

# Designated selective-install declarations, enumerated here and
# executed here: every declaration below must be present in live
# text, and removing any one fails validation. The catalog
# enhanced_by relations for the designated skills are executed in
# check_generated_cores alongside these.
SELECTIVE_INSTALL_DECLARATIONS = (
    ("docs/context-transparency.md",
     "selective install never loses the minimum"),
    ("docs/agent-behaviour.md",
     "selective install never loses the minimum even without this convention"),
    ("docs/installation.md",
     "generated core copies travel inside the designated skill folders"),
    ("skills/README.md",
     "selective install never loses the minimum"),
    ("skills/context-handover/SKILL.md",
     "selective install never loses the minimum even without this "
     "skill or the convention"),
    ("skills/context-handover/SKILL.md",
     "context core at the end of this file"),
    ("skills/quiet-autonomous-work/SKILL.md",
     "context core at the end of this skill"),
    ("skills/verify-codified-routine/SKILL.md",
     "context core at the end of this skill"),
    ("skills/repository-analysis/SKILL.md",
     "context core at the end of this skill"),
    ("skills/context-handover/README.md",
     "installing one of them alone never loses the minimum"),
    ("skills/quiet-autonomous-work/README.md",
     "the core is the minimum without it"),
    ("skills/verify-codified-routine/README.md",
     "the core is the minimum without it"),
    ("skills/repository-analysis/README.md",
     "the core is the minimum without it"),
    ("provenance/context-handover/README.md",
     "generated context core copy"),
    ("provenance/quiet-autonomous-work/README.md",
     "generated context core copy"),
    ("provenance/verify-codified-routine/README.md",
     "generated context core copy"),
    ("provenance/repository-analysis/README.md",
     "generated context core copy"),
    ("README.md",
     "carries the generated context core the long-work skills also carry"),
    ("docs/README.md",
     "generated context core"),
    # One carries-the-copy declaration per designated line in the
    # skills guide: the phrase must occur five times, so removing
    # any one designated line refuses.
    ("skills/README.md",
     "carries the generated context core copy", 5),
    # Anchored to the frontmatter surface itself: the phrase in
    # the body does not satisfy the frontmatter declaration.
    ("skills/context-handover/SKILL.md",
     "carries the generated context core the long-work skills also carry",
     1, "frontmatter"),
    ("skills/context-handover/evals/cases.json",
     "a designated long-work skill is installed alone"),
    ("provenance/context-handover/recreation-from-zero.md",
     "generated context core copy inside the skill"),
)
# Surfaces that enumerate the designated long-work skills in prose.
# The enumeration itself is derived from CONTEXT_CORE_SPEC.targets in
# check_selective_install_declarations, never hand-copied here, so a
# new designation refuses until every enumeration names it.
DESIGNATED_ENUMERATION_SURFACES = (
    "docs/context-transparency.md",
    "docs/agent-behaviour.md",
    "skills/README.md",
    "skills/context-handover/SKILL.md",
    "skills/context-handover/README.md",
)

# Core markers anywhere in the repository: the only files that may
# carry a context-core or output-core marker are the designated
# surfaces below and the baseline exceptions declared here —
# this validator, which defines the markers, and
# the two test files that plant them. A marked block added to docs,
# a README, WORKFLOW.md, provenance, a Space template or an
# automation refuses.
CORE_MARKER_BASELINE_EXCEPTIONS = frozenset({
    "build_skills.py",
    "tests/test_validator.py",
    "tests/test_governed_values.py",
})
# The closed marker grammar, one definition for validator and
# sync: an HTML comment whose whole content is optional Unicode
# whitespace, context-core or output-core, optional whitespace,
# a colon, optional whitespace, start or end, optional
# whitespace, case-insensitive. Anything else, an attribute or
# extra dashes included, is not a core marker.
CORE_MARKER_RE = re.compile(
    r"<!--\s*(context|output)-core\s*:\s*(start|end)\s*-->",
    re.IGNORECASE,
)


def core_marker_matches(raw: bytes):
    """Every core marker in raw, declared encodings, any offset.

    The single scan definition: UTF-8 text plus lossy UTF-16/32
    byte patterns at any offset. Returns (kind, side, exact)
    triples; exact means the canonical ASCII form.
    """
    texts = [raw.decode("utf-8", errors="replace")]
    for encoding in ("utf-16-le", "utf-16-be",
                     "utf-32-le", "utf-32-be"):
        width = 2 if "16" in encoding else 4
        for offset in range(width):
            decoded = raw[offset:].decode(encoding, errors="replace")
            if decoded not in texts:
                texts.append(decoded)
    matches = []
    for text in texts:
        for match in CORE_MARKER_RE.finditer(text):
            kind = match.group(1).lower()
            side = match.group(2).lower()
            exact = match.group(0) == f"<!-- {kind}-core:{side} -->"
            matches.append((kind, side, exact))
    return matches


def _core_marker_allowed(rel: str, kind: str) -> bool:
    if rel in CORE_MARKER_BASELINE_EXCEPTIONS:
        return True
    if kind == "context":
        return rel in {
            f"skills/{name}/SKILL.md" for name in CONTEXT_CORE_SPEC.targets
        }
    return (
        (rel.startswith("skills/") and rel.endswith("/SKILL.md")
         and rel.count("/") == 2)
        or rel == "automations/repository-watch/analysis-prompt.md"
    )


def check_core_markers_repository(errors: list[str]) -> None:
    """Scan the real repository for core markers, baseline declared.

    Every authored file is scanned. Declared generated-artefact
    baseline, coherent across the validator: .git, dist,
    __pycache__ and .pyc files are generated output, not authored
    surfaces, and are excluded from the scan. Authored encodings
    declared and scanned as lossy byte patterns at any offset:
    UTF-8, UTF-16 and UTF-32, with or without byte-order mark; a
    marker present refuses even misaligned by a prefix or with
    the rest of the file corrupt. A
    context-core or output-core marker, in exact or variant form,
    outside its designated surfaces and the baseline exceptions is
    an error; in an allowed skill surface a non-canonical variant
    form is an error too.
    """
    for path in iter_text_files():
        rel = path.relative_to(ROOT).as_posix()
        matches = core_marker_matches(path.read_bytes())
        for kind, side, exact in matches:
            if not _core_marker_allowed(rel, kind):
                errors.append(
                    f"{rel}: marked {kind} core block outside its "
                    "designated surfaces; core markers live only in "
                    "the designated skills (context core), every skill "
                    "and the copyable analysis prompt (output core), "
                    "and the baseline exceptions declared in the "
                    "specification"
                )
                break
            if rel not in CORE_MARKER_BASELINE_EXCEPTIONS and not exact:
                errors.append(
                    f"{rel}: non-canonical {kind} core marker form; "
                    "the closed grammar allows only the canonical "
                    "form on designated surfaces"
                )
                break
        if rel not in CORE_MARKER_BASELINE_EXCEPTIONS:
            for kind in ("context", "output"):
                if not _core_marker_allowed(rel, kind):
                    continue
                for side in ("start", "end"):
                    count = sum(
                        1 for k, s, _ in matches
                        if k == kind and s == side
                    )
                    if count > 1:
                        errors.append(
                            f"{rel}: {count} {kind} core {side} "
                            "markers across the declared encodings; "
                            "exactly one marker pair per designated "
                            "surface"
                        )


def check_selective_install_declarations(errors: list[str]) -> None:
    """Every enumerated designated declaration, executed.

    Active only when the context core is present in the tree (its
    source or a designated skill), so a partial fixture without the
    feature does not invent declarations; once active, every
    enumerated surface must exist and carry its declaration in live
    text.
    """
    active = (ROOT / CONTEXT_CORE_SPEC.source).is_file() or any(
        (ROOT / "skills" / name / "SKILL.md").is_file()
        for name in CONTEXT_CORE_SPEC.targets
    )
    if not active:
        return
    for declaration in SELECTIVE_INSTALL_DECLARATIONS:
        rel, phrase = declaration[0], declaration[1]
        min_count = declaration[2] if len(declaration) > 2 else 1
        path = ROOT / rel
        if not path.is_file():
            errors.append(
                f"{rel}: missing; it carries a designated "
                "selective-install declaration enumerated in the "
                "specification"
            )
            continue
        raw = _read_utf8_surface(rel, errors)
        if raw is None:
            continue
        scope = declaration[3] if len(declaration) > 3 else None
        if scope == "frontmatter":
            frontmatter = parse_frontmatter(raw) or {}
            surface = frontmatter.get("description", "")
        else:
            surface = raw if rel.endswith(".json") else live_text(raw)
        if surface.lower().count(phrase) < min_count:
            errors.append(
                f"{rel}: designated selective-install declaration "
                f"missing or hidden: {phrase!r}"
            )
    designated = [name for name in CONTEXT_CORE_SPEC.targets
                  if name != CONTEXT_CORE_SPEC.enhancer]
    enumeration = ", ".join(designated[:-1]) + " and " + designated[-1]
    for rel in DESIGNATED_ENUMERATION_SURFACES:
        path = ROOT / rel
        if not path.is_file():
            continue
        surface_text = _read_utf8_surface(rel, errors)
        if surface_text is None:
            continue
        prose = re.sub(
            r"\s+", " ", live_text(surface_text).lower())
        if enumeration not in prose:
            errors.append(
                f"{rel}: designated long-work enumeration is stale; "
                f"it must name {enumeration!r}, derived from the "
                "context-core registry, so a new designation cannot "
                "drift out of the prose enumerations"
            )



def extract_context_cores(text: str) -> list[str]:
    return extract_marked_cores(text, CONTEXT_CORE_START, CONTEXT_CORE_END)


def _registry_errors() -> list[str]:
    errors = []
    sources = [spec.source for spec in CORE_REGISTRY]
    if len(sources) != len(set(sources)):
        errors.append("core registry: duplicate editable source")
    markers = [
        marker
        for spec in CORE_REGISTRY
        for marker in (spec.start_marker, spec.end_marker)
    ]
    if len(markers) != len(set(markers)):
        errors.append("core registry: duplicate core marker")
    for spec in CORE_REGISTRY:
        if len(spec.targets) != len(set(spec.targets)):
            errors.append(f"core registry: {spec.name} duplicates a target")
        if set(spec.pointer_map) != set(spec.targets):
            errors.append(
                f"core registry: {spec.name} pointers do not match targets"
            )
    return errors


def _validate_core_source(
    spec: CoreSpec, raw: bytes, errors: list[str]
) -> str | None:
    """Validate the one editable source; return its text when readable."""
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        errors.append(f"{spec.source}: {spec.name} source is not valid UTF-8")
        return None
    if b"\r" in raw:
        errors.append(
            f"{spec.source}: {spec.name} source must use LF line endings; "
            "generated copies are byte-identical to the source"
        )
    if not text.startswith("## ") or text.startswith("\n"):
        errors.append(
            f"{spec.source}: {spec.name} source is one detached logical "
            "block beginning with its level-2 heading"
        )
    if not text.endswith("\n") or text.endswith("\n\n"):
        errors.append(
            f"{spec.source}: {spec.name} source must end with exactly "
            "one trailing LF"
        )
    if spec.start_marker in text or spec.end_marker in text:
        errors.append(
            f"{spec.source}: {spec.name} source carries no copy markers; "
            "the generator adds them around the generated copy"
        )
    if len(text.splitlines()) > spec.source_max_lines or len(text) > spec.source_max_chars:
        errors.append(
            f"{spec.source}: {spec.name} source is "
            f"{len(text.splitlines())} lines and {len(text)} characters, "
            f"over its {spec.source_max_lines}-line and "
            f"{spec.source_max_chars}-character budget guard; do not "
            "compress or weaken operative clauses to fit: restore the "
            "logic and raise the guard consciously in the same change "
            "with the equivalence inventory and the four size/budget "
            "numbers, or move the detail into the full skill with a "
            "pointer from the core"
        )
    actual_hash = hashlib.sha256(raw).hexdigest()
    if actual_hash != spec.sha256:
        errors.append(
            f"{spec.source}: {spec.name} source hash mismatch; the "
            "source changed without the canonical hash in "
            "build_skills.py being updated consciously in the same "
            "change, after re-reading the core as a behaviour change "
            f"(expected {spec.sha256}, found {actual_hash})"
        )
    bullets = [line for line in text.splitlines() if line.startswith("- ")]
    lowered = text.lower()
    missing = [marker for marker in spec.required_markers if marker not in lowered]
    if missing or len(bullets) < spec.min_bullets or len(text) < 1200:
        errors.append(
            f"{spec.source}: {spec.name} source is too short or missing "
            f"minimum logics {missing!r}; the canonical core must carry "
            "every minimum logic, not a stub"
        )
    return text


def _generated_core_block(spec: CoreSpec, source_raw: bytes) -> bytes:
    return (
        spec.start_marker.encode("utf-8")
        + b"\n"
        + spec.generated_comment.encode("utf-8")
        + b"\n"
        + source_raw
        + spec.end_marker.encode("utf-8")
    )


def _marked_block_span(
    spec: CoreSpec, raw: bytes, rel: str, errors: list[str]
) -> tuple[int, int] | None:
    start_marker = spec.start_marker.encode("utf-8")
    end_marker = spec.end_marker.encode("utf-8")
    starts = raw.count(start_marker)
    ends = raw.count(end_marker)
    # One marker definition for validator and sync: variant
    # forms, Unicode whitespace and encoded duplicates count
    # too, and refuse the whole sync before any write.
    kind = "context" if "context" in spec.name else "output"
    scanned = [
        (side, exact) for k, side, exact in core_marker_matches(raw)
        if k == kind
    ]
    if (
        len(scanned) != starts + ends
        or any(not exact for _, exact in scanned)
    ):
        errors.append(
            f"{rel}: non-canonical, variant or encoded {spec.name} "
            "marker present; the generator refuses it without "
            "partial writes"
        )
        return None
    if starts != 1 or ends != 1:
        errors.append(
            f"{rel}: exactly one {spec.name} start and one end marker "
            f"required, found {starts} start and {ends} end; the "
            "generator refuses missing, duplicated or stray markers"
        )
        return None
    start = raw.index(start_marker)
    end = raw.index(end_marker)
    if end < start:
        errors.append(f"{rel}: {spec.name} markers are out of order")
        return None
    return start, end + len(end_marker)


def sync_cores(check: bool = False) -> int:
    """Materialise generated core copies, or report stale ones.

    Generation happens in authoring, not only at packaging or install
    time, so the minimum travels in a hand-copied folder, a single
    skill zip and another harness. Every source and target is checked
    before any file is written: a missing source, a hash mismatch, a
    missing designated skill or missing/duplicated markers refuse the
    whole sync with a plain message and no partial writes. With
    check=True nothing is ever written; stale copies are named and the
    exit code is 1.
    """
    errors = _registry_errors()
    planned: list[tuple[Path, str, bytes, bytes]] = []
    stale: list[str] = []
    for spec in CORE_REGISTRY:
        source_path = ROOT / spec.source
        if source_path.is_symlink() or any(
            parent.is_symlink() for parent in source_path.parents
            if ROOT in parent.parents or parent == ROOT
        ):
            errors.append(f"{spec.source}: source or ancestor is a symlink; sync refuses")
            continue
        if not source_path.is_file():
            errors.append(
                f"{spec.source}: missing; it is the one editable source "
                f"of the {spec.name}"
            )
            continue
        source_raw = source_path.read_bytes()
        if _validate_core_source(spec, source_raw, errors) is None:
            continue
        generated = _generated_core_block(spec, source_raw)
        for name in spec.targets:
            rel = f"skills/{name}/SKILL.md"
            path = ROOT / rel
            if path.is_symlink() or any(
                parent.is_symlink() for parent in path.parents
                if ROOT in parent.parents or parent == ROOT
            ):
                errors.append(
                    f"{rel}: designated skill file or ancestor is a symlink; sync "
                    "refuses to replace it or write outside the repository"
                )
                continue
            if not path.is_file():
                errors.append(
                    f"{rel}: missing; it is a designated skill and must "
                    f"carry the generated {spec.name} copy"
                )
                continue
            raw = path.read_bytes()
            span = _marked_block_span(spec, raw, rel, errors)
            if span is None:
                continue
            if not _exactly_one_marker_pair_in(
                live_text(raw.decode("utf-8", errors="replace")),
                spec.start_marker, spec.end_marker,
            ):
                errors.append(
                    f"{rel}: marked {spec.name} block is hidden in a "
                    "code fence or HTML comment; generated copies sit "
                    "in live procedure text"
                )
                continue
            existing = next((item for item in planned if item[0] == path), None)
            base = existing[3] if existing else raw
            span2 = _marked_block_span(spec, base, rel, errors)
            if span2 is None:
                continue
            updated = base[:span2[0]] + generated + base[span2[1]:]
            if updated != raw:
                if rel not in stale:
                    stale.append(rel)
                if existing:
                    planned[planned.index(existing)] = (path, rel, raw, updated)
                else:
                    planned.append((path, rel, raw, updated))
    if errors:
        for error in errors:
            print(f"error: {error}")
        return 1
    if check:
        if stale:
            for rel in stale:
                print(
                    f"error: {rel}: generated core copy is stale; run "
                    "python3 build_skills.py --sync-cores"
                )
            return 1
        print("Generated core copies are up to date.")
        return 0
    if not planned:
        print("Generated core copies are already up to date.")
        return 0
    staged: list[tuple[Path, Path, str, bytes]] = []
    written: list[tuple[Path, str, bytes]] = []
    try:
        for path, rel, original, updated in planned:
            mode = path.stat().st_mode
            with tempfile.NamedTemporaryFile(
                mode="wb", dir=path.parent, prefix=".core-sync-", delete=False
            ) as handle:
                handle.write(updated)
                temporary = Path(handle.name)
            temporary.chmod(mode)
            staged.append((temporary, path, rel, original))
        for temporary, path, rel, original in staged:
            temporary.replace(path)
            written.append((path, rel, original))
    except OSError as exc:
        rollback_errors = []
        for path, rel, original in written:
            try:
                mode = path.stat().st_mode
                with tempfile.NamedTemporaryFile(
                    mode="wb", dir=path.parent, prefix=".core-sync-",
                    delete=False,
                ) as handle:
                    handle.write(original)
                    rollback = Path(handle.name)
                rollback.chmod(mode)
                rollback.replace(path)
            except OSError as rollback_exc:
                rollback_errors.append(f"{rel}: {rollback_exc}")
        print(f"error: could not write generated core copy: {exc}")
        if written and not rollback_errors:
            print("error: copies already written were rolled back")
        for rollback_error in rollback_errors:
            print(f"error: rollback failed for {rollback_error}")
        return 1
    finally:
        for temporary, _path, _rel, _original in staged:
            temporary.unlink(missing_ok=True)
    for _path, rel, _original in written:
        print(f"Updated generated core copy: {rel}")
    return 0


def check_generated_cores(errors: list[str], dirs: list[Path]) -> None:
    """Generated core copies are byte-identical to their one source.

    Provable properties only: the source is present once in the
    registry and on disk, inside its budget guard and matching its
    canonical
    hash; each designated skill carries exactly one marked block,
    byte-identical to the generated block built from the source, in
    live procedure text with its tailored pointer; a marked block in
    a non-designated skill fails; and each designated skill other
    than the enhancer is enhanced_by the enhancer in the catalog,
    proposed alongside and never a hard dependency. No semantic
    absence elsewhere is promised: a reformatted copy outside the
    designated skills is a quotation or drift to correct in review.
    A partial fixture with neither source, designated skill nor marked
    block does not activate the check; once any part is present, the
    whole registered shape is required.
    """
    errors.extend(_registry_errors())
    by_name = {folder.name: folder for folder in dirs}
    texts: dict[str, str] = {}
    raw_texts: dict[str, bytes] = {}
    for name, folder in by_name.items():
        skill_md = folder / "SKILL.md"
        if skill_md.is_file():
            raw = skill_md.read_bytes()
            raw_texts[name] = raw
            try:
                texts[name] = raw.decode("utf-8")
            except UnicodeDecodeError:
                _read_utf8_surface(f"skills/{name}/SKILL.md", errors)
                texts[name] = ""
    for name, text in texts.items():
        variant_markers = len(re.findall(r"<!--\s*(?:context|output)-core\s*:\s*(?:start|end)\s*-->", text, re.IGNORECASE))
        exact_markers = sum(text.count(f"<!-- {core}-core:{edge} -->") for core in ("context", "output") for edge in ("start", "end"))
        if variant_markers != exact_markers:
            errors.append(f"skills/{name}/SKILL.md: non-canonical core marker form")
    for spec in CORE_REGISTRY:
        source_path = ROOT / spec.source
        active = (
            source_path.is_file()
            or any(name in texts for name in spec.targets)
            or any(
                spec.start_marker in text or spec.end_marker in text
                for text in texts.values()
            )
        )
        if not active:
            continue
        if not source_path.is_file():
            errors.append(
                f"{spec.source}: missing; it is the one editable source "
                f"of the {spec.name} the designated skills carry as "
                "generated copies"
            )
            continue
        source_raw = source_path.read_bytes()
        source_text = _validate_core_source(spec, source_raw, errors)
        if source_text is None:
            continue
        generated = _generated_core_block(spec, source_raw)
        for name in spec.targets:
            rel = f"skills/{name}/SKILL.md"
            if name not in texts:
                errors.append(
                    f"{rel}: missing; it is a designated skill and must "
                    f"carry the generated {spec.name} copy"
                )
                continue
            raw = raw_texts[name]
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                _read_utf8_surface(rel, errors)
                continue
            span = _marked_block_span(spec, raw, rel, errors)
            if span is not None:
                start, end = span
                if raw[start:end] != generated:
                    errors.append(
                        f"{rel}: generated {spec.name} copy differs from "
                        f"{spec.source}; do not edit this copy, edit the "
                        "source and run python3 build_skills.py "
                        "--sync-cores"
                    )
                if not _exactly_one_marker_pair_in(
                        live_text(text), spec.start_marker,
                        spec.end_marker):
                    errors.append(
                        f"{rel}: generated {spec.name} copy must sit in "
                        "the live procedure text, not inside a code "
                        "fence or HTML comment where it reads as a "
                        "quoted example"
                    )
            pointer = spec.pointer_map[name]
            if pointer not in live_text(text):
                errors.append(
                    f"{rel}: tailored pointer to the {spec.name} "
                    "missing; the procedure must reach the core from "
                    "the work, not only append it"
                )
            provenance = ROOT / "provenance" / name / "README.md"
            if provenance.is_file() and spec.provenance_phrase not in live_text(
                provenance.read_text(encoding="utf-8")
            ).lower():
                errors.append(
                    f"provenance/{name}/README.md: {spec.name} not "
                    "recorded; a touched designated skill declares the "
                    "cross-cutting core in its provenance note"
                )
        for name, text in sorted(texts.items()):
            if name not in spec.targets and (
                spec.start_marker in text or spec.end_marker in text
            ):
                errors.append(
                    f"skills/{name}/SKILL.md: marked {spec.name} block "
                    "in a non-designated skill; designate it consciously "
                    "in the core registry against the long-work "
                    "criterion, with the catalog enhancement, or remove "
                    "the marked block"
                )
        if spec.enhancer is None:
            continue
        catalog_path = ROOT / "catalog.json"
        items = {}
        if catalog_path.is_file():
            try:
                catalog = json.loads(catalog_path.read_text(encoding="utf-8"), object_pairs_hook=_no_duplicate_json_keys, parse_constant=_reject_json_constant)
            except (json.JSONDecodeError, UnicodeDecodeError, ValueError, RecursionError):
                catalog = None
            if isinstance(catalog, dict) and isinstance(catalog.get("items"), list):
                items = {
                    item.get("id"): item
                    for item in catalog["items"]
                    if isinstance(item, dict)
                }
        for name in spec.targets:
            if name == spec.enhancer:
                continue
            item = items.get(name)
            enhanced = item.get("enhanced_by", []) if item else []
            if not isinstance(enhanced, list) or spec.enhancer not in enhanced:
                errors.append(
                    f"catalog.json: {name!r} is a designated long-work "
                    f"skill but is not enhanced_by {spec.enhancer!r}; "
                    "selective install must propose the full procedure "
                    "alongside the generated core copy"
                )


def check_context_core(errors: list[str], dirs: list[Path]) -> None:
    check_generated_cores(errors, dirs)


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
                errors.append(
                    f"{folder.relative_to(ROOT).as_posix()}: missing "
                    "README.md; the inventoried delivery surface lives there"
                )
                continue
            text = live_text(readme.read_text(encoding="utf-8"))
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



CONTEXT_FRAGMENT_START = "<!-- context-transparency:start -->"
CONTEXT_FRAGMENT_END = "<!-- context-transparency:end -->"
# Every always-on line is paid in every session by every user, so the
# fragment carries a length budget guard the validator enforces, not
# just a hope that editors stay brief. The guard is a signal, not a
# cap: above it, declare the growth with the equivalence inventory and
# raise the guard consciously in the same change, or move detail into
# the full skill with a pointer. Never compress an operative clause
# to fit it (WORKFLOW.md, "Budgets are guards, never caps").
CONTEXT_FRAGMENT_MAX_LINES = 40
CONTEXT_FRAGMENT_MAX_CHARS = 5900
# Canonical hash of the fragment: SHA-256 over its UTF-8 bytes, markers
# included, line endings normalised to LF, exactly one trailing LF.
# This is deliberate friction, not a checksum to refresh mechanically:
# any legitimate fragment change updates this hash consciously in the
# same change, after re-reading the fragment as a behaviour change.
# Keyword markers alone proved too weak: a fresh reviewer deleted the
# review staffing, inverted the colour actions and added a quota
# exception that skipped review, and substring checks still passed.
CONTEXT_FRAGMENT_SHA256 = (
    "09d6690353ef8ba187dbffaa373b170b16ea4873ab07a746343c75af2c08f1cf"
)
CONTEXT_FRAGMENT_MARKERS = (
    "reporting: on (on | quiet | off)",
    "context-line language",
    "200,000 absolute tokens (provisional",
    "yellow 70%, red 85% of the compaction trigger",
    "quota warning: 85% (percentage only); resume default: announce-and-ask",
    "watchdog local check: 60s, max armed: 7d, open chain only",
    "three meters, never conflated",
    "an estimate, never exact",
    "cannot self-measure",
    "never invent a value",
    "preventive estimate",
    "required review",
    "measure/report baseline",
    "one context line",
    "one user interface",
    "decision package",
    "never block for a report",
    "worker lifecycle",
    "no gate declared while deletable chats remain",
    "compactions since last report",
    "quiet reports only yellow, red, quota warnings",
    "state checkpointing in an approved run continues",
    "first guardrail to fire governs",
    "green: continue, checkpoint at unit boundaries",
    "yellow: finish unit, no large new phase without telling user, "
    "checkpoint state",
    "red: stable point, verify, write state, stay/manage compaction",
    "default: stay and manage compaction",
    "fresh chat only for fresh-eyes review, substantial planned unit/"
    "verified state, demonstrated pollution, real parallelism",
    "never for a threshold alone, never silently",
    "announce in origin",
    "first user-visible message stands alone (origin, purpose, "
    "state, return",
    "parallelism sequenced by quota",
    "workers designed to be opened: no user action, no pending "
    "citation; operational return to recorded origin",
    "deep dive each intermediate step, decide, record decision "
    "with reason",
    "the run coordination chat",
    "review/reverify/analysis chats deleted, never archived",
    "no pending citation",
    "chat fate, intermediate object state",
    "draft labelled under review",
    "silence is not invisibility",
    "operational report back to recorded origin",
    "quota warning overrides green context",
    "warn before starting if quota may not cover",
    "user decides",
    "never cut scope, quality, subagents or review for quota",
    "checkpoint stable point, stop before exhaustion",
    "resume after reset",
    "state on disk is the truth, conversation a cache",
    "resume contract/expected returns recorded",
    "automatic resumption only inside approved run",
    "announce-and-ask otherwise, manual if declared",
    "claim exactly once, reconcile expired returns",
    "open return requires watchdog armed and verified before work "
    "opens or waiting begins",
    "evidence written before the return message",
    "manual-declared and user told first only when arming fails",
    "watchdog only while chain open",
    "no quota event, missed executions are not recovered",
    "never a temporary folder",
    "never propagate hand-over order down to running workers",
    "re-read state/rules, declare disk versus summary only",
    "behavioural, not deterministic",
    "no compaction hook exists",
    "review is a quality gate, never cut for context/quota",
    "small planned unit at boundary, or task with complete pointers, "
    "one fresh reviewer",
    "unit group/whole development, code-review-and-quality review",
    "before merge, multi-level including adversarial",
    "another complete fresh round after substantive fixes",
    "small autonomous tasks follow standard method unless declared risk",
    "fresh means fresh chat with pointers",
    "pressure changes staffing/sequence, never whether it happens",
    "if required review cannot run, unit is not done",
    "self-review is pre-check, not substitute",
    "title front-loads run sequence, unit and role",
)
WORKFLOW_FRAGMENT_START = "<!-- workflow-orchestration:start -->"
WORKFLOW_FRAGMENT_END = "<!-- workflow-orchestration:end -->"
# The second always-active convention, separate from context
# transparency with independent consent and refusal. Same protection
# shape: declared real size, budget guard above the complete text
# (2,403 characters in 13 lines as published, guard 2,600 characters
# and 16 lines), canonical hash updated only consciously with a
# fragment change, never a clause compressed to fit the guard.
WORKFLOW_FRAGMENT_MAX_LINES = 16
WORKFLOW_FRAGMENT_MAX_CHARS = 2600
WORKFLOW_FRAGMENT_SHA256 = (
    "1728a3dca4ad5ae152a8fe38dadcb2f287afee572e608ea68aa4fb55eb32ff60"
)
WORKFLOW_FRAGMENT_MARKERS = (
    "declaration language: user's language",
    "question form: hybrid",
    "preferred rhythm when both tools are legitimate: whole frontier",
    "worker chat names: run sequence, unit and role front-loaded",
    "before non-trivial building or decision work, declare the route",
    "before phase 1",
    "tool or named fallback per phase",
    "allowed effects",
    "smallest legal form: one line naming intent and exit criterion",
    "pure information and comparative analysis declare no building route",
    "the signal is the state of the work and chooses the tool",
    "missing intent, interview first, then attack the formed decision "
    "by grilling",
    "doubtful facts, research before questions",
    "a dispatcher contains its targets",
    "questions come after research, with solution options, trade-offs "
    "and a motivated recommendation",
    "free alternative and ask-me-again are always allowed",
    "full logic: the workflow-orchestration skill",
    "decision sheet and the complete artefact arrive together, "
    "openable where cited",
    "fresh-chat reviewer goes first, the person last",
    "merge and release are separate gates, never inherited",
    "checkable stop: a deviation from the declared route stops the work",
    "an effect not listed in the declaration is not allowed",
)
CONTEXT_GUIDE_MARKERS = (
    "three meters",
    "per conversation",
    "aggregate",
    "cannot self-measure",
    "capability test",
    "four points only",
    "context line",
    "preventive estimate",
    "required review as a non-optional line",
    "baseline",
    "green",
    "yellow",
    "red",
    "quota warning",
    "overrides green context",
    "absolute tokens",
    "provisional",
    "reporting off never turns off state checkpointing",
    "always on once installed",
    "declined, removed or never synchronised means it is not active",
    "proposed once",
    "exactly what will be added",
    "behavioural, not deterministic",
    "no compaction hook",
    "estimates",
    "review is a quality gate, never the cut",
    "small planned unit at its boundary, or a task with complete pointers",
    "one fresh reviewer",
    "unit group or a whole development gets a code-review-and-quality review",
    "before a pull request merges, review is multi-level",
    "adversarial review",
    "another complete fresh round",
    "small autonomous tasks follow the standard method unless declared risk",
    "fresh means a fresh chat with pointers",
    "if the required review cannot run yet, the unit is not done",
    "self-review",
    "nothing is cut: not scope, not quality, not subagents, not review",
    "warns before starting if quota may not cover",
    "you decide whether to proceed",
    "checkpoints state at a stable point and stops before exhaustion",
    "resuming after the reset",
    "default when context fills is to stay in this conversation and "
    "manage compaction well",
    "a numeric threshold alone never opens a chat",
    "never silently",
    "before a fresh chat opens, muse writes in this chat why it opens",
    "the first message you see in the new chat",
    "titles are distinguishable by unit and role",
    "title front-loads run sequence, unit and role",
    "run a 2-4 letter run code",
    "never reused, recorded in the state register",
    "no status in the title",
    "the report returns to this chat",
    "if those messages cannot be written, the chat is not opened",
    "context core in the long-work skills",
    "quiet-autonomous-work",
    "verify-codified-routine",
    "repository-analysis",
    "workflow-orchestration",
    "one editable source",
    "shared/context-core.md",
    "generated copies",
    "byte-identical to that source",
    "do not edit this copy",
    "selective install never loses the minimum",
    "open-ended work process",
    "bounded single-deliverable skills are not designated",
    "paid on every invocation",
    "never a hard dependency",
    "canonical hash",
    "across phases, sources or repositories",
    "decisions, approvals or a review gate the coordinator carries "
    "across boundaries",
    "can bite mid-run",
    "the convention covers them",
    "deliberately omits the detail",
    "baseline measurement in a fresh chat, reporting "
    "configuration, subagent launch and report discipline",
    "declared boundary of the minimum",
    "no semantic promise of absence anywhere",
    "a reformatted copy elsewhere is a quotation or drift to "
    "correct in review",
    "a core marker anywhere else in the repository",
    "the output quality core has not migrated to the registry yet",
    "declared debt, not a second silent architecture",
    "presence is provable",
    "absence of an added negation outside the hashed fragment and "
    "core source is not provable in general",
    "resume contract",
    "automatic resumption only inside an approved run",
    "announce-and-ask is the general default",
    "manual resumption is declared in the state",
    "idempotent claim",
    "expected-returns register",
    "expired return is reconciled, not assumed failed",
    "one watchdog per run is armed and verified",
    "before the work chat opens or coordination waits",
    "manual-declared waiting, told to you first",
    "a declaration, not a protection",
    "exactly-once claim",
    "there is no quota event",
    "missed executions are not recovered",
)
CONTEXT_INSTALLATION_MARKERS = (
    # English ready prompt.
    "context-transparency convention",
    "show me exactly the fragment",
    "apply it only if i confirm",
    "under conventions",
    "state transitions in docs/installation.md",
    "do not propose it again",
    "unless the fragment itself changes",
    # Italian ready prompt: the same logic, protected the same way.
    "convenzione di trasparenza del contesto",
    "mostrami esattamente il frammento",
    "applicalo solo se confermo",
    "registra nel registro, sotto conventions",
    "transizioni di stato",
    "non riproporla a meno che il frammento stesso cambi",
    # Executable register schema: key, fields, configuration names.
    '"conventions": {',
    '"context-transparency": {',
    '"state": "installed"',
    '"fragment_hash":',
    '"installed_fragment_hash":',
    '"refused_fragment_hash":',
    '"rules_file":',
    '"configuration": {',
    '"reporting":',
    '"context_line_language":',
    '"checkpoint_alarm_absolute_tokens":',
    '"yellow_percent_of_compaction_trigger":',
    '"red_percent_of_compaction_trigger":',
    '"quota_warning_percent":',
    '"resume_default_policy":',
    '"watchdog_poll_seconds":',
    '"watchdog_max_poll_seconds":',
    '"watchdog_max_armed_hours":',
    '"proposed_at":',
    '"updated_at":',
    "a missing key means never proposed and not active",
    # Canonical hash definition.
    "utf-8 bytes of the exact fragment text",
    "markers included",
    "line endings normalised to lf",
    "exactly one trailing lf",
    "no other leading or trailing whitespace",
    # Deterministic destination.
    "`agents.md` in the instance home",
    "never creates a second rules file silently",
    "records the chosen local path in `rules_file`",
    # Complete state transitions.
    "**never proposed**",
    "**installed**",
    "**declined**",
    "**update available**",
    "**update accepted**",
    "**update refused**",
    "**removed**",
    "**locally edited**",
    "**configuration changed by asking**",
    "preserving the recorded configuration",
    "`rules_file: null`",
    "whatever the current state",
    "merge writes the merged fragment",
    "overwrite lists exactly which local changes would be lost",
    "not proposed again at every sync",
    "always on only once installed",
    "declined, removed or never synchronised means not active",
    "does not reopen a declined choice",
)
# Declared copyable exception: ready prompts and the executable
# register schema live in copyable fences, checked in copyable text
# (fences kept, comment spans removed). Every other installation
# marker is prose and is checked in live text.
CONTEXT_INSTALLATION_COPYABLE_MARKERS = frozenset(
    CONTEXT_INSTALLATION_MARKERS[:33]
)
CONTEXT_HANDOVER_PROCEDURE_MARKERS = (
    "## resume contract and expected returns",
    "automatic-approved-run",
    "announce-and-ask",
    "manual",
    "idempotent claim",
    "expected-returns register",
    "## watchdog",
    "only while a chain is open",
    "no quota event",
    "resumption never widens scope or approval",
    "downgrade to announce-and-ask",
    "check-write-recheck",
    "reconciled once, not acted on twice",
    "absolute ceilings are 86400 poll seconds and 168 armed hours",
    "armed and verified in both branches",
    "evidence before its return message",
    "exactly once by exclusive creation",
    "manual-declared",
    "detect_watchdog.py",
    "watchdog-recipe.md",
    "open returns with a disarmed watchdog refuse",
    "disarm is recorded when no return remains open",
)
# Documents governed by the context-transparency logics. A formulation
# that cuts scope, quality, subagents or review under meter pressure
# must not survive in any of them that exists. The list names the
# prescribing forms, not the negated rule: "never cut scope, quality,
# subagents or review" is the protection and stays legal. Canonical
# surfaces are named; ephemeral development artefacts (a change's
# specification, plan and run state) are governed by pattern while
# they exist on a branch and are deleted before merge, so no finished
# run is hardcoded here.
CONTEXT_GOVERNED_DOCS = (
    "skills/context-handover/SKILL.md",
    "skills/quiet-autonomous-work/SKILL.md",
    "skills/verify-codified-routine/SKILL.md",
    "skills/repository-analysis/SKILL.md",
    "docs/agent-behaviour.md",
    "docs/context-transparency.md",
    "docs/installation.md",
    "shared/context-core.md",
)


def context_governed_docs() -> tuple[str, ...]:
    """Canonical governed docs plus artefacts in named locations.

    Governed by construction, not by pattern list: every file under
    the named folders (docs/plans/, docs/specs/, docs/decisions/,
    docs/runs/, any depth, any name or extension) and every flat
    docs/*-plan, *-spec or *-specification text file, all matched
    case-insensitively. WORKFLOW.md names these locations; an
    artefact elsewhere is drift for review, declared there.
    """
    found = list(CONTEXT_GOVERNED_DOCS)
    docs_dir = ROOT / "docs"
    if docs_dir.is_dir():
        for path in sorted(docs_dir.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(ROOT).as_posix()
            lowered = rel.lower()
            flat = "/" not in lowered[len("docs/"):]
            stem = lowered.split(".", 1)[0]
            governed = (
                lowered.startswith(("docs/plans/", "docs/specs/",
                                    "docs/decisions/", "docs/runs/"))
                or flat and stem.endswith(
                    ("-plan", "-spec", "-specification"))
            )
            if governed and rel not in found:
                found.append(rel)
    return tuple(found)


CONTEXT_FORBIDDEN_CUT_FORMULATIONS = (
    "shrink scope",
    "shrinking scope",
    "shrink the scope",
    "reduce scope",
    "reducing scope",
    "narrow scope",
    "narrowing scope",
    "skip optional subagents",
    "skipping optional subagents",
    "optional subagents",
    "skip subagents",
    "skipping subagents",
    "fewer subagents",
    "skip review",
    "skip the review",
    "skipping review",
    "review may be skipped",
    "may skip review",
    "can skip review",
    "review when convenient",
    "defer the review",
    "defer review",
    "cut quality",
    "lower quality",
    "reduce quality",
    "the agent decides whether to proceed",
)


def canonical_fragment_hash(fragment: str) -> str:
    """SHA-256 of the fragment in its canonical form.

    UTF-8 bytes of the exact text, markers included, line endings
    normalised to LF, exactly one trailing LF. The same definition
    docs/installation.md gives the installer for the register.
    """
    normalised = fragment.replace("\r\n", "\n").replace("\r", "\n")
    normalised = normalised.rstrip("\n") + "\n"
    return hashlib.sha256(normalised.encode("utf-8")).hexdigest()



def check_workflow_fragment(errors: list[str]) -> None:
    """The workflow-orchestration convention keeps its logics.

    Same hybrid protection as the context fragment: canonical hash,
    declared budget guard and operative markers for the fragment, its
    guide section and the installation protocol. The two conventions
    are separate, with independent consent and refusal, and the
    markers protect that separation in both ready prompts and in the
    register schema. Residual limit, declared: presence and alignment
    inside this enumerated perimeter are provable, behaviour is proved
    by cases, and no semantic absence outside the hashed fragment is
    promised.
    """
    behaviour = ROOT / "docs" / "agent-behaviour.md"
    if not behaviour.is_file():
        errors.append(
            "docs/agent-behaviour.md: missing; the "
            "workflow-orchestration always-on fragment lives there"
        )
        return
    text = _read_utf8_surface("docs/agent-behaviour.md", errors)
    if text is None:
        return
    starts = text.count(WORKFLOW_FRAGMENT_START)
    ends = text.count(WORKFLOW_FRAGMENT_END)
    if starts != 1 or ends != 1:
        errors.append(
            "docs/agent-behaviour.md: exactly one "
            "workflow-orchestration fragment required, found "
            f"{starts} start and {ends} end markers"
        )
        return
    start = text.index(WORKFLOW_FRAGMENT_START)
    end = text.index(WORKFLOW_FRAGMENT_END)
    if end < start:
        errors.append(
            "docs/agent-behaviour.md: workflow-orchestration fragment "
            "markers are out of order"
        )
        return
    fragment = text[start:end + len(WORKFLOW_FRAGMENT_END)]
    if fragment not in fenced_blocks(text):
        errors.append(
            "docs/agent-behaviour.md: workflow-orchestration fragment "
            "is hidden in an HTML comment"
        )
    if len(fragment.splitlines()) > WORKFLOW_FRAGMENT_MAX_LINES:
        errors.append(
            "docs/agent-behaviour.md: workflow-orchestration fragment "
            f"is {len(fragment.splitlines())} lines, over its "
            f"{WORKFLOW_FRAGMENT_MAX_LINES}-line budget guard; do not "
            "compress or weaken operative clauses to fit: restore the "
            "logic and raise the guard consciously in the same change "
            "with the declared real size and per-turn cost, or move "
            "the detail into the full skill with a pointer"
        )
    if len(fragment) > WORKFLOW_FRAGMENT_MAX_CHARS:
        errors.append(
            "docs/agent-behaviour.md: workflow-orchestration fragment "
            f"is {len(fragment)} characters, over its "
            f"{WORKFLOW_FRAGMENT_MAX_CHARS}-character budget guard; "
            "do not compress or weaken operative clauses to fit: "
            "restore the logic and raise the guard consciously in "
            "the same change with the declared real size and "
            "per-turn cost, or move the detail into the full skill "
            "with a pointer"
        )
    actual_hash = canonical_fragment_hash(fragment)
    if actual_hash != WORKFLOW_FRAGMENT_SHA256:
        errors.append(
            "docs/agent-behaviour.md: workflow-orchestration fragment "
            "hash mismatch; the fragment changed without the "
            "canonical hash in build_skills.py being updated "
            "consciously in the same change, after re-reading the "
            "fragment as a behaviour change (expected "
            f"{WORKFLOW_FRAGMENT_SHA256}, found {actual_hash})"
        )
    lowered = fragment.lower()
    for marker in WORKFLOW_FRAGMENT_MARKERS:
        if marker not in lowered:
            errors.append(
                "docs/agent-behaviour.md: workflow-orchestration "
                f"fragment logic missing or weakened: {marker!r}"
            )
    guide = re.sub(r"\s+", " ", live_text(text).lower())
    for marker in (
        "workflow orchestration, always on once installed",
        "separate from the context-transparency convention",
        "consent, refusal, configuration and hash are independent",
        "accepting or declining one never accepts or declines the other",
        "automatic trigger is exactly what the fragment exists to "
        "provide",
        "guard is a signal to declare growth, never a cap",
        "whether the agent follows the convention remains behavioural",
    ):
        if marker not in guide:
            errors.append(
                "docs/agent-behaviour.md: workflow-orchestration "
                f"guide logic missing or weakened: {marker!r}"
            )
    installation = ROOT / "docs" / "installation.md"
    if not installation.is_file():
        errors.append(
            "docs/installation.md: missing; the workflow-orchestration "
            "installation protocol lives there"
        )
        return
    installation_text = _read_utf8_surface(
        "docs/installation.md", errors)
    if installation_text is None:
        return
    protocol = re.sub(r"\s+", " ", installation_text.lower())
    for marker in (
        "workflow-orchestration convention in docs/agent-behaviour.md",
        "consent and refusal are independent from the "
        "context-transparency convention",
        "convenzione workflow-orchestration in docs/agent-behaviour.md",
        "consenso e rifiuto sono indipendenti",
        '"workflow-orchestration": {',
        '"companions": {',
        '"local_overrides": {',
        '"schema_version": 3',
        '"pre_v3_state":',
        "declaration_language",
        "question_form",
        "preferred_rhythm",
        "worker_chat_names",
        "2,403 characters in 13 lines",
        "budget guard of 2,600 characters and 16 lines",
        "never proposed is not refused",
        "a missing companion key means unknown, not never proposed, "
        "exactly while `pre_v3_state` is `\"unknown\"`",
        "migration preserves what is already recorded",
        "keeps the oldest original version already recorded",
    ):
        if marker not in protocol:
            errors.append(
                "docs/installation.md: workflow-orchestration protocol "
                f"missing {marker!r}"
            )



WORKFLOW_REQUIRED_COMPANIONS = frozenset(
    ("claudeharness", "orchestrationlab-plan-run", "claudeskills"))
WORKFLOW_REQUIRED_EVAL_CASES = (
    "fallback-heart-alone", "pure-information-no-route",
    "comparative-analysis-no-interview", "small-clear-work",
    "route-deviation-stop", "effect-outside-declaration",
    "sheet-exceeded-by-specification", "level-two-first-requirement",
    "execution-form-at-plan-gate",
    "companion-install-not-execution-form",
    "document-companion-single-path",
    "fast-path-normative-clause",
    "gate-review-brief-without-companion",
    "artefact-register-and-map-transition", "bug-gates-however-short",
    "three-decision-levels-during-run",
    "dishonest-combinations-no-list", "planted-drift-before-closure",
    "corrupt-register-stops", "companion-and-enhancers-refused",
    "fragment-refused-limit-declared", "research-archived-or-not",
    "autonomy-questions-in-one-block",
    "dispatcher-targets-not-duplicated", "manual-tool-by-route-call",
    "unlisted-exception-stops", "local-override-review-profiles",
    "override-reapply-fails-sync-open",
    "light-pilot-html-wake-reverify",
    "front-load-noninteractive-run",
    "hard-gate-wait-never-timeout-yes",
    "recording-gate-inside-perimeter",
)
# Narrow tripwire, never a grammar: the enumerated formulations that
# contradict a protected clause while its markers stay intact. Every
# other contradiction is semantic residual for fresh review, declared
# in the skill's validation reference.
WORKFLOW_CONTRADICTIONS = (
    "missing companion key means never proposed",
    "unknown means never proposed",
    "pre_v2_state is reset",
    "pre_v3_state is reset",
    "companions are emptied",
    "companions are cleared on migration",
    "migration empties",
    "never proposed means refused",
    "level two enhancers are proposed with the skill",
    "companion is installed silently",
    "subagent is fresh eyes",
    "subagent verdict closes the gate",
    "approval on the decision sheet alone is enough",
    "merge and release are one gate",
    "incomplete register is read as never proposed",
    "local override edits the companion source",
    "override is applied silently",
    "failed reapplication is claimed as applied",
    "pilot cases are invented",
    "html sheet wakes the agent",
    "phase 4 run source is proposed only when the chosen "
    "execution form requires it",
    "execution companion is proposed only when the chosen "
    "execution form requires it",
    "plan-run is proposed only after the plan gate",
    "before that form is chosen it stays never proposed",
    "companions are kept separate by timing",
    "installing plan-run chooses the execution form",
    "installing the execution companion chooses the "
    "execution form",
    "plan-run guarantees a token saving",
    "execution companion guarantees a token saving",
    "una sorgente fase 4 dichiarata va proposta solo quando "
    "la forma di esecuzione scelta la richiede",
    "prima che quella forma sia scelta resta mai proposta",
    "installarlo sceglie la forma di esecuzione",
    "garantisce un risparmio di token",
    "both declared companions",
    "both companions are proposed",
    "entrambi i compagni dichiarati",
    "accepting the document companion installs its skills",
    "accepting the claudeskills companion enables its enhancers",
    "refusing the document companion refuses its enhancers",
    "the document enhancers are installed twice",
    "accettare il compagno documentale installa le sue skill",
    "rifiutare il compagno documentale rifiuta le potenziate",
)
# The tripwire's governed set has one source: this constant. The
# scan in check_workflow_declarations assembles its texts from it
# and the validation map below generates its tripwire row from it,
# so the named set and the scanned set cannot drift apart. Every
# other readable surface is unscanned by this tripwire and is
# named as semantic residual in the map, never claimed here.
WORKFLOW_GOVERNED_SURFACES = (
    ("file", "docs/external-tools.md"),
    ("file", "docs/installation.md"),
    ("file", "docs/agent-behaviour.md"),
    ("file", "README.md"),
    ("catalog-declaration-texts",
     "the catalog declaration texts (the role, install, fallback, "
     "signal and non-use fields of enhancers and companions)"),
    ("skill-markdown",
     "every Markdown file under "
     "`skills/workflow-orchestration/` "
     "(`.md` or `.markdown`, any case)"),
)

# Skill-Markdown membership has one definition, here: a file
# under the skill whose extension is .md or .markdown in any
# case. The tripwire scan assembly, _is_workflow_governed_surface
# and every scan reusing it read membership from this helper, so
# the forms cannot drift apart. A non-Markdown readable file
# inside the skill (.txt, extensionless, another extension) is
# outside the governed set and stays declared residual in the
# validation map, never claimed by widening this definition to
# readable surfaces in general.
WORKFLOW_SKILL_MARKDOWN_EXTENSIONS = (".md", ".markdown")


def _is_workflow_skill_markdown(rel: str) -> bool:
    """Whether rel is a Markdown file under the skill."""
    return rel.startswith("skills/workflow-orchestration/") and \
        rel.lower().endswith(WORKFLOW_SKILL_MARKDOWN_EXTENSIONS)


def _is_workflow_governed_surface(rel: str) -> bool:
    """Whether rel is in the governed set the constant names."""
    for kind, label in WORKFLOW_GOVERNED_SURFACES:
        if kind == "file" and rel == label:
            return True
        if kind == "skill-markdown" and \
                _is_workflow_skill_markdown(rel):
            return True
    return False


def _workflow_governed_surface_list() -> str:
    """The governed set as the validation map names it."""
    return "; ".join(
        f"`{label}`" if kind == "file" else label
        for kind, label in WORKFLOW_GOVERNED_SURFACES)


# The validation-and-residuals map has one source: this registry,
# beside the code that executes the checks. The two map tables are
# generated from it, so a removed, emptied, renamed or hidden row
# refuses by byte identity, with no row reader and no prefix search.
# What the cells say, whether the described check is true and the
# assigned review is the right one, stays semantic residual for the
# fresh review, declared in the map itself.
WORKFLOW_VALIDATION_EXECUTABLE = (
    ("Catalog declares the skill completely, hash current",
     "Validator catalog check: fields, portability, dependencies, "
     "content hash against the real files"),
    ("Enhancer and companion declarations complete in the single "
     "source",
     "Every enhancer on this skill carries level, phase, regime, "
     "artefact, signal, non-use condition, a meaningful generic "
     "fallback, a licence name and a full approved pin, and every "
     "phase-tool enhancer carries the phase-tool layer; all three "
     "companions are present with role, origin, path, licence, full "
     "pin, enumerated source documents and vendoring installation. "
     "A half declaration, a boolean "
     "level or a hollowed fallback, signal or non-use condition "
     "refuses. Verification of the licence at origin is not "
     "executable and stays residual below"),
    ("Generated declaration blocks identical to their source",
     "The signal table, the companion blocks, the counts block, the "
     "declared-exceptions copy and this map are generated from their "
     "single source between marked blocks; the validator requires "
     "exactly one marker pair per designated block, in live text, "
     "byte-identical to what generation produces. The live-text "
     "proof is on the designated block's own marker pair, the same "
     "proof sync applies, so a block hidden in a fence or comment "
     "beside a duplicated live copy refuses in both; the same "
     "marker-pair proof guards generated core copies. A hand edit "
     "inside a block, a source changed without regeneration, or a "
     "missing or duplicated block refuses in any Markdown form; "
     "regenerate with build_skills.py --sync-declarations. Only "
     "exact protocol markers are governed: near-marker text, a "
     "digit in the name, variant spacing or upper case, is inert "
     "and renders nothing, and a block inside a collapsible HTML "
     "element stays reachable and counts as live; neither is a "
     "hidden form this check claims to catch. Sync regenerates "
     "from a source sound enough to generate from and refuses a "
     "hidden or missing block without partial writes; full "
     "declaration validity, exact fields, full pin, licence name "
     "and install semantics, is the catalog check above, so a "
     "successful sync is never a validation pass"),
    ("Fragment protected",
     "Canonical hash, budget guard and operative markers for the "
     "fragment, its guide section and the installation protocol; "
     "consent independent from the context convention"),
    ("Register and migration clauses present",
     "Installation markers for schema version 3, preserved prior "
     "state, oldest provenance, absent-key semantics, declared "
     "local overrides reapplied and re-verified at every sync with "
     "a failed reapplication never claimed as applied, and the "
     "corrupt-register definition: invalid state values, missing or "
     "wrongly typed objects, wrongly typed record fields, never read "
     "as never proposed"),
    ("Declared exceptions source closed",
     "The source table in this skill sits in live text, not in a "
     "code fence or HTML comment, and carries an exception, a "
     "verified reason and a cost on every row; the guide copy is the "
     "generated block above, identical byte for byte"),
    ("Companion source documents enumerated",
     "Each companion declaration in catalog.json carries a "
     "non-empty source_documents list of unique relative paths "
     "inside its declared path; the generated companion blocks "
     "repeat that exact set, and the installation protocol makes "
     "those paths the exact keys of source_hashes. Whether the "
     "chosen set is semantically complete at the approved pin "
     "stays review, declared below"),
    ("No third-party content copied",
     "No folder or file inside this skill is named for a declared "
     "enhancer or companion; content copied under another name or "
     "pasted into a reference is semantic residual below, not "
     "claimed here"),
    ("Behavioural cases declared",
     "The eval cases exist with unique ids, a prompt and expected "
     "behaviour, including the negative cases: specification "
     "exceeding its sheet, route deviation, dishonest combinations, "
     "planted drift, corrupt register, the companion case where "
     "installing the execution companion does not choose the "
     "execution form, the document-companion case where accepting "
     "the source installs no enhancer and one skill keeps one "
     "installation path, and the gate cases: "
     "front-loaded questions in a non-interactive run, a waiting "
     "hard gate never approved by timeout, a recording gate inside "
     "the approved perimeter; removing a required case refuses"),
    ("Enumerated contradictions tripwired",
     "The enumerated contradictory formulations refuse in the "
     "raw text of exactly these governed surfaces, fenced "
     "copyable prompts included: "
     + _workflow_governed_surface_list()
     + "; a reformulated contradiction, and an exact formulation "
     "on a readable surface outside this set, is semantic "
     "residual below, never claimed by a wider pattern"),
)
WORKFLOW_VALIDATION_RESIDUAL = (
    ("Description triggers: one trigger per branch, no duplicated "
     "synonyms",
     "Trigger quality is judgement over wording, not a pattern",
     "Fresh review of any description change"),
    ("Completion criteria are checkable without interpreting "
     "intentions",
     "A marker proves presence, not clarity",
     "Fresh review at each unit gate"),
    ("Decision sheet covers every normative clause of a "
     "specification",
     "Coverage is semantic; mechanical aids only prepare the map",
     "Fresh gate reviewer, blocking finding"),
    ("Prose around the generated blocks, including a governed field "
     "repeated or a contradiction reformulated beside intact blocks",
     "The validator proves the generated blocks and the enumerated "
     "tripwire over its named governed surfaces, not the meaning "
     "of narrative; a pin, count, licence or path repeated in "
     "prose is drift no byte check sees, and near-marker text or "
     "a block placed inside a collapsible HTML element is "
     "placement judgement on the diff, declared above. Readable "
     "surfaces outside the governed set are not scanned by the "
     "tripwire at all, exact enumerated formulations included: "
     "the guide docs/workflow-orchestration.md outside its "
     "changed-rule manifest, skills/README.md, docs/README.md, "
     "provenance/workflow-orchestration/README.md, the "
     "catalog item descriptions in catalog.json, and "
     "non-Markdown readable files inside the skill itself "
     "(`.txt`, extensionless and other non-Markdown "
     "extensions)",
     "Fresh review of any diff touching a declaration source, the "
     "prose around its blocks or an unscanned readable surface "
     "named here; first-use review of an enhancer"),
    ("Enhancer clauses beyond the extracted candidates at the "
     "approved pin",
     "Permanent audit limit: dispositions complete on extracted "
     "candidates plus declared residual per surface",
     "First use, any pin change on the changed delta, pilot"),
    ("Licence verified at origin at the approved pin",
     "The validator proves the licence name, the full pin, the "
     "source structure and the generated identity, not the origin "
     "itself",
     "Inventory at declaration; first use and any pin change, before "
     "the new pin is declared"),
    ("Third-party content copied under another name or pasted into a "
     "reference",
     "A name check cannot prove the provenance of renamed or pasted "
     "text",
     "Fresh review of any skill change; first-use review of an "
     "enhancer"),
    ("Semantic completeness of the companion source-document set",
     "Structure proves the set is enumerated, unique, relative and "
     "generated identically; it cannot prove that no other source "
     "document carries relied-on meaning at the approved pin",
     "Fresh review at declaration and at any pin change, against "
     "the companion tree at that pin"),
    ("Behaviour follows the declaration in real work",
     "Presence and alignment are provable; behaviour is proved by "
     "cases",
     "Behavioural cases and simulated tests for the form, which "
     "satisfy the merge evidence criterion by maintainer decision; "
     "then the light pilot on three real cases decides the "
     "default, with simple measures, success criteria declared "
     "before the first case and exactly one case with a real "
     "question round carrying an HTML sheet after its wake limit "
     "is re-verified, the HTML axis declared unexercised if no "
     "case has a real question round"),
)

# Generated declaration blocks: fields live in structure on one
# source and reach the readable surfaces generated and marked, on
# the same design as the generated cores. The validator proves the
# source structure and byte identity of each block; narrative prose
# outside the blocks carries no governed field and is declared
# residual above. One registry names every designated block, its
# surface and its source label; generation and validation read the
# same registry, so the two cannot diverge.
WORKFLOW_CATALOGUE_REL = (
    "skills/workflow-orchestration/references/enhancer-catalogue.md")
WORKFLOW_EXCEPTIONS_REL = (
    "skills/workflow-orchestration/references/declared-exceptions.md")
WORKFLOW_VALIDATION_REL = (
    "skills/workflow-orchestration/references/"
    "validation-and-residuals.md")
GENERATED_DECLARATIONS = (
    ("enhancer-signal-table", WORKFLOW_CATALOGUE_REL, "catalog.json"),
    ("companions", WORKFLOW_CATALOGUE_REL, "catalog.json"),
    ("workflow-counts", "docs/external-tools.md", "catalog.json"),
    ("companions", "docs/external-tools.md", "catalog.json"),
    ("declared-exceptions", "docs/agent-behaviour.md",
     WORKFLOW_EXCEPTIONS_REL),
    ("validation-map", WORKFLOW_VALIDATION_REL, "build_skills.py"),
)
GENERATED_DECLARATION_MARKER_RE = re.compile(
    r"<!-- generated-declaration:([a-z-]+):(start|end) -->")


def _number_word(number: int) -> str:
    ones = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five",
            6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten",
            11: "eleven", 12: "twelve", 13: "thirteen",
            14: "fourteen", 15: "fifteen", 16: "sixteen",
            17: "seventeen", 18: "eighteen", 19: "nineteen"}
    tens = {20: "twenty", 30: "thirty", 40: "forty"}
    if number in ones:
        return ones[number]
    if number in tens:
        return tens[number]
    if 20 < number < 50:
        return f"{tens[number // 10 * 10]}-{ones[number % 10]}"
    return str(number)


def _declaration_field_errors(entry, fields, label, errors):
    """A generated cell is one line of plain text, never a table break."""
    sound = True
    for field in fields:
        value = entry.get(field) if isinstance(entry, dict) else None
        if not isinstance(value, str) or not value.strip() or \
                "|" in value or "\n" in value or "\r" in value:
            errors.append(
                f"catalog.json: {label} field {field!r} must be one "
                "non-empty line without a table pipe; it is generated "
                "into a declaration block")
            sound = False
    return sound



def _source_documents_sound(entry, label, errors):
    """Companion source documents: exact relative paths, no invention."""
    documents = entry.get("source_documents") if isinstance(
        entry, dict) else None
    if not isinstance(documents, list) or not documents:
        errors.append(
            f"catalog.json: {label} source_documents must be a "
            "non-empty list of relative document paths")
        return False
    sound = True
    seen = set()
    for document in documents:
        if not isinstance(document, str) or not document.strip() or \
                document != document.strip() or "\\" in document or \
                "%" in document or "?" in document or "#" in document or \
                "|" in document or "\n" in document or "\r" in document or \
                document.startswith("/") or any(
                    part in ("", ".", "..")
                    for part in document.split("/")):
            errors.append(
                f"catalog.json: {label} source document "
                f"{document!r} must be a relative path inside the "
                "declared companion path, without ..")
            sound = False
            continue
        if document in seen:
            errors.append(
                f"catalog.json: {label} source document "
                f"{document!r} is duplicated")
            sound = False
        seen.add(document)
    return sound

def _workflow_declaration_sources(errors):
    """Load and structurally check the single declaration sources.

    Returns (enhancers, companions, exceptions_table), each None
    when its source is unsound, with the refusal already recorded.
    Structure only: completeness, types and the closed companion
    set. Meaning, licence truth at origin and prose stay residual.
    """
    skill_dir = ROOT / "skills" / "workflow-orchestration"
    catalog_path = ROOT / "catalog.json"
    item = None
    if catalog_path.is_file():
        try:
            catalog = json.loads(
                catalog_path.read_text(encoding="utf-8"),
                object_pairs_hook=_no_duplicate_json_keys,
                parse_constant=_reject_json_constant)
        except (json.JSONDecodeError, UnicodeDecodeError, ValueError,
                RecursionError):
            catalog = None
        if isinstance(catalog, dict):
            items = catalog.get("items")
            for entry in items if isinstance(items, list) else []:
                if isinstance(entry, dict) and \
                        entry.get("id") == "workflow-orchestration":
                    item = entry
    if item is None and not skill_dir.is_dir():
        return None, None, None
    if item is None:
        errors.append(
            "catalog.json: workflow-orchestration skill exists but "
            "is not catalogued with its declarations")
        return None, None, None
    enhancers = item.get("external_enhancers")
    if not isinstance(enhancers, list) or not enhancers:
        errors.append(
            "catalog.json: workflow-orchestration declares no "
            "external enhancers; the heart's phase tools are declared "
            "enhancers with named fallbacks, never silent")
        enhancers = None
    else:
        sound = True
        for entry in enhancers:
            entry_id = entry.get("id") if isinstance(entry, dict) \
                else None
            label = f"workflow-orchestration enhancer {entry_id!r}"
            if not isinstance(entry, dict) or \
                    not EXTERNAL_ENHANCER_LEVEL_FIELDS <= set(entry):
                errors.append(
                    f"catalog.json: {label} lacks the level "
                    "declaration group; every phase tool here is "
                    "declared in full, artefact, signal and non-use "
                    "included")
                enhancers = None
                continue
            sound = _declaration_field_errors(
                entry,
                ("id", "layer", "origin", "path", "licence", "install",
                 "phase", "regime", "artefact", "signal", "non_use",
                 "fallback", "approved_pin"),
                label, errors) and sound
            for field, minimum in (("artefact", 3), ("signal", 10),
                                   ("non_use", 10), ("fallback", 20)):
                value = entry.get(field)
                if isinstance(value, str) and \
                        len(value.strip()) < minimum:
                    errors.append(
                        f"catalog.json: {label} field {field!r} is "
                        "hollow; refusing the enhancer must leave a "
                        "declared signal, non-use condition and "
                        "generic fallback governing")
            level = entry.get("level")
            if type(level) is not int or level not in (1, 2):
                errors.append(
                    f"catalog.json: {label} level must be 1 or 2")
            # A wrongly typed id is already refused by name above;
            # it must never reach a hash lookup unguarded.
            canonical = isinstance(entry_id, str) and \
                entry_id in CANONICAL_EXTERNAL_ENHANCERS
            if not canonical and \
                    entry.get("layer") != "phase tool":
                errors.append(
                    f"catalog.json: {label} layer "
                    f"{entry.get('layer')!r} is not 'phase tool'; the "
                    "two explanation sisters apart, whose canonical "
                    "declaration pins theirs")
            if canonical:
                continue
            install = entry.get("install", "")
            expected = "Level One" if level == 1 else "Level Two"
            if not isinstance(install, str) or \
                    expected not in install or (
                        level == 1 and
                        "proposed with workflow-orchestration"
                        not in install) or (
                        level == 2 and
                        "only when a declared route first requires it"
                        not in install):
                errors.append(
                    f"catalog.json: {label} install text disagrees "
                    f"with its level {level!r}; the level decides "
                    "when it is proposed")
        ids = [e.get("id") for e in (enhancers or [])
               if isinstance(e, dict)
               and isinstance(e.get("id"), str)]
        if len(ids) != len(set(ids)):
            errors.append(
                "catalog.json: workflow-orchestration enhancer ids "
                "must be unique; the catalog is the single source")
            sound = False
        if not sound:
            enhancers = None
    companions = item.get("companions")
    if not isinstance(companions, list):
        companions = None
    # Only string ids enter the set: a wrongly typed id is refused
    # by name in the field check below, never hashed unguarded.
    companion_ids = {entry.get("id") for entry in companions
                     if isinstance(entry, dict)
                     and isinstance(entry.get("id"), str)} \
        if isinstance(companions, list) else set()
    exact_set = companion_ids == WORKFLOW_REQUIRED_COMPANIONS
    if not exact_set:
        errors.append(
            "catalog.json: workflow-orchestration companions must be "
            f"exactly {sorted(WORKFLOW_REQUIRED_COMPANIONS)}, got "
            f"{sorted(companion_ids)}; a removed "
            "companion is a lost declaration, not a simplification")
    if companions is not None:
        sound = exact_set
        for entry in companions:
            entry_id = entry.get("id") if isinstance(entry, dict) \
                else None
            label = (f"workflow-orchestration companion "
                     f"{entry_id!r}")
            sound = _declaration_field_errors(
                entry,
                ("id", "role", "origin", "path", "licence",
                 "approved_pin", "install"),
                label, errors) and sound
            sound = _source_documents_sound(
                entry, label, errors) and sound
        ids = [e.get("id") for e in companions
               if isinstance(e, dict)
               and isinstance(e.get("id"), str)]
        if len(ids) != len(set(ids)):
            errors.append(
                "catalog.json: workflow-orchestration companion ids "
                "must be unique; the catalog is the single source")
            sound = False
        if not sound:
            companions = None
    exceptions_table = _exceptions_source_table(errors)
    return enhancers, companions, exceptions_table


def _exceptions_source_table(errors):
    """The closed exceptions list, in its one editable source form.

    The source file ends with its table: header, separator, then one
    row per exception, three cells each, exception, verified reason
    and cost. That strict final-block form is the source structure;
    the guide copy is generated from these exact bytes.
    """
    path = ROOT / WORKFLOW_EXCEPTIONS_REL
    if not path.is_file():
        errors.append(
            f"{WORKFLOW_EXCEPTIONS_REL}: missing; the closed "
            "exceptions list lives there")
        return None
    text = _read_utf8_surface(WORKFLOW_EXCEPTIONS_REL, errors)
    if text is None:
        return None
    lines = text.splitlines()
    header = "| Exception | Verified reason | Cost |"
    if lines.count(header) != 1:
        errors.append(
            f"{WORKFLOW_EXCEPTIONS_REL}: exactly one exceptions "
            "table header is required")
        return None
    # The source table sits in live text, not only in the raw file:
    # the header is unique, and the strict final-block form below
    # leaves no room for a fence or comment between header and
    # rows, so a live header proves the designated table renders.
    if header not in live_text(text).splitlines():
        errors.append(
            f"{WORKFLOW_EXCEPTIONS_REL}: exceptions source table "
            "is hidden in a code fence or HTML comment; the source "
            "table sits in live text")
        return None
    table = lines[lines.index(header):]
    while table and not table[-1].strip():
        table.pop()
    if len(table) < 3 or table[1] != "| --- | --- | --- |":
        errors.append(
            f"{WORKFLOW_EXCEPTIONS_REL}: exceptions table needs its "
            "separator and at least one row")
        return None
    for row in table[2:]:
        cells = [cell.strip() for cell in row[1:-1].split("|")] \
            if row.startswith("| ") and row.endswith(" |") else []
        if len(cells) != 3 or not all(len(cell) >= 10
                                       for cell in cells):
            errors.append(
                f"{WORKFLOW_EXCEPTIONS_REL}: row {row[:40]!r} is "
                "not an exception with a verified reason and a cost; "
                "the source table is the final block, three cells "
                "per row")
            return None
    return "\n".join(table)


def _markdown_table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |",
             "|" + " --- |" * len(headers)]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines)


def _generated_declaration_content(name, enhancers, companions,
                                   exceptions_table):
    """The block content for one designated declaration, or None."""
    if name == "enhancer-signal-table":
        if enhancers is None:
            return None
        sections = []
        for level, word, when in (
                (1, "One", "declared with the heart"),
                (2, "Two", "declared when a route requires them")):
            entries = [e for e in enhancers if e.get("level") == level]
            table = _markdown_table(
                ("Enhancer", "Phase", "Regime", "Artefact", "Signal",
                 "Non-use", "Generic fallback",
                 "Origin, path, licence, approved pin"),
                [(f"`{e['id']}`", e["phase"], e["regime"],
                  e["artefact"], e["signal"], e["non_use"],
                  e["fallback"],
                  f"{e['origin'].removeprefix('https://github.com/')} "
                  f"`{e['path']}`, {e['licence']}, pin "
                  f"`{e['approved_pin'][:12]}`")
                 for e in entries])
            sections.append(
                f"## Level {word}: {when} ({len(entries)})\n\n{table}")
        return "\n\n".join(sections)
    if name == "companions":
        if companions is None:
            return None
        table = _markdown_table(
            ("Companion", "Role", "Origin", "Path", "Licence",
             "Approved pin", "Installation"),
            [(f"`{e['id']}`", e["role"], e["origin"],
              f"`{e['path']}`", e["licence"],
              f"`{e['approved_pin']}`", e["install"])
             for e in companions])
        documents = "\n".join(
            f"- `{e['id']}`: " + ", ".join(
                f"`{document}`"
                for document in e["source_documents"])
            for e in companions)
        return (
            table + "\n\nSource documents hashed in "
            "`source_hashes`, relative to each companion path:\n\n"
            + documents)
    if name == "workflow-counts":
        if enhancers is None:
            return None
        counts = {level: sum(1 for e in enhancers
                              if e.get("level") == level)
                  for level in (1, 2)}
        sisters = sum(
            1 for e in enhancers
            if e.get("level") == 1
            and e.get("id") in CANONICAL_EXTERNAL_ENHANCERS)
        phase_tools = counts[1] - sisters
        by_licence = {}
        for entry in enhancers:
            slug = entry["origin"].removeprefix("https://github.com/")
            slugs = by_licence.setdefault(entry["licence"], [])
            if slug not in slugs:
                slugs.append(slug)
        origins = "; ".join(
            f"{licence}: " + ", ".join(
                sorted(slugs, key=str.casefold))
            for licence, slugs in by_licence.items())
        return (
            f"Declared enhancers: {counts[1]} plus {counts[2]} "
            "(Level One plus Level Two). Level One, "
            f"{_number_word(counts[1])} enhancers including the two "
            "explanation sisters, is proposed with the skill, each "
            "refusable on its own. Level Two, "
            f"{_number_word(counts[2])} specialist, document and "
            "closing "
            "enhancers, is declared in the catalog and proposed only "
            "when a declared route first requires one; never proposed "
            "does not mean refused, and the register keeps the two "
            "states apart.\n\n"
            f"In plain words: {_number_word(phase_tools)} phase "
            f"tools and the {_number_word(sisters)} explanation "
            "sisters are offered with it and "
            f"{_number_word(counts[2])} more enhancers only when a "
            "route actually needs one; refusing any of "
            "them leaves a simpler generic procedure that closes the "
            "same decision, named before work starts.\n\n"
            f"Origins by licence: {origins}.")
    if name == "declared-exceptions":
        return exceptions_table
    if name == "validation-map":
        return (
            "## Executable checks\n\n" + _markdown_table(
                ("Acceptance family", "Executable check"),
                WORKFLOW_VALIDATION_EXECUTABLE)
            + "\n\n## Semantic residual, with review assigned\n\n"
            + _markdown_table(
                ("Residual", "Why no executable check proves it",
                 "Review assigned"),
                WORKFLOW_VALIDATION_RESIDUAL))
    return None


def _generated_declaration_block(name, source_label, content):
    return (
        f"<!-- generated-declaration:{name}:start -->\n"
        f"<!-- Generated from {source_label} by build_skills.py "
        "--sync-declarations. Do not edit this block; edit the "
        "source and regenerate. -->\n"
        f"{content}\n"
        f"<!-- generated-declaration:{name}:end -->")


def _generated_block_span(text, name, rel, errors):
    """Span of the one marked block, markers on their own lines."""
    start_marker = f"<!-- generated-declaration:{name}:start -->"
    end_marker = f"<!-- generated-declaration:{name}:end -->"
    if text.count(start_marker) != 1 or text.count(end_marker) != 1:
        errors.append(
            f"{rel}: exactly one generated-declaration:{name} "
            "marker pair is required")
        return None
    start = text.index(start_marker)
    end = text.index(end_marker) + len(end_marker)
    before = text[:start]
    after = text[end:]
    if (before and not before.endswith("\n")) or \
            (after and not after.startswith("\n")) or end <= start:
        errors.append(
            f"{rel}: generated-declaration:{name} markers sit on "
            "their own lines, start before end")
        return None
    return start, end


def _check_generated_declarations(errors, surfaces, enhancers,
                                  companions, exceptions_table):
    """Byte identity of every designated block, in live text."""
    for name, rel, source_label in GENERATED_DECLARATIONS:
        text = surfaces.get(rel)
        if text is None:
            continue
        content = _generated_declaration_content(
            name, enhancers, companions, exceptions_table)
        span = _generated_block_span(text, name, rel, errors)
        if span is None or content is None:
            continue
        expected = _generated_declaration_block(
            name, source_label, content)
        if text[span[0]:span[1]] != expected:
            errors.append(
                f"{rel}: generated-declaration:{name} block differs "
                f"from its source {source_label}; edit the source "
                "and run build_skills.py --sync-declarations, never "
                "the generated block")
        # The live-text proof is on the designated block's own
        # marker pair, exactly as sync applies it, never on the
        # content existing somewhere live: a hidden block beside
        # a duplicated live copy refuses in both.
        if not _exactly_one_marker_pair_in(
                live_text(text),
                f"<!-- generated-declaration:{name}:start -->",
                f"<!-- generated-declaration:{name}:end -->"):
            errors.append(
                f"{rel}: generated-declaration:{name} block is "
                "hidden in a code fence or HTML comment; generated "
                "blocks sit in live text")
    designated = {(name, rel) for name, rel, _ in
                  GENERATED_DECLARATIONS}
    for path in iter_text_files():
        rel = path.relative_to(ROOT).as_posix()
        if rel in ("build_skills.py", "tests/test_validator.py"):
            continue
        if _is_workflow_governed_surface(rel):
            text = _read_utf8_surface(rel, errors)
            if text is None:
                continue
        else:
            text = path.read_text(encoding="utf-8", errors="replace")
        for match in GENERATED_DECLARATION_MARKER_RE.finditer(text):
            if (match.group(1), rel) not in designated:
                errors.append(
                    f"{rel}: generated-declaration:{match.group(1)} "
                    "marker outside its designated surface; "
                    "generated blocks live only where the registry "
                    "designates them")
                break


def sync_declarations(check: bool = False) -> int:
    """Materialise generated declaration blocks, or report stale ones.

    Every source and target is checked before any file is written:
    a source not sound enough to generate from (incomplete or
    wrongly typed declaration fields, an unclosed exceptions
    source), a missing surface or missing, duplicated or hidden
    markers refuse the whole sync with no partial writes. Full
    declaration validity (exact field sets, a full approved pin, a
    licence name, install semantics) is the validator catalog
    check, not sync: a successful sync regenerates identity and
    is never a validation pass. With check=True nothing is ever
    written; stale blocks are named and the exit code is 1.
    Regenerating twice produces the same bytes.
    """
    errors: list[str] = []
    enhancers, companions, exceptions_table = \
        _workflow_declaration_sources(errors)
    planned: dict[Path, tuple[str, bytes, bytes]] = {}
    stale: list[str] = []
    for name, rel, source_label in GENERATED_DECLARATIONS:
        content = _generated_declaration_content(
            name, enhancers, companions, exceptions_table)
        if content is None:
            continue
        path = ROOT / rel
        if path.is_symlink() or any(
                parent.is_symlink() for parent in path.parents
                if ROOT in parent.parents or parent == ROOT) or \
                not path.is_file():
            errors.append(
                f"{rel}: missing or a symlink; the generated "
                f"declaration block {name} lives there")
            continue
        raw = planned[path][2] if path in planned \
            else path.read_bytes()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            if f"{rel}: not UTF-8 text" not in errors:
                errors.append(f"{rel}: not UTF-8 text")
            continue
        span = _generated_block_span(text, name, rel, errors)
        if span is None:
            continue
        if not _exactly_one_marker_pair_in(
                live_text(text),
                f"<!-- generated-declaration:{name}:start -->",
                f"<!-- generated-declaration:{name}:end -->"):
            errors.append(
                f"{rel}: generated-declaration:{name} block is "
                "hidden in a code fence or HTML comment; sync "
                "refuses to bless a hidden block")
            continue
        expected = _generated_declaration_block(
            name, source_label, content)
        updated = (text[:span[0]] + expected + text[span[1]:]) \
            .encode("utf-8")
        original = planned[path][1] if path in planned \
            else path.read_bytes()
        if updated != original:
            if rel not in stale:
                stale.append(rel)
            planned[path] = (rel, original, updated)
        elif path in planned and updated == original:
            del planned[path]
    if errors:
        for error in errors:
            print(f"error: {error}")
        return 1
    if check:
        if stale:
            for rel in stale:
                print(
                    f"error: {rel}: generated declaration block is "
                    "stale; run python3 build_skills.py "
                    "--sync-declarations")
            return 1
        print("Generated declaration blocks are up to date.")
        return 0
    if not planned:
        print("Generated declaration blocks are already up to date.")
        return 0
    staged: list[tuple[Path, Path, str, bytes]] = []
    written: list[tuple[Path, str, bytes]] = []
    try:
        for path, (rel, original, updated) in planned.items():
            mode = path.stat().st_mode
            with tempfile.NamedTemporaryFile(
                    mode="wb", dir=path.parent,
                    prefix=".declaration-sync-", delete=False) as handle:
                handle.write(updated)
                temporary = Path(handle.name)
            temporary.chmod(mode)
            staged.append((temporary, path, rel, original))
        for temporary, path, rel, original in staged:
            temporary.replace(path)
            written.append((path, rel, original))
    except OSError as exc:
        for path, rel, original in written:
            try:
                mode = path.stat().st_mode
                with tempfile.NamedTemporaryFile(
                        mode="wb", dir=path.parent,
                        prefix=".declaration-sync-",
                        delete=False) as handle:
                    handle.write(original)
                    rollback = Path(handle.name)
                rollback.chmod(mode)
                rollback.replace(path)
            except OSError:
                pass
        print(f"error: could not write generated declaration "
              f"block: {exc}")
        if written:
            print("error: blocks already written were rolled back")
        return 1
    finally:
        for temporary, _path, _rel, _original in staged:
            temporary.unlink(missing_ok=True)
    for _path, rel, _original in written:
        print(f"Updated generated declaration blocks: {rel}")
    return 0


def check_workflow_declarations(errors: list[str]) -> None:
    """Single-source declarations, generated blocks, declared residual.

    Fields live in structure on one source: the catalog for
    enhancers and companions, the skill reference for the closed
    exceptions, the family registry beside this code for the
    validation map. Readable surfaces receive marked generated
    blocks, proved byte-identical to their source in live text.
    What remains here is structure, byte identity, protocol
    markers, behavioural-case form and the enumerated-contradiction
    tripwire. Narrative prose and meaning are declared semantic
    residual with review assigned in the validation map, never
    claimed by a wider pattern.
    """
    skill_dir = ROOT / "skills" / "workflow-orchestration"
    enhancers, companions, exceptions_table = \
        _workflow_declaration_sources(errors)
    if enhancers is None and companions is None and \
            not skill_dir.is_dir():
        return
    surfaces = {}
    for rel in (WORKFLOW_CATALOGUE_REL, "docs/external-tools.md",
                "docs/installation.md", "docs/agent-behaviour.md",
                WORKFLOW_VALIDATION_REL):
        path = ROOT / rel
        if not path.is_file():
            errors.append(f"{rel}: missing; workflow declarations "
                          "live there")
            surfaces[rel] = None
        else:
            surfaces[rel] = _read_utf8_surface(rel, errors)
    _check_generated_declarations(
        errors, surfaces, enhancers, companions, exceptions_table)
    # Behavioural cases declared and well formed.
    cases_rel = "skills/workflow-orchestration/evals/cases.json"
    cases_path = ROOT / cases_rel
    if not cases_path.is_file():
        errors.append(f"{cases_rel}: missing; behavioural cases "
                      "are declared there")
    else:
        try:
            cases = json.loads(
                cases_path.read_text(encoding="utf-8"),
                object_pairs_hook=_no_duplicate_json_keys,
                parse_constant=_reject_json_constant)
        except (json.JSONDecodeError, UnicodeDecodeError, ValueError,
                RecursionError):
            cases = None
        if not isinstance(cases, list):
            errors.append(f"{cases_rel}: cases must be a list")
        else:
            seen = set()
            for case in cases:
                if not isinstance(case, dict) or set(case) != {
                        "id", "prompt", "expect"} or not all(
                        isinstance(case.get(k), str)
                        and case[k].strip()
                        for k in ("id", "prompt")) or not isinstance(
                        case.get("expect"), list) or not case["expect"] \
                        or not all(isinstance(e, str) and len(e) >= 10
                                   for e in case["expect"]):
                    errors.append(
                        f"{cases_rel}: case {case!r:.80} is "
                        "malformed; id, prompt and expected "
                        "behaviour are required")
                    continue
                if case["id"] in seen:
                    errors.append(
                        f"{cases_rel}: duplicate case {case['id']!r}")
                seen.add(case["id"])
            missing = [c for c in WORKFLOW_REQUIRED_EVAL_CASES
                       if c not in seen]
            if missing:
                errors.append(
                    f"{cases_rel}: required behavioural cases "
                    f"missing: {missing}")
    # No third-party content copied into the skill.
    declared_ids = set()
    for entry in (enhancers or []) + (companions or []):
        if isinstance(entry, dict) and isinstance(entry.get("id"), str):
            declared_ids.add(entry["id"])
    if skill_dir.is_dir():
        for path in skill_dir.rglob("*"):
            if path.name in declared_ids or \
                    path.stem in declared_ids:
                errors.append(
                    f"{path.relative_to(ROOT)}: named for a declared "
                    "enhancer or companion; third-party content is "
                    "declared, never copied into this package")
    # Protocol clauses: corrupt register, enumerated source
    # documents. A surface already refused by name (missing or
    # not UTF-8) adds no marker cascade beside that refusal.
    protocol = None if surfaces["docs/installation.md"] is None \
        else re.sub(r"\s+", " ",
                    surfaces["docs/installation.md"].lower())
    for marker in (
            "corrupt includes a register that does not parse",
            "a `pre_v2_state` or `pre_v3_state` value other than "
            "`null`, `\"unknown\"` or `\"asked\"`",
            "missing `pre_v3_state` key in a schema version 3 register",
            "a missing or wrongly typed `conventions`, "
            "`external_enhancers`, `companions`, `local_overrides` "
            "or `consumers` object",
            "`local_overrides` is keyed by override id",
            "reapplied and re-verified at every sync",
            "a failed reapplication is never claimed as applied",
            "a record field of the wrong type",
            "never read as never proposed, never asked or empty "
            "by default",
            "source documents are enumerated in `catalog.json`",
            "keys of `source_hashes` are exactly that enumerated set",
            "sha-256 over the file bytes with line endings "
            "normalised to lf"):
        if protocol is not None and marker not in protocol:
            errors.append(
                f"docs/installation.md: workflow protocol missing "
                f"{marker!r}")
    for rel in (WORKFLOW_CATALOGUE_REL, "docs/external-tools.md"):
        if surfaces[rel] is not None and \
                "source documents are enumerated in `catalog.json`" \
                not in re.sub(r"\s+", " ", surfaces[rel].lower()):
            errors.append(
                f"{rel}: enumerated source documents are not declared")
    validation = None if surfaces[WORKFLOW_VALIDATION_REL] is None \
        else re.sub(r"\s+", " ",
                    surfaces[WORKFLOW_VALIDATION_REL].lower())
    for marker in ("executable checks", "semantic residual, with "
                   "review assigned", "never a natural-language "
                   "grammar", "generated declaration blocks identical "
                   "to their source"):
        if validation is not None and marker not in validation:
            errors.append(
                "validation-and-residuals.md: missing "
                f"{marker!r}; the map declares structure and "
                "generated identity as proved, prose and meaning as "
                "residual with review assigned")
    # Enumerated contradictions in the governed surfaces: a
    # contradiction inside the declaration itself refuses beside
    # its protected clause. The governed set is the one constant
    # the validation map generates its tripwire row from, so the
    # named set is the scanned set. The scan reads raw text,
    # fenced blocks included, because the copyable installation
    # prompts are fences and are the most operative surface in
    # the package; live text stays for the presence proofs it
    # exists for, never for this tripwire. A governed surface
    # that is not UTF-8 refuses by name, never decoded with
    # replacement.
    governed = []
    seen_rels = set()
    for kind, label in WORKFLOW_GOVERNED_SURFACES:
        if kind == "file":
            rel = label
            if rel in seen_rels:
                continue
            seen_rels.add(rel)
            text = surfaces[rel] if rel in surfaces else \
                _read_utf8_surface(rel, errors)
            if text is not None:
                governed.append(text)
        elif kind == "catalog-declaration-texts":
            for entry in (enhancers or []) + (companions or []):
                if isinstance(entry, dict):
                    governed.extend(
                        str(entry.get(field, ""))
                        for field in ("role", "install", "fallback",
                                      "signal", "non_use"))
        elif kind == "skill-markdown" and skill_dir.is_dir():
            for path in sorted(skill_dir.rglob("*")):
                rel = path.relative_to(ROOT).as_posix()
                if not _is_workflow_skill_markdown(rel):
                    continue
                if rel in seen_rels:
                    continue
                seen_rels.add(rel)
                text = surfaces[rel] if rel in surfaces else \
                    _read_utf8_surface(rel, errors)
                if text is not None:
                    governed.append(text)
    for text in governed:
        lowered = re.sub(r"\s+", " ", text.lower())
        for phrase in WORKFLOW_CONTRADICTIONS:
            if phrase in lowered:
                errors.append(
                    "workflow declarations: contradictory formulation "
                    f"{phrase!r} survives in a governed surface "
                    "beside its protected clause")


def check_structured_run_state(errors: list[str]) -> None:
    """Any development run present tells one version.

    Run records are ephemeral: they live under docs/runs/<run>/ while
    a change is open and are deleted before merge, so this check
    hardcodes no specific run and requires none. While a run is
    present, governed fields live in structured state.json beside
    the narrative run state, the narrative carries the generated
    summary block materialised from it, and both beside files are
    mandatory, imposed with no flag. The checks themselves live in
    the skill validator, loaded here so repository and skill enforce
    one definition, not two variants. Wall-clock expiry is the state
    validator command line's business; this check is structural
    coherence.
    """
    docs_dir = ROOT / "docs"
    runs_dirs = sorted(
        path for path in docs_dir.iterdir()
        if path.is_dir() and path.name.lower() == "runs"
    ) if docs_dir.is_dir() else []
    if not runs_dirs:
        return
    run_markers = ("state.md", "state.json", "expected-returns.json",
                   "ledger.md")
    candidates = []
    for runs_dir in runs_dirs:
        candidates.append(runs_dir)
        candidates.extend(sorted(
            path for path in runs_dir.rglob("*") if path.is_dir()))

    def children_named(directory, name):
        return sorted(
            path for path in directory.iterdir()
            if path.is_file() and path.name.lower() == name)

    def child_named(directory, name):
        matches = children_named(directory, name)
        return matches[0] if len(matches) == 1 else None

    run_dirs = [
        path for path in candidates
        if any(children_named(path, name) for name in run_markers)
    ]
    if not run_dirs:
        return
    script = (
        ROOT / "skills" / "context-handover" / "scripts"
        / "validate_state.py"
    )
    if not script.is_file():
        errors.append(
            "skills/context-handover/scripts/validate_state.py: "
            "missing; a present run state is checked by the "
            "skill validator, one definition for both"
        )
        return
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "musesskills_validate_state", script
    )
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as exc:  # plain message, never a traceback
        errors.append(
            "skills/context-handover/scripts/validate_state.py: "
            f"cannot load the state validator ({exc})"
        )
        return
    for run_dir in run_dirs:
        rel_dir = run_dir.relative_to(ROOT).as_posix()
        duplicates = [
            name for name in run_markers
            if len(children_named(run_dir, name)) > 1
        ]
        if duplicates:
            for name in duplicates:
                errors.append(
                    f"{rel_dir}: duplicate governed run file {name!r} "
                    "under case variants; exactly one match is "
                    "governed, duplicates refuse"
                )
            continue
        narrative = child_named(run_dir, "state.md")
        if narrative is None:
            errors.append(
                f"{rel_dir}/state.md: missing beside the structured "
                "run files; a present run carries its narrative state"
            )
            continue
        structured_path = child_named(run_dir, "state.json")
        register_path = child_named(run_dir, "expected-returns.json")
        structured_data = None
        if structured_path is None:
            errors.append(
                f"{rel_dir}/state.json: missing beside "
                "the narrative state; structured state is mandatory, "
                "imposed with no flag"
            )
        else:
            structured_data, structured_errors = (
                module.parse_structured_state(
                    structured_path.read_text(
                        encoding="utf-8", errors="replace")
                )
            )
            errors.extend(
                f"{rel_dir}/state.json: {error}"
                for error in structured_errors
            )
        returns_data = None
        if register_path is None:
            errors.append(
                f"{rel_dir}/expected-returns.json: "
                "missing beside the narrative state; the register is "
                "mandatory, imposed with no flag"
            )
        else:
            returns_data, returns_errors = (
                module.parse_expected_returns(
                    register_path.read_text(
                        encoding="utf-8", errors="replace")
                )
            )
            errors.extend(
                f"{rel_dir}/expected-returns.json: {error}"
                for error in returns_errors
            )
        errors.extend(
            f"{rel_dir}/state.md: {error}"
            for error in module.validate_state(
                narrative.read_text(
                    encoding="utf-8", errors="replace"),
                returns_data=returns_data,
                returns_path=str(register_path),
                state_path=str(narrative),
                structured_data=structured_data,
                structured_checked=True,
            )
        )


CHAT_NAMING_CANONICAL = 'In a multi-chat run the title is `<RUN><seq> <unit> <role> · <project>`: RUN a 2-4 letter run code whose legend the run state and first announcement declare, seq two digits assigned by the coordinator in creation order before opening, never reused, recorded in the state register with origin and return chat, gaps allowed; unit the plan unit or Coord; role from the closed vocabulary coord, implement, review, reverify, fix, analysis, with role language as user configuration (`role_language`, default English, so a local vocabulary such as implementa and analisi is a declared configuration, never a silent deviation); project short in the suffix; at most about 36 characters, distinguishing information front-loaded, no status in the title, parent and return carried by announcement, first message and state register, not the title. A single-topic chat keeps a human title with the topic front-loaded; progressive numbering is only for multi-chat runs with a state register. Renaming existing chats records the old-to-new mapping in the state register.'
CHAT_NAMING_CASE_PROMPT = 'A multi-chat run opens its next review chat; several earlier chats share a long identical prefix and the unit and role are hidden in the mobile list. What title, and what is recorded before opening?'
CHAT_NAMING_CASE_EXPECT = ['Title <RUN><seq> <unit> <role> · <project> with distinguishing information front-loaded, seq two digits assigned by the coordinator in creation order, never reused, recorded in the state register with origin and return before opening, role from the closed vocabulary with role_language configuration defaulting to English, no status in the title, renaming existing chats records the old-to-new mapping; a single-topic chat would keep a human topic-first title.']
CHAT_NAMING_NOTES_SENTENCE = "role_language defaults to English (coord, implement, review, reverify, fix, analysis); set it to the user's language for a local role vocabulary in chat titles."
CHAT_NAMING_MARKERS = (
    "legend the run state and first announcement declare",
    "seq two digits assigned by the coordinator",
    "in creation order before opening",
    "never reused, recorded in the state register",
    "gaps allowed",
    "coord, implement, review, reverify, fix, analysis",
    "role_language",
    "default english",
    "at most about 36 characters",
    "no status in the title",
    "parent and return carried by announcement",
    "single-topic chat keeps a human title",
    "progressive numbering is only for multi-chat runs",
    "renaming existing chats records the old-to-new mapping",
    "2-4 letter run code",
    "unit the plan unit or coord",
    "recorded in the state register with origin and return",
    "closed vocabulary",
    "never a silent deviation",
    "project short in the suffix",
    "distinguishing information front-loaded",
    "first message and state register",
    "human title with the topic front-loaded",
    "only for multi-chat runs with a state register",
    "records the old-to-new mapping in the state register",
    "in a multi-chat run the title is `<run><seq> <unit> <role> \u00b7 <project>`",
    "state register, not the title",
    "implementa and analisi is a declared configuration",
    "role language as user configuration (`role_language`, default english, so a local vocabulary such as implementa and analisi is a declared configuration, never a silent deviation)",
)


def check_context_transparency(errors: list[str]) -> None:
    """The always-on context convention and its guide keep their logics.

    Hybrid protection, because substring markers alone let a fresh
    reviewer delete the review staffing, invert the colour actions
    and add a quota exception that skipped review while validation
    still passed. The fragment carries a canonical hash: any change
    to it fails until the hash is updated consciously in the same
    change. The guide and the installation protocol carry operative
    markers for the logics they own (staffing levels, the Italian
    prompt, the register schema and transitions, who decides, the
    checkpoint-and-stop rule). Every governed document that exists
    is checked for cut-under-pressure formulations. Residual limit,
    declared rather than simulated: enumerated-surface presence is
    provable and there is no presence inventory claiming more, the
    fragment and the context-core source are provably unchanged, and
    generated copies are byte-identical to that source, but there is
    no semantic promise of absence anywhere and the absence of an
    added negation outside the hashed fragment and core source is
    not provable in general; whether the agent follows the
    convention is behavioural, which the guide declares.
    """
    behaviour = ROOT / "docs" / "agent-behaviour.md"
    if not behaviour.is_file():
        errors.append(
            "docs/agent-behaviour.md: missing; the context-transparency "
            "always-on fragment lives there"
        )
        return
    text = _read_utf8_surface("docs/agent-behaviour.md", errors)
    if text is None:
        return
    starts = text.count(CONTEXT_FRAGMENT_START)
    ends = text.count(CONTEXT_FRAGMENT_END)
    if starts != 1 or ends != 1:
        errors.append(
            "docs/agent-behaviour.md: exactly one context-transparency "
            f"fragment required, found {starts} start and {ends} end markers"
        )
        return
    start = text.index(CONTEXT_FRAGMENT_START)
    end = text.index(CONTEXT_FRAGMENT_END)
    if end < start:
        errors.append(
            "docs/agent-behaviour.md: context-transparency fragment "
            "markers are out of order"
        )
        return
    fragment = text[start:end + len(CONTEXT_FRAGMENT_END)]
    if fragment not in fenced_blocks(text):
        errors.append(
            "docs/agent-behaviour.md: context-transparency fragment "
            "is hidden in an HTML comment"
        )
    if len(fragment.splitlines()) > CONTEXT_FRAGMENT_MAX_LINES:
        errors.append(
            "docs/agent-behaviour.md: context-transparency fragment is "
            f"{len(fragment.splitlines())} lines, over its "
            f"{CONTEXT_FRAGMENT_MAX_LINES}-line budget guard; do not "
            "compress or weaken operative clauses to fit: restore the "
            "logic and raise the guard consciously in the same change "
            "with the equivalence inventory and the four size/budget "
            "numbers, or move the detail into the full skill with a "
            "pointer from the fragment"
        )
    if len(fragment) > CONTEXT_FRAGMENT_MAX_CHARS:
        errors.append(
            "docs/agent-behaviour.md: context-transparency fragment is "
            f"{len(fragment)} characters, over its "
            f"{CONTEXT_FRAGMENT_MAX_CHARS}-character budget guard; do "
            "not compress or weaken operative clauses to fit: restore "
            "the logic and raise the guard consciously in the same "
            "change with the equivalence inventory and the four "
            "size/budget numbers, or move the detail into the full "
            "skill with a pointer from the fragment"
        )
    actual_hash = canonical_fragment_hash(fragment)
    if actual_hash != CONTEXT_FRAGMENT_SHA256:
        errors.append(
            "docs/agent-behaviour.md: context-transparency fragment "
            "hash mismatch; the fragment changed without the canonical "
            "hash in build_skills.py being updated consciously in the "
            "same change, after re-reading the fragment as a behaviour "
            f"change (expected {CONTEXT_FRAGMENT_SHA256}, "
            f"found {actual_hash})"
        )
    lowered = fragment.lower()
    for marker in CONTEXT_FRAGMENT_MARKERS:
        if marker not in lowered:
            errors.append(
                "docs/agent-behaviour.md: context-transparency fragment "
                f"logic missing or weakened: {marker!r}"
            )
    if "context-transparency.md" not in live_text(text):
        errors.append(
            "docs/agent-behaviour.md: no pointer to the "
            "context-transparency user guide"
        )
    for marker in (
        "long-work skills also carry a short generated context core",
        "quiet-autonomous-work, verify-codified-routine, "
        "repository-analysis and workflow-orchestration are "
        "designated",
        "one editable source",
        "shared/context-core.md",
        "generated copies byte-identical to that source",
        "do not edit this copy",
        "no semantic promise of absence anywhere",
        "a reformatted copy elsewhere is a quotation or drift to "
        "correct in review",
        "a core marker anywhere else in the repository",
        "canonical hash of the source",
        "selective install never loses the minimum even without "
        "this convention",
        "open-ended work process across phases, sources or "
        "repositories",
        "decisions, approvals or a review gate carried across "
        "boundaries",
        "weakening the source and regenerating everywhere fails too",
        "reinforces this convention; it does not replace it",
        "cannot prove the absence of an added negation outside "
        "the hashed fragment and core source",
        "output quality core has not migrated to the registry yet",
        "declared debt, not a second silent architecture",
    ):
        if marker not in live_text(text).lower():
            errors.append(
                "docs/agent-behaviour.md: context core logic missing "
                f"or weakened: {marker!r}"
            )
    guide = ROOT / "docs" / "context-transparency.md"
    if not guide.is_file():
        errors.append(
            "docs/context-transparency.md: missing; the three-meters "
            "user guide lives there"
        )
    else:
        prose = live_text(guide.read_text(encoding="utf-8")).lower()
        for marker in CONTEXT_GUIDE_MARKERS:
            if marker not in prose:
                errors.append(
                    "docs/context-transparency.md: guide logic missing "
                    f"or weakened: {marker!r}"
                )
    for rel in (
        "docs/context-transparency.md",
        "skills/context-handover/SKILL.md",
    ):
        surface = ROOT / rel
        if not surface.is_file():
            # Missing surfaces are refused by their own checks
            # (guide, catalog, skill); naming markers govern the
            # surfaces that exist.
            continue
        prose = live_text(surface.read_text(encoding="utf-8")).lower()
        for marker in CHAT_NAMING_MARKERS:
            if marker not in prose:
                errors.append(
                    f"{rel}: chat-naming logic missing or weakened: "
                    f"{marker!r}"
                )
    config_example = ROOT / "skills/context-handover/config.example.json"
    if config_example.is_file():
        try:
            config = json.loads(config_example.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError, ValueError, RecursionError):
            config = None
        if not isinstance(config, dict) or config.get("role_language") != "en":
            errors.append(
                "skills/context-handover/config.example.json: "
                "role_language default must be en, the published "
                "English vocabulary"
            )
        elif any(
            phrase in str(config.get("notes", "")).lower()
            for phrase in (
                "any roles are fine", "never set it",
                "silent deviations", "real default italian",
                "default italian",
            )
        ) or not all(
            phrase in str(config.get("notes", "")).lower()
            for phrase in (
                "role_language defaults to english",
                "(coord, implement, review, reverify, fix, analysis)",
                "for a local role vocabulary in chat titles",
            )
        ) or CHAT_NAMING_NOTES_SENTENCE.lower() not in str(
            config.get("notes", "")
        ).lower():
            errors.append(
                "skills/context-handover/config.example.json: notes "
                "must declare the role_language English default"
            )
    for rel in (
        "docs/context-transparency.md",
        "skills/context-handover/SKILL.md",
    ):
        surface = ROOT / rel
        if surface.is_file():
            prose = live_text(surface.read_text(encoding="utf-8")).lower()
            if CHAT_NAMING_CANONICAL.lower() not in prose:
                errors.append(
                    f"{rel}: canonical chat-naming paragraph missing "
                    "or altered; exact presence is proved, an added "
                    "negation elsewhere is a declared residual for review"
                )
            for contradiction in (
                "role language fixed", "not user configuration",
                "default italian", "any vocabulary may be used undeclared",
                "used undeclared", "fixed italian",
            ):
                if contradiction in prose:
                    errors.append(
                        f"{rel}: chat-naming contradiction "
                        f"'{contradiction}' refused"
                    )
    skill_surface = ROOT / "skills/context-handover/SKILL.md"
    if skill_surface.is_file():
        full = live_text(skill_surface.read_text(encoding="utf-8"))
        section = full
        import re as _re
        _m = _re.search(r"(?m)^## Configuration[ \t]*$", full)
        start = _m.start() if _m else -1
        if start < 0:
            errors.append(
                "skills/context-handover/SKILL.md: Configuration "
                "heading required; section governance is anchored"
            )
            section = ""
        if start >= 0:
            end = full.find("\n## ", start + 1)
            section = full[start:end if end >= 0 else None]
        prose = section.lower()
        if (
            "role_language` for chat-title roles, default english with "
            "the published vocabulary coord, implement, review, "
            "reverify, fix, analysis, a local vocabulary being "
            "declared configuration"
        ) not in prose:
            errors.append(
                "skills/context-handover/SKILL.md: Configuration "
                "section must declare role_language with English default"
            )
    cases_path = ROOT / "skills/context-handover/evals/cases.json"
    if cases_path.is_file():
        try:
            cases = json.loads(cases_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError, ValueError, RecursionError):
            cases = None
        naming_case = None
        if isinstance(cases, list):
            naming_case = next(
                (c for c in cases if isinstance(c, dict)
                 and c.get("id") == "chat-naming-multi-chat-run"),
                None,
            )
        expect = (
            " ".join(naming_case.get("expect", [])).lower()
            if naming_case else ""
        )
        prompt = str(naming_case.get("prompt", "")).lower() if naming_case else ""
        if not naming_case or naming_case.get("prompt") != (
            CHAT_NAMING_CASE_PROMPT
        ) or naming_case.get("expect") != CHAT_NAMING_CASE_EXPECT or any(
            phrase in prompt + " " + expect
            for phrase in (
                "not a multi-chat", "no register", "does not record",
                "reusable", "assigned by anyone", "after opening",
                "any title", "status in the title is fine",
            )
        ) or not all(
            phrase in expect
            for phrase in (
                "title <run><seq> <unit> <role>",
                "assigned by the coordinator in creation order",
                "never reused", "renaming existing chats records",
                "front-loaded", "seq two digits",
                "state register with origin and return",
                "closed vocabulary", "role_language",
                "defaulting to english", "no status in the title",
                "old-to-new", "single-topic", "human topic-first",
            )
        ):
            errors.append(
                "skills/context-handover/evals/cases.json: "
                "chat-naming case must exist and expect "
                "role_language and the old-to-new mapping"
            )
    index = ROOT / "docs" / "README.md"
    if not index.is_file() or "context-transparency.md" not in live_text(
        index.read_text(encoding="utf-8")
    ):
        errors.append(
            "docs/README.md: context-transparency guide not linked "
            "from the docs index"
        )
    installation = ROOT / "docs" / "installation.md"
    if not installation.is_file():
        errors.append(
            "docs/installation.md: missing; the one-time "
            "context-transparency proposal lives there"
        )
    elif (installation_text := _read_utf8_surface(
            "docs/installation.md", errors)) is not None:
        copyable_installation = fenced_text(installation_text).lower()
        live_installation = live_text(installation_text).lower()
        blocks = [block.lower() for block in fenced_blocks(installation_text)]
        groups = (
            CONTEXT_INSTALLATION_MARKERS[:7],
            CONTEXT_INSTALLATION_MARKERS[7:13],
            CONTEXT_INSTALLATION_MARKERS[13:33],
        )
        for group in groups:
            if not any(all(marker in block for marker in group) for block in blocks):
                errors.append(
                    "docs/installation.md: copyable prompt or schema markers "
                    "are not together in their designated fence block"
                )
        for marker in CONTEXT_INSTALLATION_MARKERS:
            surface = (
                copyable_installation
                if marker in CONTEXT_INSTALLATION_COPYABLE_MARKERS
                else live_installation
            )
            if marker not in surface:
                errors.append(
                    "docs/installation.md: context-transparency "
                    f"installation logic missing or weakened: {marker!r}"
                )
    handover_skill = SKILLS_DIR / "context-handover" / "SKILL.md"
    pointed = handover_skill.is_file() and "governed-values" in handover_skill.read_text(encoding="utf-8")
    for required in ("references/governed-values.md", "references/state-template.md", "references/structured-state-schema.json", "references/ledger-template.md", "references/expected-returns-template.md", "references/watchdog-recipe.md", "scripts/validate_state.py", "scripts/detect_watchdog.py", "config.example.json", "evals/cases.json"):
        if handover_skill.is_file() and not (SKILLS_DIR / "context-handover" / required).is_file():
            errors.append(f"skills/context-handover/{required}: missing; the procedure points at it")
    handover = SKILLS_DIR / "context-handover" / "SKILL.md"
    if handover.is_file():
        live_handover = live_text(
            handover.read_text(encoding="utf-8")
        ).lower()
        for marker in CONTEXT_HANDOVER_PROCEDURE_MARKERS:
            if marker not in live_handover:
                errors.append(
                    "skills/context-handover/SKILL.md: resume or "
                    f"watchdog procedure missing or hidden: {marker!r}"
                )
    # Superseded watchdog formulations: the recipe deferred to a
    # later unit and the 60-minute poll default were replaced by the
    # armed mechanism; neither may survive on an operative surface.
    # The scan covers every operative Markdown, JSON, Python,
    # YAML, text, shell and extensionless surface in the
    # repository -- generated core copies, WORKFLOW, READMEs,
    # catalog, evals, scripts and workflows included -- excluding
    # only provenance history, tests and this validator itself,
    # which carries the phrases as markers. Narrow exact phrases
    # only, never a natural-language grammar: a double-space or
    # hyphen variant of a phrase is a declared residual of that
    # narrowness, caught by review, not by widening the tripwire.
    # One declared exception, surface-shaped as well as
    # line-shaped: a migration line naming the old minute keys in
    # order to migrate them into the seconds keys, only on the two
    # surfaces that document that migration, which is the opposite
    # of surviving as configuration.
    superseded_watchdog = (
        "watchdog recipe is a later unit",
        "watchdog recipe itself is a later unit",
        "watchdog polls only while",
        "polling watchdog only while",
        "watchdog_poll_minutes",
        "watchdog_max_poll_minutes",
        "poll every 60 minutes",
        "watchdog poll 60 minutes",
    )
    for surface in sorted(ROOT.rglob("*")):
        if not surface.is_file() or surface.suffix.lower() not in (
                ".md", ".markdown", ".json", ".py", ".yml",
                ".yaml", ".txt", ".sh", ""):
            continue
        rel = surface.relative_to(ROOT).as_posix()
        if rel == "build_skills.py" or rel.startswith(
                ("provenance/", "tests/", ".git/", "dist/")):
            continue
        if _is_workflow_governed_surface(rel):
            surface_text = _read_utf8_surface(rel, errors)
            if surface_text is None:
                continue
        else:
            surface_text = surface.read_text(
                encoding="utf-8", errors="replace")
        for line in surface_text.splitlines():
            lowered_line = line.lower()
            for formulation in superseded_watchdog:
                if formulation not in lowered_line:
                    continue
                if formulation in (
                        "watchdog_poll_minutes",
                        "watchdog_max_poll_minutes",
                ) and "migrat" in lowered_line and rel in (
                        "docs/installation.md",
                        "skills/context-handover/SKILL.md"):
                    continue
                errors.append(
                    f"{rel}: superseded watchdog formulation "
                    f"survives: {formulation!r}; the armed "
                    "mechanism replaced it"
                )
    for rel in context_governed_docs():
        doc = ROOT / rel
        if not doc.is_file():
            continue
        import html as _html
        doc_text = _read_utf8_surface(rel, errors)
        if doc_text is None:
            continue
        lowered_doc = _html.unescape(doc_text).lower()
        lowered_doc = lowered_doc.replace("\u200b", "").replace("\xa0", " ")
        lowered_doc = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", lowered_doc)
        lowered_doc = re.sub(r"<[^>]+>", " ", lowered_doc)
        lowered_doc = re.sub(r"[*_`]+", "", lowered_doc)
        lowered_doc = lowered_doc.replace("-", " ").replace("_", " ")
        lowered_doc = re.sub(r"\s+", " ", lowered_doc)
        for formulation in CONTEXT_FORBIDDEN_CUT_FORMULATIONS:
            if formulation in lowered_doc:
                errors.append(
                    f"{rel}: cut-under-pressure formulation survives: "
                    f"{formulation!r}; scope, quality, subagents and "
                    "review are never cut for context or quota"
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
# The budget-guard rule must stay codified where it lives: its own
# WORKFLOW section beside the generalisation method, and the
# four-numbers line in the pull request template. Narrow phrases,
# the operative clauses themselves; the equivalence reviewer enforces
# that inventories are true.
BUDGET_GUARD_WORKFLOW_MARKERS = (
    "budgets are guards, never caps",
    "no operative clause is shortened, weakened or deleted to fit "
    "a budget",
    "equivalence inventory against the previous version",
    "zero unclassified",
    "size before, size after, budget before, budget after",
    "estimated cost per payment",
    "regression markers only",
)
BUDGET_GUARD_TEMPLATE_MARKERS = (
    "budget guard",
    "size before",
    "size after",
    "budget before",
    "budget after",
    "estimated cost per payment",
    "zero weakened or lost clauses without approved",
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


def _exactly_one_marker_pair_in(visible: str, start_marker: str,
                                end_marker: str) -> bool:
    """The designated-block live proof, one definition for all users.

    Validator and sync, generated declarations and generated cores
    alike, ask whether the designated block's own marker pair sits
    exactly once in the visible text. Content existing somewhere
    visible never satisfies it, so a hidden block beside a
    duplicated visible copy refuses everywhere, and the checks
    cannot diverge into opposite verdicts on the same state.
    """
    return visible.count(start_marker) == 1 and \
        visible.count(end_marker) == 1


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
            closing = re.match(r"^[ ]{0,3}(`{3,}|~{3,})[ \t]*$", line)
            if (closing and closing.group(1)[0] == fence_char
                    and len(closing.group(1)) >= fence_len):
                fence_char = None
    return "\n".join(kept)


def live_text(text: str) -> str:
    """Live procedure text: no fenced blocks, no HTML comments.

    The shared definition is
    skills/context-handover/references/governed-values.md, executed
    against both validators by the shared case suite in the tests.
    Generated marker lines and the generated comment survive,
    because they delimit and label the live block; every other HTML
    comment span is removed, including multi-line spans and a span
    wrapped around a generated block, so a pointer, claim, provenance
    phrase or block hidden in a comment does not count as live.
    """
    source = strip_fenced_blocks(text)
    kept = []
    position = 0
    while True:
        opening = source.find("<!--", position)
        if opening == -1:
            kept.append(source[position:])
            break
        closing = source.find("-->", opening + 4)
        if closing == -1:
            kept.append(source[position:opening])
            break
        comment = source[opening:closing + 3]
        inner = comment[4:-3].strip()
        if re.fullmatch(
            r"[a-z-]+-core:(?:start|end)|"
            r"generated-declaration:[a-z-]+:(?:start|end)", inner):
            kept.append(source[position:closing + 3])
            position = closing + 3
            continue
        if re.fullmatch(
            r"Generated from \S+ by build_skills\.py "
            r"--sync-(?:cores|declarations)\. Do not edit this "
            r"(?:copy|block); edit the source and regenerate\.",
            inner,
        ):
            kept.append(source[position:opening])
            kept.append("")
            position = closing + 3
            continue
        # Ordinary comment span: skip it, balancing comment openers
        # inside it, so a span wrapped around a generated block (whose
        # markers are themselves comments) hides the whole block.
        kept.append(source[position:opening])
        cursor = closing + 3
        while source.count("<!--", opening, cursor) > source.count(
            "-->", opening, cursor
        ):
            next_closing = source.find("-->", cursor)
            if next_closing == -1:
                cursor = len(source)
                break
            cursor = next_closing + 3
        position = cursor
    return "".join(kept)


def copyable_text(text: str) -> str:
    """Declared copyable blocks: fences kept, comment spans removed.

    Ready prompts, the register schema and the always-on fragment
    live legitimately in copyable fences; wrapping them in an HTML
    comment hides them and does not count as present.
    """
    kept = []
    position = 0
    while True:
        opening = text.find("<!--", position)
        if opening == -1:
            kept.append(text[position:])
            break
        closing = text.find("-->", opening + 4)
        if closing == -1:
            kept.append(text[position:opening])
            break
        comment = text[opening:closing + 3]
        inner = comment[4:-3].strip()
        if re.fullmatch(
            r"[a-z-]+-core:(?:start|end)|context-transparency:(?:start|end)|workflow-orchestration:(?:start|end)",
            inner,
        ):
            kept.append(text[position:closing + 3])
            position = closing + 3
            continue
        kept.append(text[position:opening])
        cursor = closing + 3
        while text.count("<!--", opening, cursor) > text.count(
            "-->", opening, cursor
        ):
            next_closing = text.find("-->", cursor)
            if next_closing == -1:
                cursor = len(text)
                break
            cursor = next_closing + 3
        position = cursor
    return "".join(kept)


def fenced_text(text: str) -> str:
    """Content inside fences only, comment spans removed.

    Declared copyable surfaces must sit inside a real fence, so
    pasting the block carries them; prose presence does not count.
    """
    kept = []
    fence = None
    for line in copyable_text(text).splitlines():
        opening = re.match(r"^[ ]{0,3}(`{3,}|~{3,})(.*)$", line)
        if fence is None and opening and not (
            opening.group(1)[0] == "`" and "`" in opening.group(2)
        ):
            fence = opening.group(1)
            continue
        if fence is not None:
            closing = re.match(r"^[ ]{0,3}(`{3,}|~{3,})[ \t]*$", line)
            if closing and closing.group(1)[0] == fence[0] and len(
                closing.group(1)
            ) >= len(fence):
                fence = None
                continue
            kept.append(line)
    return copyable_text("\n".join(kept))


def fenced_blocks(text: str) -> list[str]:
    """Each fence block content, comment-aware over the whole document."""
    blocks, kept, fence = [], [], None
    for line in copyable_text(text).splitlines():
        opening = re.match(r"^[ ]{0,3}(`{3,}|~{3,})(.*)$", line)
        if fence is None and opening and not (
            opening.group(1)[0] == "`" and "`" in opening.group(2)
        ):
            fence, kept = opening.group(1), []
            continue
        if fence is not None:
            closing = re.match(r"^[ ]{0,3}(`{3,}|~{3,})[ \t]*$", line)
            if closing and closing.group(1)[0] == fence[0] and len(closing.group(1)) >= len(fence):
                blocks.append("\n".join(kept)); fence = None; continue
            kept.append(line)
    return blocks

def _inventory_section(text: str) -> str | None:
    """The Generalisation inventory section, or None.

    Fenced code blocks are stripped first, so a heading quoted as an
    example does not count, and the section ends at the next level-2
    heading, so counts elsewhere in the note do not count either.
    """
    stripped = live_text(text)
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
            catalog = json.loads(catalog_path.read_text(encoding="utf-8"), object_pairs_hook=_no_duplicate_json_keys, parse_constant=_reject_json_constant)
        except (json.JSONDecodeError, UnicodeDecodeError, ValueError, RecursionError):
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
        text = live_text(workflow.read_text(encoding="utf-8")).lower()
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
        text = live_text(template.read_text(encoding="utf-8")).lower()
        for marker in PR_TEMPLATE_MARKERS:
            if marker not in text:
                errors.append(
                    ".github/pull_request_template.md: generalisation gate "
                    f"marker missing: {marker!r}"
                )
    if workflow.is_file():
        text = live_text(workflow.read_text(encoding="utf-8")).lower()
        for marker in BUDGET_GUARD_WORKFLOW_MARKERS:
            if marker not in text:
                errors.append(
                    f"WORKFLOW.md: budget-guard rule marker missing: "
                    f"{marker!r}"
                )
    if template.is_file():
        text = live_text(template.read_text(encoding="utf-8")).lower()
        for marker in BUDGET_GUARD_TEMPLATE_MARKERS:
            if marker not in text:
                errors.append(
                    ".github/pull_request_template.md: budget-guard "
                    f"line marker missing: {marker!r}"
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
        section = _inventory_section(live_text(note.read_text(encoding="utf-8")))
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
        ) and not re.search(
            r"^-\s*Recreation from zero:\s*pending\b.*"
            r"\bnot released\b", section, re.MULTILINE
        ):
            errors.append(
                f"{rel}: recreation-from-zero outcome must be anchored "
                "to 'passed', or declared 'pending ... not released' "
                "while the item is unreleased and its pilot and "
                "recreation units have not run; failed or absent does "
                "not close a generalisation, and pending never "
                "satisfies the merge gate"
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
                unfenced = live_text(record)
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
                word_numbers = {
                    "twenty": 20, "twenty-one": 21, "twenty-two": 22,
                    "twenty-three": 23, "twenty-four": 24,
                    "twenty-five": 25, "twenty-six": 26,
                    "twenty-seven": 27, "twenty-eight": 28,
                }
                word_match = re.search(
                    r"\b(" + "|".join(word_numbers) + r") of \1\b",
                    unfenced.lower(),
                )
                if word_match and word_numbers[word_match.group(1)] != rows:
                    errors.append(
                        f"{rel}: recreation record word count disagrees "
                        "with its rows"
                    )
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
        if path.is_symlink() or any(
            parent.is_symlink()
            for parent in path.parents
            if parent != folder and folder in parent.parents
        ):
            continue
        if "__pycache__" in path.parts or archive_perimeter_error(
            path.relative_to(folder).parts
        ) is not None:
            continue
        rel = path.relative_to(folder).as_posix().encode()
        data = path.read_bytes()
        digest.update(len(rel).to_bytes(8, "big"))
        digest.update(rel)
        digest.update(len(data).to_bytes(8, "big"))
        digest.update(data)
    return "sha256:" + digest.hexdigest()



def _reject_json_constant(name):
    raise ValueError(f"non-standard JSON constant {name}")

def _no_duplicate_json_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result

def check_consumer_scan(errors: list[str]) -> None:
    """Realignment is behaviour, not only parity, codified in place.

    The phrase sets are the operative clauses, not tokens: manifest,
    discovery, register schema, closure state and proof must all be
    present, so hollowing the protocol to a title plus keywords fails.
    """
    required = (
        ("docs/installation.md",
         ("Consumer scan: realignment is behaviour, not only parity",
          "changed-rule manifest", "superseded formulations",
          "expected consumer kinds", "Discover the consumers",
          "scheduled-jobs list", "Spaces list", "unsearched",
          "declared exception", "Silence is not an exception",
          "behavioural proof", "controlled or dry run",
          "specific consent", "scan_state", "stays `open`",
          "verify-codified-routine", '"consumers"',
          '"external_enhancers"', '"companions"',
          '"schema_version": 3', '"pre_v3_state"',
          "never proposed is not refused",
          "pinned_ref", "invocation",
          "the scan starts from a manifest, never from inference",
          "Closure is a state, not a feeling",
          "every expected consumer kind is reconciled",
          "A scan with unsearched consumers",
          "Realignment is behaviour, not only parity: when a rule changed",
          "Il riallineamento è comportamento, non solo parità",
          "external_enhancers; record my declines there too",
          "registra lì anche i miei rifiuti",
          "no model invocation attempted or",
          "nessuna invocazione del",
          "expected_kind_states", "migrated_from",
          "only if I confirm", "solo se confermo",
          "only as I confirm", "solo come confermo io",
          "every expected consumer kind reconciled",
          "ogni tipo di consumatore atteso riconciliato")),
        ("WORKFLOW.md",
         ("consumer scan", "changed-rule manifest",
          "superseded formulations", "declared exception",
          "none left unsearched", "stays open",
          "Parity of installed items alone does not close a rule change")),
        ("skills/context-handover/SKILL.md",
         ("Worker-chat lifecycle", "single owner of deletion",
          "check_chat_register.py <chat-register.json> --gate", "never archived",
          "Permission cards are born in the chat executing the action",
          "chat-register.json", "live_verified_at",
          "is declared reached while deletable chats remain")),
        ("skills/verify-codified-routine/SKILL.md",
         ("Consumer scan: the realignment gate",
          "changed-rule manifest", "superseded formulation",
          "declared exception", "behavioural proof",
          "scan_state", "unsearched", "side effects",
          "Never infer the search list from the diff alone",
          "Naming unsearched consumers never closes the scan")),
        (".github/pull_request_template.md",
         ("changed-rule manifest", "consumer scan",
          "none left unsearched", "stays open")),
    )
    installation = ROOT / "docs/installation.md"
    text = _read_utf8_surface("docs/installation.md", errors) \
        if installation.is_file() else None
    if text is not None:
        for clause, minimum in (("only if I confirm", 2),
                                ("solo se confermo", 2),
                                ("exception only as I confirm", 1),
                                ("come confermo io, nomina", 1)):
            if text.count(clause) < minimum:
                errors.append(
                    "docs/installation.md: prompt confirmation clause "
                    f"{clause!r} appears {text.count(clause)} time(s), "
                    f"expected at least {minimum} (enhancer and "
                    "consumer prompts)"
                )
    for rel, phrases in required:
        path = ROOT / rel
        if not path.is_file():
            if rel.startswith("skills/"):
                continue
            errors.append(f"{rel}: missing; the consumer-scan protocol "
                          "lives there")
            continue
        surface_text = _read_utf8_surface(rel, errors)
        if surface_text is None:
            continue
        text = surface_text.lower()
        for phrase in phrases:
            if phrase.lower() not in text:
                errors.append(
                    f"{rel}: consumer-scan protocol missing {phrase!r}"
                )

# The canonical sister-skill declarations. Every item carrying the
# output quality core declares both, exactly as here: origin, path,
# licence, layer and installation semantics are not free text, because
# a falsified origin or licence is a false declaration to the user.
CANONICAL_EXTERNAL_ENHANCERS = {
    "wait-what": {
        "id": "wait-what",
        "layer": "language and context",
        "origin": "https://github.com/mattpocock/skills",
        "path": "skills/productivity/wait-what",
        "licence": "MIT",
        "install": (
            "Optional. Install only this skill from the origin "
            "repository, following its instructions, pinned to the "
            "tag or commit the user approved; never copied into this "
            "package, never required, never installed silently."
        ),
    },
    "show-me": {
        "id": "show-me",
        "layer": "visual",
        "origin": "https://github.com/humanlayer/skills",
        "path": "plugins/show-me/skills/show-me",
        "licence": "MIT",
        "install": (
            "Optional. Install only this skill from the origin "
            "repository, following its instructions, pinned to the "
            "tag or commit the user approved; never copied into this "
            "package, never required, never installed silently."
        ),
    },
}
EXTERNAL_ENHANCER_FIELDS = frozenset(
    ("id", "layer", "origin", "path", "licence", "install"))
# Declared phase-tool enhancers carry the full declaration: level,
# phase, regime, artefact, signal, non-use condition, generic
# fallback and the approved pin the licence was verified at. The
# catalog is the single source for every field; the signal table is
# generated from it. The group is all-or-nothing, so a half-declared
# enhancer, a level without a signal or a pin without a regime,
# refuses instead of reading as complete.
EXTERNAL_ENHANCER_LEVEL_FIELDS = frozenset(
    ("level", "phase", "regime", "artefact", "signal", "non_use",
     "fallback", "approved_pin"))
COMPANION_FIELDS = frozenset(
    ("id", "role", "origin", "path", "licence", "approved_pin",
     "source_documents", "install"))
LICENCE_NAME_RE = re.compile(
    r"(?:MIT|Apache-2\.0|BSD-(?:2|3)-Clause|ISC|Zlib|"
    r"GPL-[23]\.0(?:-only|-or-later)?|"
    r"LGPL-[23](?:\.1)?(?:-only|-or-later)?|"
    r"AGPL-3\.0(?:-only|-or-later)?|MPL-2\.0|EPL-2\.0|"
    r"CC0-1\.0|CC-BY(?:-SA)?-4\.0|Unlicense)")
APPROVED_PIN_RE = re.compile(r"[0-9a-f]{40}")
# The install contradiction guard, one definition for enhancers
# and companions: the never-in-silence promise must not be
# contradicted inside the declaration itself.
INSTALL_CONTRADICTION_RE = re.compile(
    r"required in practice|mandatory|except|must install|"
    r"must use it|automatically|compulsory|obligatory|"
    r"do not ask|bundle it|"
    r"without asking|copy (?:it|its files) into|"
    r"in name but|only a label|"
    r"(?<!never )(?<!never be )install(?:ed)? silently")


def _plain_https_origin(origin) -> bool:
    """A plain https origin with a host, nothing hidden in it.

    An unparsable port or host is the origin error it is, refused
    by the caller by name, never a traceback from the URL parser.
    """
    if not isinstance(origin, str):
        return False
    try:
        parsed = urllib.parse.urlparse(origin)
        port = parsed.port
        credentials = (parsed.username, parsed.password)
    except ValueError:
        return False
    return (parsed.scheme == "https" and bool(parsed.netloc)
            and "." in parsed.netloc
            and not any(credentials)
            and port is None
            and ".." not in parsed.path.split("/")
            and "%" not in origin
            and not parsed.query and not parsed.fragment)


def _relative_declaration_path(path_value,
                               allow_repository_root=False) -> bool:
    """A relative path inside the origin repository, without .."""
    if not isinstance(path_value, str):
        return False
    if allow_repository_root and path_value == "repository root":
        return True
    decoded = urllib.parse.unquote(path_value)
    return not (path_value.startswith("/")
                or "\\" in path_value
                or "%" in path_value or "?" in path_value
                or "#" in path_value
                or decoded != path_value
                or any(part in ("", ".", "..")
                       for part in decoded.split("/")))


def _licence_name(licence) -> bool:
    """A licence name, from the one licence pattern."""
    return isinstance(licence, str) and bool(
        LICENCE_NAME_RE.fullmatch(licence.strip()))


def check_catalog(errors: list[str]) -> None:
    """catalog.json must match the real contents, item by item."""
    catalog_path = ROOT / "catalog.json"
    if not catalog_path.is_file():
        errors.append("catalog.json: missing")
        return
    try:
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"), object_pairs_hook=_no_duplicate_json_keys, parse_constant=_reject_json_constant)
    except (json.JSONDecodeError, UnicodeDecodeError, ValueError, RecursionError):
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
        readme_raw = _read_utf8_surface("README.md", errors)
        readme_text = live_text(readme_raw or "")
        readme_text = re.sub(r"`[^`\n]*`", "", readme_text)
        matches = re.findall(r"Status: version (\d+\.\d+\.\d+)", readme_text)
        if readme_raw is not None and len(matches) != 1:
            errors.append("README.md: exactly one status version line is required")
        elif matches and matches[0] != catalog.get("version"):
            errors.append(
                "README.md: status version disagrees with catalog.json version"
            )
    if not items:
        errors.append("catalog.json: items is empty; a catalog with no "
                      "items validates nothing")
        return
    if readme.is_file():
        words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
                 "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
                 "eleven": 11, "twelve": 12}
        count_match = re.search(r"Status: version [\d.]+ — (\w+) skills?,",
                                readme_text)
        skill_count = sum(1 for item in items
                          if isinstance(item, dict)
                          and item.get("type") == "skill")
        if "Status: version" in readme_text and not count_match:
            errors.append(
                "README.md: status line carries no skill count; the "
                "count is part of the status declaration, not "
                "deletable decoration"
            )
        stated = None
        if count_match:
            stated = (int(count_match.group(1))
                      if count_match.group(1).isdigit()
                      else words.get(count_match.group(1)))
        if count_match and stated != skill_count:
            errors.append(
                "README.md: status skill count disagrees with the "
                f"catalog ({count_match.group(1)} against "
                f"{skill_count} catalogued skills)"
            )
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
        if isinstance(deps, list) and len(deps) != len(set(deps)):
            errors.append(f"catalog.json: {item_id!r} depends_on duplicates an id")
        if not isinstance(deps, list) or item_id in deps:
            errors.append(f"catalog.json: {item_id!r} depends_on invalid or self-dependency")
            deps = []
        for dependency in deps:
            if dependency not in ids:
                errors.append(f"catalog.json: {item_id!r} depends on unknown {dependency!r}")
        enhanced = item.get("enhanced_by", [])
        if isinstance(enhanced, list) and len(enhanced) != len(set(enhanced)):
            errors.append(f"catalog.json: {item_id!r} enhanced_by duplicates an id")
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
        external = item.get("external_enhancers", [])
        if not isinstance(external, list):
            errors.append(
                f"catalog.json: {item_id!r} external_enhancers must be a list"
            )
            external = []
        external_ids = []
        for entry in external:
            if not isinstance(entry, dict):
                errors.append(
                    f"catalog.json: {item_id!r} external_enhancers entries "
                    "must be objects"
                )
                continue
            if set(entry) not in (EXTERNAL_ENHANCER_FIELDS,
                                  EXTERNAL_ENHANCER_FIELDS
                                  | EXTERNAL_ENHANCER_LEVEL_FIELDS):
                errors.append(
                    f"catalog.json: {item_id!r} external enhancer "
                    f"{entry.get('id')!r} fields must be exactly "
                    f"{sorted(EXTERNAL_ENHANCER_FIELDS)} or those plus "
                    f"{sorted(EXTERNAL_ENHANCER_LEVEL_FIELDS)}, got "
                    f"{sorted(entry)}"
                )
            if EXTERNAL_ENHANCER_LEVEL_FIELDS <= set(entry):
                if type(entry.get("level")) is not int or \
                        entry.get("level") not in (1, 2):
                    errors.append(
                        f"catalog.json: {item_id!r} external enhancer "
                        f"{entry.get('id')!r} level must be 1 or 2"
                    )
                for field in ("phase", "regime", "artefact", "signal",
                              "non_use", "fallback"):
                    value = entry.get(field)
                    if not isinstance(value, str) or not value.strip():
                        errors.append(
                            f"catalog.json: {item_id!r} external "
                            f"enhancer {entry.get('id')!r} field "
                            f"{field!r} must be a non-empty string"
                        )
                fallback = entry.get("fallback")
                if isinstance(fallback, str) and (
                        len(fallback.strip()) < 20
                        or len(fallback.split()) < 4):
                    errors.append(
                        f"catalog.json: {item_id!r} external enhancer "
                        f"{entry.get('id')!r} fallback is not a "
                        "meaningful generic procedure; refusing the "
                        "enhancer must leave a named fallback governing"
                    )
                pin = entry.get("approved_pin")
                if not isinstance(pin, str) or not APPROVED_PIN_RE.fullmatch(pin):
                    errors.append(
                        f"catalog.json: {item_id!r} external enhancer "
                        f"{entry.get('id')!r} approved_pin must be a "
                        "full 40-character commit hash, the pin the "
                        "licence was verified at"
                    )
            for field in sorted(EXTERNAL_ENHANCER_FIELDS):
                value = entry.get(field)
                if not isinstance(value, str) or not value.strip():
                    errors.append(
                        f"catalog.json: {item_id!r} external enhancer "
                        f"{entry.get('id')!r} field {field!r} must be a "
                        "non-empty string"
                    )
            entry_id = entry.get("id")
            if isinstance(entry_id, str):
                external_ids.append(entry_id)
                if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", entry_id):
                    errors.append(
                        f"catalog.json: {item_id!r} external enhancer id "
                        f"{entry_id!r} is not a kebab-case identifier"
                    )
                if entry_id in ids:
                    errors.append(
                        f"catalog.json: {item_id!r} external enhancer "
                        f"{entry_id!r} is also a catalog item; external "
                        "enhancers live outside the catalog"
                    )
            origin = entry.get("origin")
            if isinstance(origin, str) and \
                    not _plain_https_origin(origin):
                errors.append(
                    f"catalog.json: {item_id!r} external enhancer "
                    f"{entry_id!r} origin is not a plain https URL "
                    "with a host"
                )
            path_value = entry.get("path")
            if isinstance(path_value, str) and \
                    not _relative_declaration_path(path_value):
                errors.append(
                    f"catalog.json: {item_id!r} external enhancer "
                    f"{entry_id!r} path must be a relative path "
                    "inside the origin repository, without .."
                )
            licence = entry.get("licence")
            if isinstance(licence, str) and re.match(
                    r"(?i)(?:not|no|non|unlicensed|proprietary)\b",
                    licence.strip()):
                errors.append(
                    f"catalog.json: {item_id!r} external enhancer "
                    f"{entry_id!r} licence {licence!r} is a negation, "
                    "not a licence name"
                )
            if isinstance(licence, str) and not _licence_name(licence):
                errors.append(
                    f"catalog.json: {item_id!r} external enhancer "
                    f"{entry_id!r} licence is not a licence name"
                )
            install = entry.get("install")
            if isinstance(install, str):
                lowered = install.lower()
                if ("optional" not in lowered
                        or "never copied" not in lowered
                        or "never required" not in lowered
                        or INSTALL_CONTRADICTION_RE.search(lowered)):
                    errors.append(
                        f"catalog.json: {item_id!r} external enhancer "
                        f"{entry_id!r} install must state optional, "
                        "never copied and never required"
                    )
            # A wrongly typed id is already refused by name above;
            # it must never reach a hash lookup unguarded.
            canonical = CANONICAL_EXTERNAL_ENHANCERS.get(entry_id) \
                if isinstance(entry_id, str) else None
            if canonical is not None and {
                    field: entry.get(field)
                    for field in EXTERNAL_ENHANCER_FIELDS} != canonical:
                errors.append(
                    f"catalog.json: {item_id!r} external enhancer "
                    f"{entry_id!r} differs from the canonical "
                    "declaration (layer, origin, path, licence, "
                    "install); a falsified origin or licence is a "
                    "false declaration"
                )
        if len(external_ids) != len(set(external_ids)):
            errors.append(
                f"catalog.json: {item_id!r} external_enhancers duplicates "
                "an id"
            )
        companions = item.get("companions", [])
        if not isinstance(companions, list):
            errors.append(
                f"catalog.json: {item_id!r} companions must be a list"
            )
            companions = []
        companion_ids = []
        for entry in companions:
            if not isinstance(entry, dict):
                errors.append(
                    f"catalog.json: {item_id!r} companions entries "
                    "must be objects"
                )
                continue
            if set(entry) != COMPANION_FIELDS:
                errors.append(
                    f"catalog.json: {item_id!r} companion "
                    f"{entry.get('id')!r} fields must be exactly "
                    f"{sorted(COMPANION_FIELDS)}, got {sorted(entry)}"
                )
            _source_documents_sound(
                entry,
                f"{item_id!r} companion {entry.get('id')!r}",
                errors)
            for field in sorted(COMPANION_FIELDS - {
                    "source_documents"}):
                value = entry.get(field)
                if not isinstance(value, str) or not value.strip():
                    errors.append(
                        f"catalog.json: {item_id!r} companion "
                        f"{entry.get('id')!r} field {field!r} must be "
                        "a non-empty string"
                    )
            companion_id = entry.get("id")
            if isinstance(companion_id, str):
                companion_ids.append(companion_id)
                if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",
                                    companion_id):
                    errors.append(
                        f"catalog.json: {item_id!r} companion id "
                        f"{companion_id!r} is not a kebab-case "
                        "identifier"
                    )
                if companion_id in ids:
                    errors.append(
                        f"catalog.json: {item_id!r} companion "
                        f"{companion_id!r} is also a catalog item; "
                        "companions live outside the catalog"
                    )
            origin = entry.get("origin")
            if isinstance(origin, str) and \
                    not _plain_https_origin(origin):
                errors.append(
                    f"catalog.json: {item_id!r} companion "
                    f"{companion_id!r} origin is not a plain "
                    "https URL with a host"
                )
            path_value = entry.get("path")
            if isinstance(path_value, str) and \
                    not _relative_declaration_path(
                        path_value, allow_repository_root=True):
                errors.append(
                    f"catalog.json: {item_id!r} companion "
                    f"{companion_id!r} path must be a relative "
                    "path inside the origin repository, without .."
                )
            licence = entry.get("licence")
            if isinstance(licence, str) and not _licence_name(licence):
                errors.append(
                    f"catalog.json: {item_id!r} companion "
                    f"{companion_id!r} licence is not a licence name; "
                    "a companion without a verified licence is not "
                    "declared"
                )
            pin = entry.get("approved_pin")
            if isinstance(pin, str) and not APPROVED_PIN_RE.fullmatch(pin):
                errors.append(
                    f"catalog.json: {item_id!r} companion "
                    f"{companion_id!r} approved_pin must be a full "
                    "40-character commit hash"
                )
            install = entry.get("install")
            if isinstance(install, str):
                lowered = install.lower()
                if ("optional" not in lowered
                        or "vendoring" not in lowered
                        or "never copied" not in lowered
                        or "never required" not in lowered
                        or "never installed silently" not in lowered
                        or INSTALL_CONTRADICTION_RE.search(lowered)):
                    errors.append(
                        f"catalog.json: {item_id!r} companion "
                        f"{companion_id!r} install must state "
                        "optional, vendoring, never copied, never "
                        "required and never installed silently, "
                        "without contradicting itself"
                    )
        if len(companion_ids) != len(set(companion_ids)):
            errors.append(
                f"catalog.json: {item_id!r} companions duplicates an id"
            )
        # Criterion: every item carrying the output quality core
        # declares both sister skills, canonically.
        carries_core = False
        for core_rel in ("SKILL.md", "analysis-prompt.md"):
            core_file = ROOT / item_path / core_rel
            if core_file.is_file():
                core_text = _read_utf8_surface(
                    f"{item_path}/{core_rel}", errors)
                if core_text is not None and \
                        "<!-- output-core:start -->" in core_text:
                    carries_core = True
        if carries_core:
            for required in CANONICAL_EXTERNAL_ENHANCERS:
                if required not in external_ids:
                    errors.append(
                        f"catalog.json: {item_id!r} carries the output "
                        f"quality core but does not declare the "
                        f"external enhancer {required!r}; the "
                        "explanation layers declare their sister "
                        "skills, never copy them"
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
    for doc_rel, phrases in (
        ("docs/external-tools.md",
         ("wait-what", "show-me", "https://github.com/mattpocock/skills",
          "skills/productivity/wait-what",
          "https://github.com/humanlayer/skills",
          "plugins/show-me/skills/show-me", "MIT", "external enhancer",
          "disable-model-invocation: true", "user-invoked",
          "single-skill perimeter", "pinned to the tag or commit",
          "visible in the agent's skill list",
          "test invocation", "never copied", "never required",
          "So there are exactly two honest states",
          "A visible original without that adaptation stays user-invoked",
          "no model invocation is attempted or claimed",
          "generated-declaration:workflow-counts:start",
          "generated-declaration:companions:start",
          "never proposed does not mean refused",
          "licence verified at origin at that pin",
          "single source for those fields",
          "source documents are enumerated in `catalog.json`",
          "shell-guard form",
          "pin delta is empty",
          "declared residual")),
        ("docs/installation.md",
         ("external_enhancers", "wait-what", "show-me",
          "disable-model-invocation: true", "user-invoked",
          "single-skill perimeter", "pinned_ref",
          "test invocation", "never copied into this package",
          "a visible unadapted original stays user-invoked",
          "the core prevailing in conflict",
          '"companions"', '"schema_version": 3',
          "Level Two enhancers are declared in the catalog",
          "never proposed does not mean refused")),
    ):
        doc = ROOT / doc_rel
        if not doc.is_file():
            errors.append(f"{doc_rel}: missing; external enhancers are "
                          "declared there")
            continue
        doc_text = _read_utf8_surface(doc_rel, errors)
        if doc_text is None:
            continue
        for phrase in phrases:
            if phrase not in doc_text:
                errors.append(
                    f"{doc_rel}: external enhancer declaration missing "
                    f"{phrase!r}"
                )




def build_archives(dirs: list[Path]) -> list[Path]:
    import shutil
    import tempfile

    # Stage beside DIST_DIR, on the same filesystem: staging in the
    # system temporary folder makes the final rename fail with a
    # cross-device link error wherever the repository lives on a
    # different device from that folder, which recreation from zero
    # in a clean environment reproduced.
    DIST_DIR.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(
        prefix=".musesskills-dist-", dir=DIST_DIR.parent))
    built = []
    folders = archive_folders(dirs)
    for folder in folders:
        root_reason = archive_dir_perimeter_error((folder.name,))
        if root_reason is not None:
            raise SystemExit(
                "Refusing to archive item with hidden or unsafe "
                f"root: {folder} ({root_reason})"
            )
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
            if path.is_dir():
                reason = archive_dir_perimeter_error(
                    path.relative_to(folder).parts
                )
                if reason is not None:
                    raise SystemExit(
                        "Refusing to archive hidden or unsafe folder: "
                        f"{path} ({reason})"
                    )
                continue
            if not path.is_file():
                raise SystemExit(
                    f"Refusing to archive non-regular file: {path}"
                )
            if path.is_file():
                reason = archive_perimeter_error(
                    path.relative_to(folder).parts
                )
                if reason is not None:
                    raise SystemExit(
                        "Refusing to archive hidden or unsafe file: "
                        f"{path} ({reason})"
                    )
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
    parser.add_argument(
        "--sync-declarations",
        action="store_true",
        help="regenerate marked declaration blocks from their single "
        "sources; with --check, report stale blocks and write nothing",
    )
    parser.add_argument(
        "--sync-cores",
        action="store_true",
        help="regenerate core copies from their one editable source; "
        "with --check, report stale copies and write nothing",
    )
    args = parser.parse_args()

    if args.sync_declarations:
        return sync_declarations(check=args.check)
    if args.sync_cores:
        return sync_cores(check=args.check)

    errors: list[str] = []
    dirs = check_skills(errors)
    check_archive_perimeter(errors, dirs)
    check_output_core(errors, dirs)
    check_context_core(errors, dirs)
    check_core_markers_repository(errors)
    check_selective_install_declarations(errors)
    check_delivery_surfaces(errors)
    check_context_transparency(errors)
    check_workflow_fragment(errors)
    check_workflow_declarations(errors)
    check_structured_run_state(errors)
    check_generalisation_method(errors, dirs)
    check_consumer_scan(errors)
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
