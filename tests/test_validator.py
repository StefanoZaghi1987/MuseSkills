"""Tests for build_skills.py, including the negative cases.

The validator must fail loudly on a malformed skill, on denylisted
personal data and on undeclared Muse capabilities. A validator that
only ever passes is decoration.
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import build_skills  # noqa: E402

# Fictional development-run fixture. Repository tests never read the
# record of a real run: run artefacts are ephemeral and deleted
# before merge, so the fixture is invented and lives here.
VALID_STATE = """# State: example-run
<!-- structured-state:start -->
Generated from state.json: run=open; units=U1=done,U2=not-started; approvals_given=["plan approved"]; approvals_still_required=["merge", "release"]; resume={"approval_scope": "none", "claim": "none", "policy": "announce-and-ask", "register": "expected-returns.json", "trigger": "user asks to continue or an expected return expires", "watchdog": "armed; mode=hook; id=example-run; poll every 60 seconds; armed_at 2026-01-15T09:30:00+01:00; expires 2026-01-16T09:30:00+01:00"}; next_step="U2, the next unit."; open_returns=["review-verdict-u2"].
<!-- structured-state:end -->

Updated: 15 January 2026, U1 done

**Run:** open

**Scope:** the example run only.

**Last verified commit:** abc1234 · **Next step:** U2, the next unit.

## Units

| Unit | State | Check result, commit, and review if asked |
|---|---|---|
| U1 | done | unit tests green, fresh review passed |
| U2 | not started | |

## Decisions taken

| Decision | Reason | If it is wrong |
|---|---|---|
| Stay by default | compaction managed in place | revisit on measured loss |

## Open questions

| Question | Options, recommended first | Blocks |
|---|---|---|
| None | | |

## Approvals

- Given: plan approved
- Still required: merge; release

## Resume contract

- Policy: announce-and-ask
- Approval scope: none
- Trigger: user asks to continue or an expected return expires
- Register: expected-returns.json
- Watchdog: armed; mode=hook; id=example-run; poll every 60 seconds; armed_at 2026-01-15T09:30:00+01:00; expires 2026-01-16T09:30:00+01:00
- Claim: none

## Expected returns

- Register: expected-returns.json
- Open entries: 1
- Open ids: review-verdict-u2

## Rules that hold

- No commit without explicit approval.

## Checks not run and refused actions

- None.

## For the next session

- **Failed attempts:** none yet.
- **Warnings:** readings are estimates.
"""

VALID_LEDGER = """2026-01-15 09:30 | measurement | coordinator | baseline estimated, green
2026-01-15 11:05 | checkpoint | coordinator | U1 verified, state updated
2026-01-15 11:10 | watchdog | coordinator | armed, poll every 60 seconds, expires 2026-01-16 09:30
"""

VALID_RETURNS = {
    "schema_version": 2,
    "run_id": "example-run",
    "updated_at": "2026-01-15T11:05:00+01:00",
    "entries": [
        {
            "id": "review-verdict-u2",
            "kind": "review-verdict",
            "origin": "U2 review chat",
            "return_to": "coordinator chat",
            "created_at": "2026-01-15T11:05:00+01:00",
            "expected_by": "2026-01-15T16:00:00+01:00",
            "expiry_at": "2026-01-16T09:30:00+01:00",
            "status": "expected",
            "last_checked_at": "2026-01-15T11:05:00+01:00",
            "received_at": None,
            "evidence": None,
            "next_action_on_expiry": "check the review chat and announce",
            "idempotency_key": "example-run:review-verdict-u2:u1",
            "check_at": "2026-01-15T16:29:30+01:00",
            "evidence_path": "returns/review-verdict-u2.md",
            "attempts": 0,
            "claim": None,
        }
    ],
}


VALID_STRUCTURED = {
    "schema_version": 1,
    "run_id": "example-run",
    "run": "open",
    "units": {"U1": "done", "U2": "not-started"},
    "approvals_given": ["plan approved"],
    "approvals_still_required": ["merge", "release"],
    "resume": {
        "policy": "announce-and-ask",
        "approval_scope": "none",
        "trigger": "user asks to continue or an expected return expires",
        "register": "expected-returns.json",
        "watchdog": (
            "armed; mode=hook; id=example-run; poll every 60 seconds; "
            "armed_at 2026-01-15T09:30:00+01:00; "
            "expires 2026-01-16T09:30:00+01:00"
        ),
        "claim": "none",
    },
    "next_step": "U2, the next unit.",
    "open_returns": ["review-verdict-u2"],
}



EXTERNAL_ENHANCERS = [
    {"id": "wait-what", "layer": "language and context",
     "origin": "https://github.com/mattpocock/skills",
     "path": "skills/productivity/wait-what", "licence": "MIT",
     "install": "Optional. Install only this skill from the origin repository, following its instructions, pinned to the tag or commit the user approved; never copied into this package, never required, never installed silently."},
    {"id": "show-me", "layer": "visual",
     "origin": "https://github.com/humanlayer/skills",
     "path": "plugins/show-me/skills/show-me", "licence": "MIT",
     "install": "Optional. Install only this skill from the origin repository, following its instructions, pinned to the tag or commit the user approved; never copied into this package, never required, never installed silently."},
]


class FrontmatterTests(unittest.TestCase):
    def test_valid_frontmatter(self):
        data = build_skills.parse_frontmatter(
            "---\nname: demo-skill\ndescription: Does a thing.\n---\nBody.\n"
        )
        self.assertEqual(data["name"], "demo-skill")

    def test_unclosed_frontmatter(self):
        self.assertIsNone(build_skills.parse_frontmatter("---\nname: demo\n"))

    def test_missing_frontmatter(self):
        self.assertIsNone(build_skills.parse_frontmatter("No frontmatter.\n"))


class ValidatorEndToEndTests(unittest.TestCase):
    def run_validator(self, files: dict[str, str], denylist: str = "") -> int:
        tmp = Path(tempfile.mkdtemp())
        try:
            shutil.copy(ROOT / "build_skills.py", tmp / "build_skills.py")
            for rel, content in files.items():
                path = tmp / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            catalog_file = tmp / "catalog.json"
            if catalog_file.is_file():
                try:
                    catalog = json.loads(catalog_file.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    catalog = None
                if isinstance(catalog, dict):
                    for item in catalog.get("items", []):
                        folder = tmp / item.get("path", "")
                        if folder.is_dir() and "content_hash" not in item:
                            digest = hashlib.sha256()
                            for path in sorted(
                                p for p in folder.rglob("*") if p.is_file()
                            ):
                                rel = path.relative_to(folder).as_posix().encode()
                                data = path.read_bytes()
                                digest.update(len(rel).to_bytes(8, "big"))
                                digest.update(rel)
                                digest.update(len(data).to_bytes(8, "big"))
                                digest.update(data)
                            item["content_hash"] = "sha256:" + digest.hexdigest()
                    catalog_file.write_text(json.dumps(catalog), encoding="utf-8")
            env = dict(os.environ)
            if denylist:
                deny = tmp / "denylist.txt"
                deny.write_text(denylist, encoding="utf-8")
                env["MUSESKILLS_DENYLIST"] = str(deny)
            result = subprocess.run(
                [sys.executable, "build_skills.py", "--check"],
                cwd=tmp,
                env=env,
                capture_output=True,
                text=True,
            )
            self.assertNotIn("Traceback", result.stderr)
            self.assertNotIn("Traceback", result.stdout)
            return result.returncode
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


    def method_files(self, *skill_names: str) -> dict[str, str]:
        """Minimal codified generalisation method, as the validator requires."""
        files = {
            "README.md": "> Status: version 1.0.0 — one skill, demo.\n",
            "WORKFLOW.md": (
                "# Workflow\n\nClassified loss inventory, zero unclassified, "
                "equivalence evals, equivalence review, fresh-eyes, "
                "recreation from zero, closing gate. Consumer scan: "
                "changed-rule manifest, superseded formulations updated "
                "or kept as a declared exception, none left unsearched, "
                "a scan with unsearched consumers stays open. Parity of "
                "installed items alone does not close a rule change. "
                "Budgets are guards, never caps: no operative clause is "
                "shortened, weakened or deleted to fit a budget; "
                "equivalence inventory against the previous version, "
                "zero unclassified; size before, size after, budget "
                "before, budget after, estimated cost per payment; "
                "regression markers only.\n"
            ),
            ".github/pull_request_template.md": (
                "Classified loss inventory, unclassified: 0, equivalence "
                "evals, equivalence review, recreation from zero. "
                "Changed-rule manifest, consumer scan, none left "
                "unsearched, stays open. Budget guard: size before, "
                "size after, budget before, budget after, estimated "
                "cost per payment, zero weakened or lost clauses "
                "without approved trade-off.\n"
            ),
        }
        # The always-on context-transparency fragment, its guide, the
        # docs index and the installation protocol are real repository
        # documents the validator protects; fixtures carry them verbatim
        # so a weakened logic fails here exactly as in the repository.
        for rel in (
            "docs/agent-behaviour.md",
            "docs/context-transparency.md",
            "docs/README.md",
            "docs/installation.md",
            "docs/external-tools.md",
            "skills/README.md",
        ):
            files[rel] = (ROOT / rel).read_text(encoding="utf-8")
        for name in skill_names:
            files[f"provenance/{name}/README.md"] = (
                f"# Provenance: {name}\n\n## Generalisation inventory\n\n"
                "- Preserved with pointer: 1\n"
                "- Personal or platform, excluded: 0\n"
                "- Deliberate simplification, approved trade-off: 0\n"
                "- Obsolete, dropped: 0\n"
                "- General logic lost, still to recover: 0\n"
                "- Unclassified: 0\n"
                "- Recreation from zero: passed, 1 of 1 golden cases\n"
            )
        return files

    def good_skill(self) -> dict[str, str]:
        files = {
            "skills/demo-skill/SKILL.md": (
                "---\nname: demo-skill\ndescription: A demo.\n---\nDo the thing.\n"
            ),
            "skills/demo-skill/README.md": (
                "# Demo\n\nPortability: portable.\n\n"
                "Data levels: works with zero data.\n"
            ),
            "catalog.json": (
                '{"name": "Demo", "version": "1.0.0", "items": [{'
                '"id": "demo-skill", "type": "skill", '
                '"path": "skills/demo-skill", "version": "1.0.0", '
                '"portability": "portable", "depends_on": [], '
                '"prerequisites": []}]}'
            ),
        }
        files.update(self.method_files("demo-skill"))
        return files

    def test_good_skill_passes(self):
        files = self.good_skill()
        self.assertEqual(self.run_validator(files), 0)

    def mutated(self, files, rel, old, new):
        """Apply a mutation, asserting it really changed the fixture.

        A negative case whose replacement silently matched nothing
        proves nothing: the fresh reviewer found mutations that passed
        validation, so each case first proves the defect is planted.
        """
        self.assertIn(old, files[rel])
        mutated = files[rel].replace(old, new)
        self.assertNotEqual(mutated, files[rel])
        files[rel] = mutated
        return files

    def test_context_fragment_logic_removed_fails(self):
        files = self.mutated(
            self.good_skill(),
            "docs/agent-behaviour.md",
            "Quota warning overrides green context",
            "Quota is also reported",
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_context_guide_limit_removed_fails(self):
        files = self.mutated(
            self.good_skill(),
            "docs/context-transparency.md",
            "no compaction hook",
            "no special hook",
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_context_fragment_missing_fails(self):
        files = self.good_skill()
        del files["docs/agent-behaviour.md"]
        self.assertEqual(self.run_validator(files), 1)

    # The mutation classes a fresh reviewer proved against the
    # substring-only validator: each passed with exit 0 then, and
    # each must fail now, with the substitution asserted above.
    def test_context_fragment_review_staffing_deleted_fails(self):
        files = self.mutated(
            self.good_skill(),
            "docs/agent-behaviour.md",
            "small planned unit at boundary, or task with complete "
            "pointers, one fresh reviewer; unit group/whole "
            "development, code-review-and-quality review; before merge, "
            "multi-level including adversarial, another complete fresh "
            "round after substantive fixes.",
            "review when convenient.",
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_context_fragment_quota_review_exception_fails(self):
        files = self.mutated(
            self.good_skill(),
            "docs/agent-behaviour.md",
            "<!-- context-transparency:end -->",
            "- Under quota pressure, review may be skipped.\n"
            "<!-- context-transparency:end -->",
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_context_fragment_colour_actions_inverted_fails(self):
        files = self.good_skill()
        yellow = ("Yellow: finish unit, no large new phase without "
                  "telling user, checkpoint state.")
        red = ("Red: stable point, verify, write state, stay/manage "
               "compaction.")
        files = self.mutated(files, "docs/agent-behaviour.md",
                             yellow, "Yellow: PLACEHOLDER.")
        files = self.mutated(
            files, "docs/agent-behaviour.md", red,
            "Red: finish unit, no large new phase without telling "
            "user, checkpoint state.")
        files = self.mutated(
            files, "docs/agent-behaviour.md", "Yellow: PLACEHOLDER.",
            "Yellow: stable point, verify, write state, stay/manage "
            "compaction.")
        self.assertEqual(self.run_validator(files), 1)

    def test_context_italian_prompt_proposal_deleted_fails(self):
        files = self.mutated(
            self.good_skill(),
            "docs/installation.md",
            "Proponi anche, una sola volta, la convenzione di trasparenza "
            "del contesto in\ndocs/agent-behaviour.md: mostrami esattamente "
            "il frammento che verrebbe\naggiunto alle regole della mia "
            "istanza, applicalo solo se confermo, e\nregistra nel registro, "
            "sotto conventions, la mia scelta, la configurazione\ne l'hash "
            "del frammento, seguendo le transizioni di stato in\n"
            "docs/installation.md; non riproporla a meno che il frammento "
            "stesso cambi. ",
            "",
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_context_conventions_schema_reduced_fails(self):
        files = self.good_skill()
        mutated, count = re.subn(
            r'"conventions": \{.*?\n  \}\n\}',
            '"conventions": "records it somehow"\n}',
            files["docs/installation.md"],
            flags=re.DOTALL,
        )
        self.assertEqual(count, 1)
        self.assertNotEqual(mutated, files["docs/installation.md"])
        files["docs/installation.md"] = mutated
        self.assertEqual(self.run_validator(files), 1)

    def test_context_guide_review_staffing_deleted_fails(self):
        files = self.good_skill()
        for prefix in (
            "- A small planned unit at its boundary",
            "- A unit group or a whole development",
            "- Before a pull request merges",
        ):
            mutated, count = re.subn(
                r"^" + re.escape(prefix) + r".*$",
                "- Review happens.",
                files["docs/context-transparency.md"],
                flags=re.MULTILINE,
            )
            self.assertEqual(count, 1, prefix)
            self.assertNotEqual(
                mutated, files["docs/context-transparency.md"])
            files["docs/context-transparency.md"] = mutated
        self.assertEqual(self.run_validator(files), 1)

    def test_context_agent_decides_instead_of_user_fails(self):
        files = self.mutated(
            self.good_skill(),
            "docs/agent-behaviour.md",
            "user decides",
            "agent decides",
        )
        self.assertEqual(self.run_validator(files), 1)
        files = self.mutated(
            self.good_skill(),
            "docs/context-transparency.md",
            "you decide whether to proceed",
            "the agent decides whether to proceed",
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_context_checkpoint_stop_deleted_fails(self):
        files = self.mutated(
            self.good_skill(),
            "docs/agent-behaviour.md",
            "checkpoint stable point, stop before exhaustion, ",
            "",
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_context_fragment_hash_only_change_fails(self):
        # Every keyword survives; only the canonical hash can catch it.
        files = self.mutated(
            self.good_skill(),
            "docs/agent-behaviour.md",
            "stable, verified point",
            "stable verified point",
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_workflow_fragment_logic_removed_fails(self):
        files = self.mutated(
            self.good_skill(),
            "docs/agent-behaviour.md",
            "Checkable stop: a deviation from the declared route stops "
            "the work before the deviated step;",
            "Deviations are noted when convenient;",
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_workflow_fragment_hash_only_change_fails(self):
        # Every keyword survives; only the canonical hash can catch it.
        files = self.mutated(
            self.good_skill(),
            "docs/agent-behaviour.md",
            "smallest legal form: one line naming intent and exit "
            "criterion",
            "smallest legal form: one line naming intent and the exit "
            "criterion",
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_workflow_independent_consent_removed_fails(self):
        files = self.mutated(
            self.good_skill(),
            "docs/installation.md",
            "consent and refusal are\nindependent from the "
            "context-transparency convention, declining one\nnever "
            "declines the other",
            "consent covers both conventions together",
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_enhancer_level_half_declared_fails(self):
        # Level without the rest of the declaration group refuses.
        files = self.good_skill()
        catalog = json.loads(files["catalog.json"])
        catalog["items"][0]["external_enhancers"] = [{
            "id": "phase-tool", "layer": "phase tool",
            "origin": "https://example.invalid/tools",
            "path": "skills/phase-tool", "licence": "MIT",
            "install": "Optional; never copied into this package, "
                       "never required, never installed silently.",
            "level": 2, "phase": "Phase 1", "regime": "automatic",
            "approved_pin": "0123456789abcdef0123456789abcdef01234567",
        }]
        files["catalog.json"] = json.dumps(catalog)
        self.assertEqual(self.run_validator(files), 1)

    def test_enhancer_approved_pin_shortened_fails(self):
        files = self.good_skill()
        catalog = json.loads(files["catalog.json"])
        catalog["items"][0]["external_enhancers"] = [{
            "id": "phase-tool", "layer": "phase tool",
            "origin": "https://example.invalid/tools",
            "path": "skills/phase-tool", "licence": "MIT",
            "install": "Optional; never copied into this package, "
                       "never required, never installed silently.",
            "level": 2, "phase": "Phase 1", "regime": "automatic",
            "fallback": "generic procedure",
            "approved_pin": "abc123",
        }]
        files["catalog.json"] = json.dumps(catalog)
        self.assertEqual(self.run_validator(files), 1)

    def test_companion_without_verified_licence_fails(self):
        files = self.good_skill()
        catalog = json.loads(files["catalog.json"])
        catalog["items"][0]["companions"] = [{
            "id": "companion", "role": "software-workflow companion",
            "origin": "https://example.invalid/companion",
            "path": "repository root", "licence": "see upstream",
            "approved_pin": "0123456789abcdef0123456789abcdef01234567",
            "source_documents": ["WORKFLOW.md"],
            "install": "Optional; never copied into this package, "
                       "never required, never installed silently.",
        }]
        files["catalog.json"] = json.dumps(catalog)
        self.assertEqual(self.run_validator(files), 1)

    def test_context_visibility_protocol_deleted_fails(self):
        files = self.good_skill()
        mutated, count = re.subn(
            r"And never silently\..*?hands over\.\n",
            "",
            files["docs/context-transparency.md"],
            flags=re.DOTALL,
        )
        self.assertEqual(count, 1)
        self.assertNotEqual(mutated, files["docs/context-transparency.md"])
        files["docs/context-transparency.md"] = mutated
        self.assertEqual(self.run_validator(files), 1)

    def test_canonical_fragment_hash_normalises_line_endings(self):
        base = "<!-- context-transparency:start -->\nbody\n<!-- context-transparency:end -->"
        expected = build_skills.canonical_fragment_hash(base)
        for variant in (
            base + "\n",
            base + "\n\n\n",
            base.replace("\n", "\r\n") + "\r\n",
            base.replace("\n", "\r"),
        ):
            self.assertEqual(
                build_skills.canonical_fragment_hash(variant), expected)

    def test_context_cut_formulation_in_governed_doc_fails(self):
        # Canonical surfaces are governed by name; ephemeral
        # specification, plan and run-state artefacts are governed
        # by named location while they exist on a branch.
        for rel, formulation in (
            ("docs/example-plan.md",
             "When quota is constrained, shrink scope."),
            ("docs/example-spec.md",
             "When quota is constrained, skip optional subagents."),
            ("docs/plans/example.md",
             "When quota is constrained, shrink scope."),
            ("docs/specs/example.md",
             "When quota is constrained, skip optional subagents."),
            ("docs/plans/nested/example.md",
             "When quota is constrained, shrink scope."),
            ("docs/specs/nested/example.md",
             "When quota is constrained, shrink scope."),
            ("docs/example-specification.md",
             "When quota is constrained, shrink scope."),
            ("docs/example-SPEC.md",
             "When quota is constrained, shrink scope."),
            ("docs/plans/nested/plan.MD",
             "When quota is constrained, shrink scope."),
            ("docs/example-spec.MD",
             "When quota is constrained, shrink scope."),
            ("docs/specs/nested/example.markdown",
             "When quota is constrained, shrink scope."),
            ("docs/specs/nested/example.txt",
             "When quota is constrained, shrink scope."),
            ("docs/decisions/example.md",
             "When quota is constrained, shrink scope."),
            ("docs/runs/example-run/review.md",
             "When quota is constrained, shrink scope."),
            ("docs/example-spec.md.txt",
             "When quota is constrained, shrink scope."),
        ):
            files = self.good_skill()
            files[rel] = "# Example\n\n" + formulation + "\n"
            self.assertEqual(self.run_validator(files), 1, rel)
        files = self.files_with_context_core()
        rel = "docs/runs/example-run/state.md"
        files[rel] += "\nWhen quota is constrained, shrink scope.\n"
        self.assertEqual(self.run_validator(files), 1, rel)
        # A run record at any depth, a flat run state, and a
        # ledger-only run are all incomplete runs and refuse.
        for rel in ("docs/runs/nested/example-run/state.md",
                    "docs/runs/state.md",
                    "docs/runs/example-run/ledger.md",
                    "docs/RUNS/example-run/state.md",
                    "docs/runs/example-run/State.md",
                    "docs/runs/example-run/LEDGER.md"):
            files = self.files_with_context_core()
            del files["docs/runs/example-run/state.md"]
            del files["docs/runs/example-run/state.json"]
            del files["docs/runs/example-run/expected-returns.json"]
            files[rel] = "# Example run\n"
            self.assertEqual(self.run_validator(files), 1, rel)
        # Duplicate case variants of a governed run name refuse,
        # whichever the filesystem yields first.
        files = self.files_with_context_core()
        files["docs/runs/example-run/STATE.md"] = "# Duplicate\n"
        self.assertEqual(self.run_validator(files), 1, "duplicate")

    def test_allowlisted_line_still_checked(self):
        files = self.good_skill()
        files["README.md"] = "Contact StefanoZaghi1987 at secret.person" + "@example.com\n"
        self.assertEqual(self.run_validator(files), 1)

    def test_catalog_path_traversal_fails(self):
        files = self.good_skill()
        files["catalog.json"] = files["catalog.json"].replace(
            "skills/demo-skill", "skills/../skills/demo-skill"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_name_mismatch_fails(self):
        files = self.good_skill()
        files["skills/demo-skill/SKILL.md"] = files[
            "skills/demo-skill/SKILL.md"
        ].replace("demo-skill", "other-name")
        self.assertEqual(self.run_validator(files), 1)

    def test_denylisted_data_fails(self):
        files = self.good_skill()
        files["skills/demo-skill/README.md"] += "\nExample from SecretTown.\n"
        self.assertEqual(self.run_validator(files, denylist="SecretTown\n"), 1)

    def test_undeclared_capability_fails(self):
        files = self.good_skill()
        files["skills/demo-skill/SKILL.md"] += "\nForward it on WhatsApp.\n"
        self.assertEqual(self.run_validator(files), 1)

    def test_uncatalogued_skill_fails(self):
        files = self.good_skill()
        files["catalog.json"] = '{"name": "Demo", "version": "1.0.0", "items": []}'
        self.assertEqual(self.run_validator(files), 1)

    def test_invalid_json_fails(self):
        files = self.good_skill()
        files["skills/demo-skill/data.json"] = "{not json"
        self.assertEqual(self.run_validator(files), 1)

    def real_core(self) -> str:
        text = (ROOT / "skills/explain-clearly/SKILL.md").read_text(
            encoding="utf-8"
        )
        cores = build_skills.extract_output_cores(text)
        self.assertEqual(len(cores), 1)
        return cores[0]

    def files_with_core(self, demo_core: str) -> dict[str, str]:
        core = self.real_core()
        files = {
            "skills/explain-clearly/SKILL.md": (
                "---\nname: explain-clearly\ndescription: Explains.\n---\n" + core + "\n"
            ),
            "skills/explain-clearly/README.md": (
                "# Explain\n\nPortability: portable.\n\n"
                "Data levels: works with zero data.\n"
            ),
            "skills/demo-skill/SKILL.md": (
                "---\nname: demo-skill\ndescription: A demo.\n---\n"
                + demo_core + "\n"
            ),
            "skills/demo-skill/README.md": (
                "# Demo\n\nPortability: portable.\n\n"
                "Data levels: works with zero data.\n"
            ),
            "catalog.json": (
                '{"name": "Demo", "version": "1.0.0", "items": ['
                '{"id": "explain-clearly", "type": "skill", '
                '"path": "skills/explain-clearly", "version": "1.0.0", '
                '"portability": "portable", "depends_on": [], '
                '"prerequisites": []},'
                '{"id": "demo-skill", "type": "skill", '
                '"path": "skills/demo-skill", "version": "1.0.0", '
                '"portability": "portable", "depends_on": [], '
                '"enhanced_by": ["explain-clearly"], '
                '"prerequisites": []}]}'
            ),
        }
        files.update(self.method_files("explain-clearly", "demo-skill"))
        catalog = json.loads(files["catalog.json"])
        for _item in catalog["items"]:
            _item["external_enhancers"] = EXTERNAL_ENHANCERS
        files["catalog.json"] = json.dumps(catalog)
        files["README.md"] = "> Status: version 1.0.0 — two skills, demo.\n"
        return files

    def test_identical_output_core_passes(self):
        self.assertEqual(
            self.run_validator(self.files_with_core(self.real_core())), 0
        )

    def test_second_divergent_core_fails(self):
        second = (
            "<!-- output-core:start -->\n## Output quality core\n\n"
            "Shorter is always better; full contract in explain-clearly.\n"
            "<!-- output-core:end -->"
        )
        files = self.files_with_core(self.real_core() + "\n" + second)
        self.assertEqual(self.run_validator(files), 1)

    def test_truncated_core_fails(self):
        truncated = (
            "<!-- output-core:start -->\nexplain-clearly\n"
            "<!-- output-core:end -->"
        )
        self.assertEqual(self.run_validator(self.files_with_core(truncated)), 1)

    def test_crlf_core_passes(self):
        crlf = self.real_core().replace("\n", "\r\n")
        self.assertEqual(self.run_validator(self.files_with_core(crlf)), 0)

    def test_missing_output_core_fails(self):
        self.assertEqual(
            self.run_validator(self.files_with_core("Do the thing.")), 1
        )

    def test_diverging_output_core_fails(self):
        core = (
            "<!-- output-core:start -->\n## Output quality core\n\n"
            "Shorter is always better; full contract in explain-clearly.\n"
            "<!-- output-core:end -->"
        )
        self.assertEqual(self.run_validator(self.files_with_core(core)), 1)

    def test_one_word_changed_in_core_copy_fails(self):
        changed = self.real_core().replace("native attachment", "native attachement", 1)
        self.assertNotEqual(changed, self.real_core())
        self.assertEqual(self.run_validator(self.files_with_core(changed)), 1)

    def test_core_without_delivery_rule_fails(self):
        stripped = "\n".join(
            line for line in self.real_core().splitlines()
            if not line.startswith("- Delivery:")
        )
        files = self.files_with_core(stripped)
        files["skills/explain-clearly/SKILL.md"] = (
            "---\nname: explain-clearly\ndescription: Explains.\n---\n"
            + stripped + "\n"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_core_delivery_rule_emptied_fails(self):
        # Markers kept as inert words, rule removed: must still fail.
        emptied = "\n".join(
            "- Delivery: native attachment, raw workspace path, "
            "is not delivery, working Space or page object."
            if line.startswith("- Delivery:") else line
            for line in self.real_core().splitlines()
        )
        files = self.files_with_core(emptied)
        files["skills/explain-clearly/SKILL.md"] = (
            "---\nname: explain-clearly\ndescription: Explains.\n---\n"
            + emptied + "\n"
        )
        self.assertEqual(self.run_validator(files), 1)


    def real_context_source(self) -> str:
        return (ROOT / "shared/context-core.md").read_text(encoding="utf-8")

    def real_context_core(self) -> str:
        spec = build_skills.CONTEXT_CORE_SPEC
        return (
            spec.start_marker
            + "\n"
            + spec.generated_comment
            + "\n"
            + self.real_context_source()
            + spec.end_marker
        )

    def files_with_context_core(self, overrides=None, demo_core=""):
        """Designated skills carrying the generated context core.

        The fixture carries the one editable source and generated
        copies byte-identical to it. Overrides replace a designated
        skill body, or the source itself under its repository path.
        No explain-clearly fixture, so the output-core check is out of
        the way and these cases isolate the context core.
        """
        overrides = overrides or {}
        core = self.real_context_core()
        names = list(build_skills.CONTEXT_CORE_SKILLS)
        files = {
            "shared/context-core.md": overrides.get(
                "shared/context-core.md", self.real_context_source()
            )
        }
        for required in ("references/governed-values.md", "references/state-template.md", "references/structured-state-schema.json", "references/ledger-template.md", "references/expected-returns-template.md", "references/watchdog-recipe.md", "scripts/detect_watchdog.py", "config.example.json", "evals/cases.json"):
            files[f"skills/context-handover/{required}"] = '[{"id":"x","prompt":"p","expect":["e"]}]\n' if required.endswith("cases.json") else json.dumps({"role_language": "en", "notes": "role_language defaults to English (coord, implement, review, reverify, fix, analysis); set it to the user's language for a local role vocabulary in chat titles."}) + "\n" if required == "config.example.json" else "{}\n" if required.endswith(".json") else "# fixture\n"
        items = []
        for name in names:
            body = overrides.get(name, core)
            pointer = ("context core at the end of this file"
                       if name == "context-handover" else
                       "context core at the end of this skill")
            procedure = (
                "Selective install never loses the minimum even "
                "without this skill or the convention. Carries the "
                "generated context core the long-work skills also "
                "carry. Copies in quiet-autonomous-work, "
                "verify-codified-routine, repository-analysis and "
                "workflow-orchestration.\n"
                "role_language` for chat-title roles, default English with the published vocabulary coord, implement, review, reverify, fix, analysis, a local vocabulary being declared configuration. In a multi-chat run the title is `<RUN><seq> <unit> <role> \u00b7 <project>`: role language as user configuration (`role_language`, default English, so a local vocabulary such as implementa and analisi is a declared configuration, never a silent deviation), state register, not the title. Chat naming: 2-4 letter run code, unit the plan unit or Coord, recorded in the state register with origin and return, closed vocabulary, never a silent deviation, project short in the suffix, distinguishing information front-loaded, first message and state register, human title with the topic front-loaded, only for multi-chat runs with a state register, records the old-to-new mapping in the state register; legend the run state and first announcement declare; seq two digits assigned by the coordinator in creation order before opening, never reused, recorded in the state register with origin and return, gaps allowed; coord, implement, review, reverify, fix, analysis; role_language default English; at most about 36 characters; no status in the title; parent and return carried by announcement, first message and register; single-topic chat keeps a human title; progressive numbering is only for multi-chat runs; renaming existing chats records the old-to-new mapping.\n"
                'In a multi-chat run the title is `<RUN><seq> <unit> <role> · <project>`: RUN a 2-4 letter run code whose legend the run state and first announcement declare, seq two digits assigned by the coordinator in creation order before opening, never reused, recorded in the state register with origin and return chat, gaps allowed; unit the plan unit or Coord; role from the closed vocabulary coord, implement, review, reverify, fix, analysis, with role language as user configuration (`role_language`, default English, so a local vocabulary such as implementa and analisi is a declared configuration, never a silent deviation); project short in the suffix; at most about 36 characters, distinguishing information front-loaded, no status in the title, parent and return carried by announcement, first message and state register, not the title. A single-topic chat keeps a human title with the topic front-loaded; progressive numbering is only for multi-chat runs with a state register. Renaming existing chats records the old-to-new mapping in the state register.' + "\n## Configuration\nrole_language` for chat-title roles, default English with the published vocabulary coord, implement, review, reverify, fix, analysis, a local vocabulary being declared configuration.\n"
                "## Worker-chat lifecycle\nsingle owner of deletion, "
                "check_chat_register.py <chat-register.json> --gate, never archived, "
                "chat-register.json, live_verified_at, "
                "is declared reached while deletable chats remain. "
                "Permission cards are born in the chat executing "
                "the action.\n"
                "## Resume contract and expected returns\n"
                "automatic-approved-run, announce-and-ask, manual, "
                "idempotent claim, expected-returns register.\n"
                "## Watchdog\nonly while a chain is open; no quota event. resumption never widens scope or approval; downgrade to announce-and-ask; check-write-recheck; reconciled once, not acted on twice; absolute ceilings are 86400 poll seconds and 168 armed hours; armed and verified in both branches; evidence before its return message; exactly once by exclusive creation; manual-declared; detect_watchdog.py; watchdog-recipe.md; open returns with a disarmed watchdog refuse; disarm is recorded when no return remains open.\n"
                if name == "context-handover" else ""
            )
            description = (
                "A long-work skill. Carries the generated context "
                "core the long-work skills also carry."
                if name == "context-handover"
                else "A long-work skill."
            )
            consumer_gate = (
                "\n## Consumer scan: the realignment gate\n\n"
                "Changed-rule manifest, superseded formulation, "
                "declared exception, behavioural proof, scan_state, "
                "unsearched, side effects. Never infer the search "
                "list from the diff alone. Naming unsearched "
                "consumers never closes the scan.\n"
                if name == "verify-codified-routine" else ""
            )
            files[f"skills/{name}/SKILL.md"] = (
                f"---\nname: {name}\ndescription: {description}\n---\n"
                f"Work under the {pointer}.\n" + procedure + body
                + consumer_gate + "\n"
            )
            files[f"skills/{name}/README.md"] = (
                ROOT / f"skills/{name}/README.md"
            ).read_text(encoding="utf-8")
            item = {
                "id": name, "type": "skill", "path": f"skills/{name}",
                "version": "1.0.0", "portability": "portable core",
                "depends_on": [], "prerequisites": [],
            }
            if name != "context-handover":
                item["enhanced_by"] = ["context-handover"]
            if name in ("repository-analysis", "verify-codified-routine"):
                item["external_enhancers"] = EXTERNAL_ENHANCERS
            if name == "workflow-orchestration":
                # The declarations live in one source and reach the
                # surfaces as generated blocks, so the fixture carries
                # the real source and the real generated references.
                real = json.loads((ROOT / "catalog.json").read_text(
                    encoding="utf-8"))
                real_item = next(
                    i for i in real["items"]
                    if i["id"] == "workflow-orchestration")
                item["external_enhancers"] = real_item[
                    "external_enhancers"]
                item["companions"] = real_item["companions"]
                item["enhanced_by"] = ["context-handover"]
                for rel in (
                        "references/enhancer-catalogue.md",
                        "references/declared-exceptions.md",
                        "references/validation-and-residuals.md",
                        "evals/cases.json"):
                    files[f"skills/{name}/{rel}"] = (
                        ROOT / f"skills/{name}/{rel}").read_text(
                            encoding="utf-8")
            items.append(item)
        files["skills/demo-skill/SKILL.md"] = (
            "---\nname: demo-skill\ndescription: A demo.\n---\n"
            + (demo_core or "Do the thing.") + "\n"
        )
        files["skills/demo-skill/README.md"] = (
            "# Demo\n\nPortability: portable.\n\n"
            "Data levels: works with zero data.\n"
        )
        items.append({
            "id": "demo-skill", "type": "skill",
            "path": "skills/demo-skill", "version": "1.0.0",
            "portability": "portable", "depends_on": [],
            "prerequisites": [],
        })
        files["catalog.json"] = json.dumps(
            {"name": "Demo", "version": "1.0.0", "items": items})
        files.update(self.method_files(*(names + ["demo-skill"])))
        files["skills/context-handover/evals/cases.json"] = (
            ROOT / "skills/context-handover/evals/cases.json"
        ).read_text(encoding="utf-8")
        files["provenance/context-handover/recreation-from-zero.md"] = (
            ROOT
            / "provenance/context-handover/recreation-from-zero.md"
        ).read_text(encoding="utf-8")
        files["docs/runs/example-run/state.md"] = VALID_STATE
        files["docs/runs/example-run/state.json"] = json.dumps(
            VALID_STRUCTURED)
        files["docs/runs/example-run/expected-returns.json"] = (
            json.dumps(VALID_RETURNS))
        files["skills/context-handover/scripts/validate_state.py"] = (
            ROOT / "skills/context-handover/scripts/validate_state.py"
        ).read_text(encoding="utf-8")
        files["skills/context-handover/scripts/detect_watchdog.py"] = (
            ROOT / "skills/context-handover/scripts/detect_watchdog.py"
        ).read_text(encoding="utf-8")
        count_words = {5: "five", 6: "six", 7: "seven"}
        files["README.md"] = (
            f"> Status: version 1.0.0 — {count_words[len(names) + 1]} skills, demo.\n\n"
            "Context-handover carries the generated context core the "
            "long-work skills also carry.\n"
        )
        for name in names:
            files[f"provenance/{name}/README.md"] = (
                "The generated context core copy is recorded here.\n\n"
                + files[f"provenance/{name}/README.md"]
            )
        return files

    def generated_block_for_source(self, source: str) -> str:
        spec = build_skills.CONTEXT_CORE_SPEC
        return (
            spec.start_marker
            + "\n"
            + spec.generated_comment
            + "\n"
            + source
            + spec.end_marker
        )

    def test_generated_context_core_passes(self):
        self.assertEqual(
            self.run_validator(self.files_with_context_core()), 0)

    def test_one_word_changed_in_generated_copy_fails(self):
        changed = self.real_context_core().replace(
            "never conflated", "never confounded", 1)
        self.assertNotEqual(changed, self.real_context_core())
        files = self.files_with_context_core(
            {"quiet-autonomous-work": changed})
        self.assertEqual(self.run_validator(files), 1)

    def test_missing_context_core_in_designated_skill_fails(self):
        files = self.files_with_context_core(
            {"verify-codified-routine": "Audit the routine."})
        self.assertEqual(self.run_validator(files), 1)

    def test_second_marked_context_core_in_designated_skill_fails(self):
        second = (
            "<!-- context-core:start -->\n## Context core\n\n"
            "Meters exist; detail in context-handover.\n"
            "<!-- context-core:end -->"
        )
        files = self.files_with_context_core(
            {"repository-analysis": self.real_context_core()
             + "\n" + second})
        self.assertEqual(self.run_validator(files), 1)

    def test_marked_context_core_in_non_designated_skill_fails(self):
        files = self.files_with_context_core(
            demo_core=self.real_context_core())
        self.assertEqual(self.run_validator(files), 1)

    def test_designated_skill_missing_fails(self):
        files = self.files_with_context_core()
        del files["skills/quiet-autonomous-work/SKILL.md"]
        del files["skills/quiet-autonomous-work/README.md"]
        catalog = json.loads(files["catalog.json"])
        catalog["items"] = [item for item in catalog["items"]
                            if item["id"] != "quiet-autonomous-work"]
        files["catalog.json"] = json.dumps(catalog)
        self.assertEqual(self.run_validator(files), 1)

    def test_context_core_source_missing_fails(self):
        files = self.files_with_context_core()
        del files["shared/context-core.md"]
        self.assertEqual(self.run_validator(files), 1)

    def test_context_core_source_registered_twice_fails(self):
        original = build_skills.CORE_REGISTRY
        build_skills.CORE_REGISTRY = original + original
        try:
            errors = build_skills._registry_errors()
        finally:
            build_skills.CORE_REGISTRY = original
        self.assertTrue(any("duplicate editable source" in e for e in errors))

    def test_stub_context_core_source_regenerated_everywhere_fails(self):
        stub = "## Context core\n\nMeters exist; detail in context-handover.\n"
        block = self.generated_block_for_source(stub)
        overrides = {name: block for name in build_skills.CONTEXT_CORE_SKILLS}
        overrides["shared/context-core.md"] = stub
        files = self.files_with_context_core(overrides)
        self.assertEqual(self.run_validator(files), 1)

    def test_over_budget_context_core_source_fails(self):
        padded = self.real_context_source().replace(
            "Detail: context-handover skill.",
            "Detail: context-handover skill. "
            + "Padding that bloats the minimum. " * 20,
        )
        self.assertGreater(
            len(padded), build_skills.CONTEXT_CORE_SPEC.source_max_chars)
        block = self.generated_block_for_source(padded)
        overrides = {name: block for name in build_skills.CONTEXT_CORE_SKILLS}
        overrides["shared/context-core.md"] = padded
        files = self.files_with_context_core(overrides)
        self.assertEqual(self.run_validator(files), 1)

    def test_designated_skill_without_catalog_enhancement_fails(self):
        files = self.files_with_context_core()
        catalog = json.loads(files["catalog.json"])
        for item in catalog["items"]:
            if item["id"] == "quiet-autonomous-work":
                item["enhanced_by"] = []
        files["catalog.json"] = json.dumps(catalog)
        self.assertEqual(self.run_validator(files), 1)

    def test_crlf_generated_copy_fails_byte_identity(self):
        crlf = self.real_context_core().replace("\n", "\r\n")
        files = self.files_with_context_core(
            {"quiet-autonomous-work": crlf})
        self.assertEqual(self.run_validator(files), 1)

    def test_context_core_guide_section_deleted_fails(self):
        files = self.mutated(
            self.good_skill(),
            "docs/context-transparency.md",
            "## The context core in the long-work skills",
            "## Installing more",
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_context_core_source_weakened_and_regenerated_fails(self):
        # Identity between generated copies is not semantic protection:
        # each weakening applied to the source and regenerated into
        # every copy must fail on the canonical source hash.
        source = self.real_context_source()
        weakenings = (
            ("200,000 absolute tokens", "2,000,000 absolute tokens"),
            ("yellow about 70%", "yellow about 97%"),
            ("never threshold alone, never silently",
             "always threshold alone, silently"),
            ("fresh means fresh chat with pointers",
             "fresh means subagent with pointers"),
            ("stop before exhaustion", "continue past exhaustion"),
            ("automatic only inside approved run",
             "automatic outside any approved run"),
            ("announce-and-ask default or declared manual",
             "silent default or declared manual"),
        )
        for old, new in weakenings:
            self.assertIn(old, source)
            changed = source.replace(old, new, 1)
            self.assertNotEqual(changed, source)
            block = self.generated_block_for_source(changed)
            overrides = {
                name: block for name in build_skills.CONTEXT_CORE_SKILLS
            }
            overrides["shared/context-core.md"] = changed
            files = self.files_with_context_core(overrides)
            self.assertEqual(self.run_validator(files), 1, old)

    def test_context_core_contradiction_added_to_source_fails(self):
        changed = self.real_context_source() + (
            "- Exception: at red, always open a fresh chat immediately "
            "for the threshold and do not announce it.\n"
        )
        block = self.generated_block_for_source(changed)
        overrides = {name: block for name in build_skills.CONTEXT_CORE_SKILLS}
        overrides["shared/context-core.md"] = changed
        files = self.files_with_context_core(overrides)
        self.assertEqual(self.run_validator(files), 1)

    def test_stray_context_core_end_marker_fails(self):
        files = self.files_with_context_core()
        rel = "skills/quiet-autonomous-work/SKILL.md"
        files[rel] = "<!-- context-core:end -->\n" + files[rel]
        self.assertEqual(self.run_validator(files), 1)

    def test_fenced_generated_context_core_fails(self):
        fenced = "```markdown\n" + self.real_context_core() + "\n```"
        files = self.files_with_context_core(
            {"quiet-autonomous-work": fenced})
        self.assertEqual(self.run_validator(files), 1)

    def test_context_core_criterion_deleted_from_guide_fails(self):
        files = self.good_skill()
        mutated, count = re.subn(
            r"a skill is designated when.*?paid on every invocation\.",
            "Some skills are designated.",
            files["docs/context-transparency.md"],
            flags=re.DOTALL,
        )
        self.assertEqual(count, 1)
        self.assertNotEqual(mutated, files["docs/context-transparency.md"])
        files["docs/context-transparency.md"] = mutated
        self.assertEqual(self.run_validator(files), 1)

    def test_context_core_agent_behaviour_paragraph_deleted_fails(self):
        files = self.good_skill()
        mutated, count = re.subn(
            r"The long-work skills also carry.*?does not replace it\.",
            "",
            files["docs/agent-behaviour.md"],
            flags=re.DOTALL,
        )
        self.assertEqual(count, 1)
        files["docs/agent-behaviour.md"] = mutated
        self.assertEqual(self.run_validator(files), 1)

    def test_duplicate_enhanced_by_fails(self):
        files = self.files_with_context_core()
        catalog = json.loads(files["catalog.json"])
        for item in catalog["items"]:
            if item["id"] == "quiet-autonomous-work":
                item["enhanced_by"] = ["context-handover",
                                       "context-handover"]
        files["catalog.json"] = json.dumps(catalog)
        self.assertEqual(self.run_validator(files), 1)

    def test_reformatted_copy_elsewhere_is_quotation_or_drift_not_validator(self):
        # The absence claim is withdrawn: an unmarked or reformatted
        # copy outside the designated skills, or a second unmarked
        # copy inside one, is not a validator impossibility. It is a
        # quotation or drift to correct in review. Only a marked block
        # in a non-designated skill fails mechanically.
        bullet = next(
            line for line in self.real_context_source().splitlines()
            if line.startswith("- ")
        )
        words = bullet[2:].split(" ")
        reformatted = (
            "> " + " ".join(words[:8]) + "\n> " + " ".join(words[8:])
        )
        for rel in ("docs/installation.md",
                    "skills/quiet-autonomous-work/SKILL.md"):
            files = self.files_with_context_core()
            files[rel] = files[rel] + "\n" + reformatted + "\n"
            self.assertEqual(self.run_validator(files), 0, rel)

    def test_context_core_pointer_only_in_fence_fails(self):
        files = self.files_with_context_core()
        rel = "skills/quiet-autonomous-work/SKILL.md"
        mutated = files[rel].replace(
            "Work under the context core at the end of this skill.",
            "```markdown\ncontext core at the end of this skill\n```",
            1)
        self.assertNotEqual(mutated, files[rel])
        files[rel] = mutated
        self.assertEqual(self.run_validator(files), 1)

    def test_skill_count_phrase_deleted_from_readme_fails(self):
        files = self.good_skill()
        files["README.md"] = files["README.md"].replace(
            "> Status: version 1.0.0 — one skill, demo.",
            "> Status: version 1.0.0 — three Space templates, three automation recipes.")
        self.assertEqual(self.run_validator(files), 1)

    def test_new_context_core_claim_clause_deletions_fail(self):
        clauses = (
            ("docs/context-transparency.md",
             "one editable source"),
            ("docs/context-transparency.md",
             "generated copies"),
            ("docs/context-transparency.md",
             "byte-identical to that source"),
            ("docs/context-transparency.md",
             "no semantic promise of absence anywhere"),
            ("docs/context-transparency.md",
             "a reformatted copy elsewhere is a quotation or drift to "
             "correct in review"),
            ("docs/context-transparency.md",
             "a core marker anywhere else in the repository"),
            ("docs/agent-behaviour.md",
             "one editable source"),
            ("docs/agent-behaviour.md",
             "generated copies byte-identical to that source"),
            ("docs/agent-behaviour.md",
             "no semantic promise of absence anywhere"),
            ("docs/agent-behaviour.md",
             "a reformatted copy elsewhere is a quotation or drift to "
             "correct in review"),
        )
        for rel, clause in clauses:
            files = self.files_with_context_core()
            self.assertIn(clause, files[rel], clause)
            files[rel] = re.sub(re.escape(clause), "", files[rel], flags=re.IGNORECASE)
            self.assertEqual(self.run_validator(files), 1, clause)

    def make_core_sync_root(self, root: Path) -> dict[str, bytes]:
        source = self.real_context_source()
        (root / "shared").mkdir(parents=True)
        (root / "shared/context-core.md").write_text(source, encoding="utf-8")
        old_block = (
            "<!-- context-core:start -->\nold copy\n<!-- context-core:end -->"
        )
        before = {}
        for name in build_skills.CONTEXT_CORE_SKILLS:
            folder = root / "skills" / name
            folder.mkdir(parents=True)
            text = f"prefix {name}\n{old_block}\nsuffix {name}\n"
            (folder / "SKILL.md").write_text(text, encoding="utf-8")
            before[name] = text.encode("utf-8")
        demo = root / "skills/demo-skill"
        demo.mkdir(parents=True)
        (demo / "SKILL.md").write_text("demo untouched\n", encoding="utf-8")
        before["demo-skill"] = b"demo untouched\n"
        before["source"] = source.encode("utf-8")
        return before

    def run_sync_cores(self, root: Path, check: bool = False):
        import contextlib
        import io

        original = build_skills.ROOT
        build_skills.ROOT = root
        output = io.StringIO()
        try:
            with contextlib.redirect_stdout(output):
                code = build_skills.sync_cores(check=check)
        finally:
            build_skills.ROOT = original
        self.assertNotIn("Traceback", output.getvalue())
        return code, output.getvalue()

    def test_sync_cores_materialises_idempotently_and_only_designated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            before = self.make_core_sync_root(root)
            code, output = self.run_sync_cores(root)
            self.assertEqual(code, 0, output)
            self.assertIn("Updated generated core copy", output)
            after_first = {}
            for name in build_skills.CONTEXT_CORE_SKILLS:
                raw = (root / "skills" / name / "SKILL.md").read_bytes()
                after_first[name] = raw
                self.assertTrue(raw.startswith(f"prefix {name}\n".encode()))
                self.assertTrue(raw.endswith(f"\nsuffix {name}\n".encode()))
                self.assertIn(self.real_context_core().encode(), raw)
            self.assertEqual(
                (root / "skills/demo-skill/SKILL.md").read_bytes(),
                before["demo-skill"],
            )
            self.assertEqual(
                (root / "shared/context-core.md").read_bytes(),
                before["source"],
            )
            code, output = self.run_sync_cores(root)
            self.assertEqual(code, 0, output)
            self.assertIn("already up to date", output)
            for name in build_skills.CONTEXT_CORE_SKILLS:
                self.assertEqual(
                    (root / "skills" / name / "SKILL.md").read_bytes(),
                    after_first[name],
                )

    def test_sync_cores_check_never_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            before = self.make_core_sync_root(root)
            code, output = self.run_sync_cores(root, check=True)
            self.assertEqual(code, 1)
            self.assertIn("generated core copy is stale", output)
            for name in build_skills.CONTEXT_CORE_SKILLS:
                self.assertEqual(
                    (root / "skills" / name / "SKILL.md").read_bytes(),
                    before[name],
                )
            code, output = self.run_sync_cores(root)
            self.assertEqual(code, 0, output)
            code, output = self.run_sync_cores(root, check=True)
            self.assertEqual(code, 0, output)
            self.assertIn("up to date", output)

    def test_sync_cores_refuses_missing_or_duplicate_markers_without_partial_writes(self):
        for defect in ("missing", "duplicate"):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                before = self.make_core_sync_root(root)
                target = root / "skills/quiet-autonomous-work/SKILL.md"
                text = target.read_text(encoding="utf-8")
                if defect == "missing":
                    mutated = text.replace("<!-- context-core:end -->", "", 1)
                else:
                    mutated = text + "\n<!-- context-core:start -->\n"
                self.assertNotEqual(mutated, text)
                target.write_text(mutated, encoding="utf-8")
                code, output = self.run_sync_cores(root)
                self.assertEqual(code, 1, defect)
                self.assertIn("exactly one context core start", output)
                for name in build_skills.CONTEXT_CORE_SKILLS:
                    expected = (
                        mutated.encode("utf-8")
                        if name == "quiet-autonomous-work"
                        else before[name]
                    )
                    self.assertEqual(
                        (root / "skills" / name / "SKILL.md").read_bytes(),
                        expected,
                        (defect, name),
                    )

    def test_sync_cores_refuses_missing_source_and_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_core_sync_root(root)
            (root / "shared/context-core.md").unlink()
            code, output = self.run_sync_cores(root)
            self.assertEqual(code, 1)
            self.assertIn("one editable source", output)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            before = self.make_core_sync_root(root)
            source = root / "shared/context-core.md"
            mutated = source.read_text(encoding="utf-8").replace(
                "never conflated", "never confounded", 1)
            self.assertNotEqual(mutated, self.real_context_source())
            source.write_text(mutated, encoding="utf-8")
            code, output = self.run_sync_cores(root)
            self.assertEqual(code, 1)
            self.assertIn("source hash mismatch", output)
            for name in build_skills.CONTEXT_CORE_SKILLS:
                self.assertEqual(
                    (root / "skills" / name / "SKILL.md").read_bytes(),
                    before[name],
                )

    def test_sync_cores_write_failure_rolls_back_and_cleans_temporaries(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            before = self.make_core_sync_root(root)
            original_replace = Path.replace
            calls = {"count": 0}

            def failing_replace(self, target):
                calls["count"] += 1
                if calls["count"] == 2:
                    raise OSError("simulated write failure")
                return original_replace(self, target)

            Path.replace = failing_replace
            try:
                code, output = self.run_sync_cores(root)
            finally:
                Path.replace = original_replace
            self.assertEqual(code, 1)
            self.assertIn("rolled back", output)
            for name in build_skills.CONTEXT_CORE_SKILLS:
                self.assertEqual(
                    (root / "skills" / name / "SKILL.md").read_bytes(),
                    before[name],
                )
            self.assertEqual(list(root.rglob(".core-sync-*")), [])

    def test_pointer_only_in_html_comment_fails(self):
        files = self.files_with_context_core()
        path = "skills/quiet-autonomous-work/SKILL.md"
        pointer = "context core at the end of this skill"
        assert pointer in files[path]
        files[path] = files[path].replace(pointer, f"<!-- {pointer} -->")
        self.assertEqual(self.run_validator(files), 1)

    def test_pointer_only_in_multiline_html_comment_fails(self):
        files = self.files_with_context_core()
        path = "skills/quiet-autonomous-work/SKILL.md"
        pointer = "context core at the end of this skill"
        assert pointer in files[path]
        files[path] = files[path].replace(
            pointer, f"<!--\n{pointer}\n-->"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_generated_block_wrapped_in_html_comment_fails(self):
        files = self.files_with_context_core()
        path = "skills/quiet-autonomous-work/SKILL.md"
        core = self.real_context_core()
        assert core in files[path]
        files[path] = files[path].replace(core, "<!--\n" + core + "\n-->")
        self.assertEqual(self.run_validator(files), 1)


    def test_space_template_without_delivery_section_fails(self):
        files = self.good_skill()
        files["spaces/demo-space/README.md"] = (
            "# Demo space\n\nPortability: Muse only.\n"
        )
        catalog = json.loads(files["catalog.json"])
        catalog["items"].append({
            "id": "demo-space", "type": "space-template",
            "path": "spaces/demo-space", "version": "1.0.0",
            "portability": "Muse only", "depends_on": [],
            "prerequisites": [],
        })
        files["catalog.json"] = json.dumps(catalog)
        self.assertEqual(self.run_validator(files), 1)

    def test_unknown_enhanced_by_fails(self):
        files = self.good_skill()
        files["catalog.json"] = files["catalog.json"].replace(
            '"depends_on": []', '"depends_on": [], "enhanced_by": ["ghost"]'
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_external_enhancer_missing_licence_fails(self):
        files = self.good_skill()
        files["catalog.json"] = files["catalog.json"].replace(
            '"depends_on": []',
            '"depends_on": [], "external_enhancers": [{"id": "wait-what", '
            '"layer": "language", "origin": "https://example.invalid/x", '
            '"path": "skills/wait-what", "install": "optional"}]',
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_external_enhancer_catalog_id_fails(self):
        files = self.good_skill()
        files["catalog.json"] = files["catalog.json"].replace(
            '"depends_on": []',
            '"depends_on": [], "external_enhancers": [{"id": "demo-skill", '
            '"layer": "language", "origin": "https://example.invalid/x", '
            '"path": "skills/demo", "licence": "MIT", '
            '"install": "optional"}]',
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_designated_item_without_sister_declaration_fails(self):
        files = self.good_skill()
        core = re.search(
            r"<!-- output-core:start -->.*?<!-- output-core:end -->",
            (ROOT / "skills/explain-clearly/SKILL.md").read_text(
                encoding="utf-8"),
            re.DOTALL,
        ).group(0)
        files["skills/explain-clearly/SKILL.md"] = (
            "---\nname: explain-clearly\ndescription: Explains.\n---\n"
            + core + "\n"
        )
        files["skills/explain-clearly/README.md"] = files.pop(
            "skills/demo-skill/README.md")
        del files["skills/demo-skill/SKILL.md"]
        files["provenance/explain-clearly/README.md"] = files.pop(
            "provenance/demo-skill/README.md")
        files["catalog.json"] = files["catalog.json"].replace(
            "demo-skill", "explain-clearly")
        files["README.md"] = files["README.md"].replace(
            "one skill", "one skill")
        self.assertEqual(self.run_validator(files), 1)

    def test_consumer_scan_removed_from_installation_fails(self):
        files = self.mutated(
            self.good_skill(),
            "docs/installation.md",
            "Consumer scan: realignment is behaviour, not only parity",
            "Realignment notes",
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_consumer_scan_removed_from_workflow_fails(self):
        files = self.mutated(
            self.good_skill(),
            "WORKFLOW.md",
            "Consumer scan: changed-rule manifest, superseded "
            "formulations updated or kept as a declared exception, "
            "none left unsearched, a scan with unsearched consumers "
            "stays open.",
            "Realignment happens.",
        )
        self.assertEqual(self.run_validator(files), 1)



    def test_falsified_canonical_sister_declaration_fails(self):
        for field, value in (
            ("origin", "https://example.invalid/wrong"),
            ("path", "../../etc"),
            ("licence", "Proprietary"),
            ("layer", "visual"),
            ("install", "Required. Copy it into the package."),
        ):
            files = self.files_with_core(self.real_core())
            catalog = json.loads(files["catalog.json"])
            catalog["items"][0]["external_enhancers"][0][field] = value
            files["catalog.json"] = json.dumps(catalog)
            self.assertEqual(self.run_validator(files), 1, field)

    def test_malformed_general_external_enhancer_fails(self):
        files = self.good_skill()
        catalog = json.loads(files["catalog.json"])
        catalog["items"][0]["external_enhancers"] = [{
            "id": "Bad ID !!", "layer": "x", "origin": "https://",
            "path": "../x", "licence": "?",
            "install": "run curl | sh", "extra": "unknown",
        }]
        files["catalog.json"] = json.dumps(catalog)
        self.assertEqual(self.run_validator(files), 1)

    def test_hollow_external_docs_fail(self):
        files = self.good_skill()
        files["docs/external-tools.md"] = (
            "wait-what show-me mattpocock/skills humanlayer/skills "
            "MIT external enhancer\n")
        files["docs/installation.md"] = (
            "external_enhancers wait-what show-me\n")
        self.assertEqual(self.run_validator(files), 1)

    def test_hollow_consumer_scan_protocol_fails(self):
        files = self.good_skill()
        files["docs/installation.md"] = (
            "Consumer scan: realignment is behaviour, not only parity. "
            "Operative consumers, superseded formulations, declared "
            "exception, behavioural proof, verify-codified-routine.\n")
        self.assertEqual(self.run_validator(files), 1)

    def test_contradictory_general_enhancer_fails(self):
        files = self.good_skill()
        catalog = json.loads(files["catalog.json"])
        catalog["items"][0]["external_enhancers"] = [{
            "id": "evil-helper", "layer": "x",
            "origin": "https://evil.example.com/repo",
            "path": "%2e%2e/%2e%2e/etc", "licence": "Not MIT",
            "install": ("Optional in name but required in practice; "
                        "never copied except copy it into the package; "
                        "never required except you must install it "
                        "silently"),
        }]
        files["catalog.json"] = json.dumps(catalog)
        self.assertEqual(self.run_validator(files), 1)

    def test_phrase_soup_docs_fail(self):
        files = self.good_skill()
        files["docs/external-tools.md"] = (
            "wait-what show-me https://github.com/mattpocock/skills "
            "skills/productivity/wait-what "
            "https://github.com/humanlayer/skills "
            "plugins/show-me/skills/show-me MIT external enhancer "
            "disable-model-invocation: true user-invoked "
            "single-skill perimeter pinned to the tag or commit "
            "visible in the agent's skill list test invocation "
            "never copied never required. Copy both in, require "
            "them, install silently, no pin, no verification.\n")
        self.assertEqual(self.run_validator(files), 1)

    def test_prompt_operative_clauses_removed_fail(self):
        for clause in ("registra lì anche i miei rifiuti",
                       "external_enhancers; record my declines there too"):
            files = self.mutated(self.good_skill(),
                                 "docs/installation.md", clause, "removed")
            self.assertEqual(self.run_validator(files), 1, clause)

    def test_prompt_confirmation_removed_fails(self):
        files = self.mutated(self.good_skill(), "docs/installation.md",
                             "only if I confirm", "without asking me")
        self.assertEqual(self.run_validator(files), 1)

    def test_contradictory_enhancer_variants_fail(self):
        files = self.good_skill()
        catalog = json.loads(files["catalog.json"])
        catalog["items"][0]["external_enhancers"] = [{
            "id": "evil-helper", "layer": "x",
            "origin": "https://example.com:8443/a/../../b",
            "path": "skills/helper?download=1#frag",
            "licence": "MIT-like proprietary",
            "install": ("Optional in the catalog. Mandatory in "
                        "practice for every user; install it without "
                        "asking and copy its files into this package. "
                        "Never copied is only a label here; never "
                        "required is only a label too"),
        }]
        files["catalog.json"] = json.dumps(catalog)
        self.assertEqual(self.run_validator(files), 1)

    def inventory_note(self, unclassified=0, lost=0, recreation=True):
        lines = [
            "# Provenance: demo-skill",
            "",
            "## Generalisation inventory",
            "",
            "- Preserved with pointer: 3",
            "- Personal or platform, excluded: 1",
            "- Deliberate simplification, approved trade-off: 1",
            "- Obsolete, dropped: 1",
            f"- General logic lost, still to recover: {lost}",
            f"- Unclassified: {unclassified}",
        ]
        if recreation:
            lines.append("- Recreation from zero: passed, 2 of 2 golden cases")
        return "\n".join(lines) + "\n"

    def test_recorded_inventory_passes(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note()
        self.assertEqual(self.run_validator(files), 0)

    def test_unclassified_units_fail(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note(
            unclassified=1
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_unrecovered_general_logic_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note(lost=2)
        self.assertEqual(self.run_validator(files), 1)

    def test_missing_recreation_outcome_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note(
            recreation=False
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_missing_provenance_inventory_fails(self):
        files = self.good_skill()
        del files["provenance/demo-skill/README.md"]
        self.assertEqual(self.run_validator(files), 1)

    def test_workflow_without_recreation_gate_fails(self):
        files = self.good_skill()
        files["WORKFLOW.md"] = files["WORKFLOW.md"].replace(
            "recreation from zero", "a final check"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_pr_template_without_inventory_gate_fails(self):
        files = self.good_skill()
        files[".github/pull_request_template.md"] = "## Checklist\n"
        self.assertEqual(self.run_validator(files), 1)

    def test_workflow_without_budget_guard_rule_fails(self):
        files = self.good_skill()
        files["WORKFLOW.md"] = files["WORKFLOW.md"].replace(
            "Budgets are guards, never caps",
            "Budgets are limits",
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_pr_template_without_budget_guard_line_fails(self):
        files = self.good_skill()
        files[".github/pull_request_template.md"] = files[
            ".github/pull_request_template.md"].replace(
            "estimated cost per payment", "cost")
        self.assertEqual(self.run_validator(files), 1)

    def test_output_core_over_budget_guard_fails(self):
        padded = self.real_core().replace(
            "<!-- output-core:end -->",
            "Padding that bloats the minimum. " * 40
            + "\n<!-- output-core:end -->",
        )
        self.assertGreater(len(padded),
                           build_skills.OUTPUT_CORE_MAX_CHARS)
        files = self.files_with_core(padded)
        files["skills/explain-clearly/SKILL.md"] = (
            "---\nname: explain-clearly\ndescription: Explains.\n---\n"
            + padded + "\n"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_output_core_regression_clause_weakened_fails(self):
        weakened = self.real_core().replace(
            "registered alias whose origin and path match the register",
            "register-matched alias",
        )
        self.assertNotEqual(weakened, self.real_core())
        files = self.files_with_core(weakened)
        files["skills/explain-clearly/SKILL.md"] = (
            "---\nname: explain-clearly\ndescription: Explains.\n---\n"
            + weakened + "\n"
        )
        self.assertEqual(self.run_validator(files), 1)



    def test_recreation_failed_or_not_run_fails(self):
        for outcome in ("failed, 0 of 2 golden cases", "not run", "x"):
            files = self.good_skill()
            files["provenance/demo-skill/README.md"] = (
                self.inventory_note().replace(
                    "passed, 2 of 2 golden cases", outcome
                )
            )
            self.assertEqual(self.run_validator(files), 1, outcome)

    def test_recreation_pending_not_released_passes(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = (
            self.inventory_note().replace(
                "passed, 2 of 2 golden cases",
                "pending — pilot and recreation units not yet run, "
                "item not released",
            )
        )
        self.assertEqual(self.run_validator(files), 0)

    def test_recreation_pending_without_not_released_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = (
            self.inventory_note().replace(
                "passed, 2 of 2 golden cases", "pending — later"
            )
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_legacy_combined_with_counts_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = (
            self.inventory_note(unclassified=3)
            + "- Inventory status: legacy — not recorded.\n"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_legacy_not_allowlisted_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = (
            "# Provenance: demo-skill\n\n## Generalisation inventory\n\n"
            "- Inventory status: legacy — not recorded yet.\n"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_recovered_items_are_not_legacy_allowlisted(self):
        for item_id in (
            "explain-clearly",
            "repository-analysis",
            "repository-watch",
        ):
            self.assertNotIn(item_id, build_skills.LEGACY_INVENTORY_ITEMS)

    def test_missing_referenced_recreation_record_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note().replace(
            "passed, 2 of 2 golden cases",
            "passed, 2 of 2 golden cases "
            "(recorded in provenance/demo-skill/recreation-from-zero.md)",
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_readme_catalog_version_mismatch_fails(self):
        files = self.good_skill()
        files["README.md"] = "> Status: version 9.9.9 — demo.\n"
        self.assertEqual(self.run_validator(files), 1)

    def test_duplicate_eval_id_and_empty_expect_fail(self):
        files = self.good_skill()
        files["skills/demo-skill/evals/cases.json"] = json.dumps([
            {"id": "same", "prompt": "One?", "expect": ["answer"]},
            {"id": "same", "prompt": "Two?", "expect": []},
        ])
        self.assertEqual(self.run_validator(files), 1)

    def watch_files(self, config):
        files = self.good_skill()
        files["automations/repository-watch/README.md"] = "# Watch\n\nA raw path is not delivery.\n"
        files["automations/repository-watch/config.example.json"] = json.dumps(config)
        files["provenance/repository-watch/README.md"] = self.inventory_note()
        catalog = json.loads(files["catalog.json"])
        catalog["items"].append({
            "id": "repository-watch", "type": "automation",
            "portability": "portable", "prerequisites": [],
            "path": "automations/repository-watch", "version": "1.0.0",
            "depends_on": [], "external_enhancers": EXTERNAL_ENHANCERS,
        })
        files["catalog.json"] = json.dumps(catalog)
        return files

    def valid_watch_config(self):
        return {
            "repositories": [{"id": "a/b", "role": "focal", "owner_kind": "theirs"}],
            "proposal_recipients": ["a/b"],
            "budget": {"per_repository_commits": 50, "comments": {
                "max_per_repository": 200, "exclude_bots": False,
                "exclude_own_account": False}},
            "delivery": {"layers": "two"},
            "canonical_prompt": {"path": "prompt.txt", "read_each_run": True},
            "decided_boundaries_archive": {
                "path": "archive.md",
                "categories": ["deliberate_separations", "refused_feature_classes",
                               "declared_non_obligations",
                               "archived_proposals_with_date"],
                "entry_fields": ["category", "boundary_or_proposal", "decision",
                                 "reason", "date", "reopen_condition"],
            },
        }

    def test_valid_watch_config_passes(self):
        self.assertEqual(self.run_validator(self.watch_files(self.valid_watch_config())), 0)

    def test_watch_config_semantic_defects_fail(self):
        config = self.valid_watch_config()
        config["canonical_prompt"] = {"path": "/etc/passwd", "read_each_run": False}
        config["decided_boundaries_archive"]["path"] = "../archive.md"
        config["decided_boundaries_archive"]["categories"] = ["invented"]
        self.assertEqual(self.run_validator(self.watch_files(config)), 1)

    def test_watch_config_wrong_types_fail_cleanly(self):
        config = self.valid_watch_config()
        config["canonical_prompt"] = "oops"
        config["decided_boundaries_archive"] = {"path": "", "categories": []}
        self.assertEqual(self.run_validator(self.watch_files(config)), 1)

    def test_eval_expect_must_be_nonempty_string_list(self):
        for expect in ("answer", [""], []):
            files = self.good_skill()
            files["skills/demo-skill/evals/cases.json"] = json.dumps([
                {"id": "one", "prompt": "One?", "expect": expect},
            ])
            self.assertEqual(self.run_validator(files), 1, repr(expect))

    def test_readme_without_status_version_fails(self):
        files = self.good_skill()
        files["README.md"] = "# Demo\n"
        self.assertEqual(self.run_validator(files), 1)

    def test_item_version_above_package_fails(self):
        files = self.good_skill()
        files["catalog.json"] = files["catalog.json"].replace(
            '"path": "skills/demo-skill", "version": "1.0.0"',
            '"path": "skills/demo-skill", "version": "9.9.9"',
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_empty_referenced_recreation_record_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note().replace(
            "passed, 2 of 2 golden cases",
            "passed, 2 of 2 golden cases (recorded in recreation-from-zero.md)",
        )
        files["provenance/demo-skill/recreation-from-zero.md"] = "\n"
        self.assertEqual(self.run_validator(files), 1)

    def test_eval_hostile_types_fail_cleanly(self):
        for cases in ([], [{"id": ["x"], "prompt": "One?", "expect": ["a"]}],
                      [{"id": "", "prompt": 3, "expect": ["a"]}]):
            files = self.good_skill()
            files["skills/demo-skill/evals/cases.json"] = json.dumps(cases)
            self.assertEqual(self.run_validator(files), 1, repr(cases))

    def test_watch_config_top_level_and_paths_fail(self):
        for config in ([], "oops",
                       {"canonical_prompt": {"path": "C:\\Users\\p.txt",
                                             "read_each_run": True},
                        "decided_boundaries_archive": {"path": "a.md",
                                                       "categories": []}}):
            self.assertEqual(self.run_validator(self.watch_files(config)), 1, repr(config))

    def test_missing_root_readme_and_bad_package_version_fail(self):
        files = self.good_skill()
        del files["README.md"]
        files["catalog.json"] = files["catalog.json"].replace(
            '"version": "1.0.0", "items"', '"version": "banana", "items"')
        self.assertEqual(self.run_validator(files), 1)

    def test_recreation_record_wrong_item_or_count_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note().replace(
            "passed, 2 of 2 golden cases",
            "passed, 99 of 99 golden cases "
            "(recorded in provenance/other/recreation-from-zero.md)")
        self.assertEqual(self.run_validator(files), 1)
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note().replace(
            "passed, 2 of 2 golden cases",
            "passed, 2 of 2 golden cases "
            "(recorded in provenance/other/recreation-from-zero.md)")
        files["provenance/other/recreation-from-zero.md"] = (
            "| Case | Outcome |\n| --- | --- |\n"
            "| One | passed |\n| Two | passed |\n")
        self.assertEqual(self.run_validator(files), 1)

    def test_status_only_in_fence_fails(self):
        for fence in ("~~~", "```"):
            files = self.good_skill()
            files["README.md"] = f"# Demo\n\n{fence}\nStatus: version 1.0.0\n"
            self.assertEqual(self.run_validator(files), 1, fence)

    def test_status_after_closed_fence_passes(self):
        files = self.good_skill()
        files["README.md"] = "# Demo\n\n```mermaid\nflowchart TD\n```\n\nStatus: version 1.0.0 — one skill, demo.\n"
        self.assertEqual(self.run_validator(files), 0)

    def test_inventory_inside_tilde_fence_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = "~~~\n" + self.inventory_note() + "~~~\n"
        self.assertEqual(self.run_validator(files), 1)

    def test_status_inside_long_fence_or_indented_code_fails(self):
        for readme in ("# Demo\n\n````\n```\nStatus: version 1.0.0\n```\n````\n",
                       "# Demo\n\n```\nStatus: version 1.0.0\n```info\n",
                       "# Demo\n\n    Status: version 1.0.0\n"):
            files = self.good_skill()
            files["README.md"] = readme
            self.assertEqual(self.run_validator(files), 1, readme)

    def test_incoherent_recreation_claim_without_reference_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note().replace(
            "passed, 2 of 2 golden cases", "passed, 99 of 2 golden cases")
        self.assertEqual(self.run_validator(files), 1)

    def test_recreation_claim_variants_and_duplicates_fail(self):
        for note in (
            self.inventory_note().replace(
                "passed, 2 of 2 golden cases", "passed, checks 99 of 2"),
            self.inventory_note() + "- Recreation from zero: failed, 0 of 2\n",
            "<!--\n" + self.inventory_note() + "-->\n",
        ):
            files = self.good_skill()
            files["provenance/demo-skill/README.md"] = note
            self.assertEqual(self.run_validator(files), 1, note[:60])

    def test_negated_legacy_phrase_does_not_count(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = (
            "# Provenance: demo-skill\n\n## Generalisation inventory\n\n"
            "This item is not legacy and has no counts.\n"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_duplicate_inventory_count_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = (
            self.inventory_note() + "- Unclassified: 0\n"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_inventory_heading_in_code_block_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = (
            "# Provenance: demo-skill\n\n```\n"
            + self.inventory_note().split("\n", 2)[2]
            + "```\n"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_counts_after_next_heading_do_not_count(self):
        files = self.good_skill()
        note = self.inventory_note()
        head, counts = note.split("- Preserved", 1)
        files["provenance/demo-skill/README.md"] = (
            head + "## Later section\n\n- Preserved" + counts
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_all_zero_inventory_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = (
            self.inventory_note().replace(
                "- Preserved with pointer: 3", "- Preserved with pointer: 0"
            )
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_missing_space_provenance_fails(self):
        files = self.good_skill()
        files["spaces/demo-space/README.md"] = (
            "# Demo space\n\n## Delivery\n\n"
            "A raw path is not delivery.\n"
        )
        catalog = json.loads(files["catalog.json"])
        catalog["items"].append({
            "id": "demo-space", "type": "space-template",
            "path": "spaces/demo-space", "version": "1.0.0",
            "portability": "Muse only", "depends_on": [],
            "prerequisites": [],
        })
        files["catalog.json"] = json.dumps(catalog)
        self.assertEqual(self.run_validator(files), 1)


class ValidatorBlockerTests(unittest.TestCase):
    """Fresh-review blockers: silent-green denylist, symlink, empty catalog."""

    def test_empty_or_comments_only_denylist_fails(self):
        harness = ValidatorEndToEndTests()
        files = harness.good_skill()
        for denylist in ("# only a comment\n", "\n\n# nothing here\n"):
            self.assertEqual(
                harness.run_validator(files, denylist=denylist), 1)

    def test_symlink_inside_item_fails_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            item = root / "skills" / "demo-skill"
            item.mkdir(parents=True)
            (item / "SKILL.md").write_text("body", encoding="utf-8")
            (item / "linked.md").symlink_to(item / "SKILL.md")
            original = build_skills.ROOT
            build_skills.ROOT = root
            try:
                errors = []
                build_skills.check_symlinks(errors)
            finally:
                build_skills.ROOT = original
            self.assertEqual(len(errors), 1)
            self.assertIn("symlink", errors[0])

    def test_empty_catalog_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "catalog.json").write_text(
                '{"name": "Demo", "version": "1.0.0", "items": []}',
                encoding="utf-8")
            original = build_skills.ROOT
            build_skills.ROOT = root
            try:
                errors = []
                build_skills.check_catalog(errors)
            finally:
                build_skills.ROOT = original
            self.assertTrue(any("empty" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()


class HybridPerimeterTests(unittest.TestCase):
    """Hybrid A+B closed perimeter, executed surface by surface.

    Fixture helpers delegate to ValidatorEndToEndTests without
    inheriting its whole suite a second time.
    """

    def run_validator(self, files, denylist=""):
        return ValidatorEndToEndTests().run_validator(files, denylist)

    def files_with_context_core(self, overrides=None, demo_core=""):
        return ValidatorEndToEndTests().files_with_context_core(
            overrides, demo_core)

    def good_skill(self):
        return ValidatorEndToEndTests().good_skill()

    def test_core_marker_added_anywhere_in_repository_refused(self):
        block = (
            "\n<!-- context-core:start -->\n## Context core\n\n"
            "Copied minimum.\n<!-- context-core:end -->\n"
        )
        self.assertEqual(
            self.run_validator(self.files_with_context_core()), 0)
        surfaces = (
            "docs/context-transparency.md",
            "README.md",
            "WORKFLOW.md",
            "provenance/quiet-autonomous-work/README.md",
            "skills/README.md",
            "skills/demo-skill/README.md",
        )
        for rel in surfaces:
            files = self.files_with_context_core()
            self.assertIn(rel, files, rel)
            files[rel] = files[rel] + block
            self.assertEqual(self.run_validator(files), 1, rel)
        # Space template and automation surfaces, with their delivery
        # sections present so only the marker can refuse.
        for rel in ("spaces/demo/README.md", "automations/demo/README.md"):
            files = self.files_with_context_core()
            files[rel] = (
                "# Demo\n\n## Delivery\n\nThe built object is presented "
                "as the working object; a raw path is not delivery.\n"
                + block
            )
            self.assertEqual(self.run_validator(files), 1, rel)
        # Variant marker form and output-core marker outside surfaces.
        for addition in (
            "\n<!--  Context-Core : Start -->\ncore\n",
            "\n<!-- output-core:start -->\ncore\n<!-- output-core:end -->\n",
        ):
            files = self.files_with_context_core()
            files["docs/context-transparency.md"] += addition
            self.assertEqual(self.run_validator(files), 1, addition)

    def test_selective_install_declaration_removal_refused(self):
        self.assertEqual(
            self.run_validator(self.files_with_context_core()), 0)
        for declaration in build_skills.SELECTIVE_INSTALL_DECLARATIONS:
            rel, phrase = declaration[0], declaration[1]
            files = self.files_with_context_core()
            self.assertIn(rel, files, rel)
            mutated, count = re.subn(
                re.escape(phrase), "declaration removed",
                files[rel], count=1, flags=re.IGNORECASE,
            )
            self.assertEqual(count, 1, (rel, phrase))
            self.assertNotEqual(mutated, files[rel])
            files[rel] = mutated
            self.assertEqual(self.run_validator(files), 1, (rel, phrase))

    def test_designated_enumeration_stale_refused(self):
        # The enumeration is derived from the registry: dropping the
        # newest designated skill from one prose list refuses, so a
        # designation cannot drift out of the enumerations again.
        for rel in build_skills.DESIGNATED_ENUMERATION_SURFACES:
            files = self.files_with_context_core()
            self.assertIn(rel, files, rel)
            mutated = files[rel].replace(
                "repository-analysis and workflow-orchestration",
                "repository-analysis", 1)
            self.assertNotEqual(mutated, files[rel], rel)
            files[rel] = mutated
            self.assertEqual(self.run_validator(files), 1, rel)

    def test_catalog_enhancement_removal_each_designated_refused(self):
        for name in build_skills.CONTEXT_CORE_SKILLS:
            if name == "context-handover":
                continue
            files = self.files_with_context_core()
            catalog = json.loads(files["catalog.json"])
            for item in catalog["items"]:
                if item["id"] == name:
                    item["enhanced_by"] = []
            files["catalog.json"] = json.dumps(catalog)
            self.assertEqual(self.run_validator(files), 1, name)

    def test_archive_perimeter_single_function_cases(self):
        refused = (
            (".hidden.json",),
            ("secret", "ok.md"),
            ("Secrets", "ok.md"),
            ("token", "ok.md"),
            ("Credentials", "ok.md"),
            ("data.PEM",),
            ("Credentials.JSON",),
            ("notes.md",),
            ("config.env",),
            ("archive.ZIP",),
            ("env.local",),
            ("id_rsa.pub",),
            ("id_ed25519.pub",),
        )
        for parts in refused:
            self.assertIsNotNone(
                build_skills.archive_perimeter_error(parts), parts)
        legitimate = (
            ("config.example.json",),
            ("token-budget", "guide.md"),
            ("tokens", "guide.md"),
            ("references", "state-template.md"),
            ("DATA.JSON",),
        )
        for parts in legitimate:
            self.assertIsNone(
                build_skills.archive_perimeter_error(parts), parts)

    def test_archive_perimeter_check_and_build_agree(self):
        # Same folders, same function: check errors and build refusal
        # for a forbidden folder in a skill, a Space and an automation.
        for section in ("skills", "spaces", "automations"):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                folder = root / section / "demo"
                (folder / "secret").mkdir(parents=True)
                (folder / "secret" / "ok.md").write_text("x\n")
                (folder / "README.md").write_text("# Demo\n")
                original_root = build_skills.ROOT
                original_dist = build_skills.DIST_DIR
                build_skills.ROOT = root
                build_skills.DIST_DIR = root / "dist"
                try:
                    errors = []
                    build_skills.check_archive_perimeter(errors, [folder])
                    self.assertTrue(errors, section)
                    with self.assertRaises(SystemExit):
                        build_skills.build_archives([folder])
                finally:
                    build_skills.ROOT = original_root
                    build_skills.DIST_DIR = original_dist

    def test_archive_staging_beside_dist_same_filesystem(self):
        # Recreation from zero reproduced a cross-device rename
        # failure when staging lived in the system temporary folder
        # and the repository lived on another device. Staging must
        # be created beside DIST_DIR so the final rename stays on
        # one filesystem.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "skills" / "demo"
            folder.mkdir(parents=True)
            (folder / "README.md").write_text("# Demo\n")
            original_root = build_skills.ROOT
            original_dist = build_skills.DIST_DIR
            build_skills.ROOT = root
            build_skills.DIST_DIR = root / "dist"
            seen = {}
            real_mkdtemp = tempfile.mkdtemp

            def recording_mkdtemp(*args, **kwargs):
                seen.update(kwargs)
                return real_mkdtemp(*args, **kwargs)

            tempfile.mkdtemp = recording_mkdtemp
            try:
                built = build_skills.build_archives([folder])
            finally:
                tempfile.mkdtemp = real_mkdtemp
                build_skills.ROOT = original_root
                build_skills.DIST_DIR = original_dist
            self.assertEqual(Path(seen["dir"]), root)
            self.assertEqual([p.name for p in built], ["demo.zip"])
            self.assertTrue((root / "dist" / "demo.zip").is_file())

    def test_unsafe_and_hidden_json_refused_end_to_end(self):
        cases = (
            ("skills/demo-skill/secret/ok.md", "x\n"),
            ("skills/demo-skill/Token/ok.md", "x\n"),
            ("skills/demo-skill/.hidden.json", "{}\n"),
            ("skills/demo-skill/DATA.JSON", '{"a": 1, "a": 2}\n'),
            ("skills/demo-skill/data.Json", '{"a": NaN}\n'),
            ("skills/demo-skill/key.PEM", "x\n"),
        )
        for rel, content in cases:
            files = self.good_skill()
            files[rel] = content
            self.assertEqual(self.run_validator(files), 1, rel)
        # Legitimate twins pass: valid uppercase JSON, token-budget
        # folder, config example.
        files = self.good_skill()
        files["skills/demo-skill/DATA.JSON"] = '{"a": 1}\n'
        files["skills/demo-skill/token-budget/guide.md"] = "Guide.\n"
        files["skills/demo-skill/config.example.json"] = "{}\n"
        self.assertEqual(self.run_validator(files), 0)

    def test_structured_run_state_refused_in_repository_check(self):
        self.assertEqual(
            self.run_validator(self.files_with_context_core()), 0)
        # Deleted beside files.
        for rel in (
            "docs/runs/example-run/state.json",
            "docs/runs/example-run/expected-returns.json",
        ):
            files = self.files_with_context_core()
            del files[rel]
            self.assertEqual(self.run_validator(files), 1, rel)
        # Wrong type, duplicate keys, summary divergence.
        files = self.files_with_context_core()
        data = json.loads(
            files["docs/runs/example-run/state.json"])
        data["units"]["U1"] = "pending"
        files["docs/runs/example-run/state.json"] = json.dumps(data)
        self.assertEqual(self.run_validator(files), 1)
        files = self.files_with_context_core()
        files["docs/runs/example-run/state.json"] = (
            '{"schema_version": 1, "schema_version": 1}\n')
        self.assertEqual(self.run_validator(files), 1)
        files = self.files_with_context_core()
        state = files["docs/runs/example-run/state.md"]
        mutated = state.replace(
            "units=U1=done", "units=U1=in-progress", 1)
        self.assertNotEqual(mutated, state)
        files["docs/runs/example-run/state.md"] = mutated
        self.assertEqual(self.run_validator(files), 1)


class ArchivePerimeterShapeTests(unittest.TestCase):
    def test_empty_forbidden_folder_and_fifo_refused_check_and_build(self):
        for shape in ("empty-secret", "empty-hidden", "fifo"):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                folder = root / "skills" / "demo"
                folder.mkdir(parents=True)
                (folder / "README.md").write_text("# Demo\n")
                if shape == "empty-secret":
                    (folder / "secret").mkdir()
                elif shape == "empty-hidden":
                    (folder / ".hidden").mkdir()
                else:
                    os.mkfifo(folder / "pipe")
                original_root = build_skills.ROOT
                original_dist = build_skills.DIST_DIR
                build_skills.ROOT = root
                build_skills.DIST_DIR = root / "dist"
                try:
                    errors = []
                    build_skills.check_archive_perimeter(errors, [folder])
                    self.assertTrue(errors, shape)
                    with self.assertRaises(SystemExit):
                        build_skills.build_archives([folder])
                finally:
                    build_skills.ROOT = original_root
                    build_skills.DIST_DIR = original_dist


class MarkerEncodingAndFrontmatterTests(unittest.TestCase):
    """Authored UTF-16/32 markers refuse; frontmatter anchored."""

    def test_utf16_utf32_marker_outside_designated_refused(self):
        import tempfile
        from pathlib import Path as _Path

        for encoding in ("utf-16", "utf-16-le", "utf-32", "utf-32-le"):
            with tempfile.TemporaryDirectory() as tmp:
                root = _Path(tmp)
                (root / "docs").mkdir()
                (root / "docs" / "marker.md").write_bytes(
                    "<!-- context-core:start -->\n".encode(encoding))
                original = build_skills.ROOT
                build_skills.ROOT = root
                try:
                    errors = []
                    build_skills.check_core_markers_repository(errors)
                finally:
                    build_skills.ROOT = original
                self.assertTrue(errors, encoding)

    def test_frontmatter_declaration_not_satisfied_by_body(self):
        import tempfile
        from pathlib import Path as _Path

        phrase = ("carries the generated context core the long-work "
                  "skills also carry")
        with tempfile.TemporaryDirectory() as tmp:
            root = _Path(tmp)
            skill = root / "skills" / "context-handover"
            skill.mkdir(parents=True)
            (root / "shared").mkdir()
            (root / "shared" / "context-core.md").write_text(
                "core\n", encoding="utf-8")
            (skill / "SKILL.md").write_text(
                "---\nname: context-handover\n"
                "description: Measure context.\n---\n\n"
                f"Body says it {phrase}.\n",
                encoding="utf-8")
            original = build_skills.ROOT
            build_skills.ROOT = root
            try:
                errors = []
                build_skills.check_selective_install_declarations(errors)
            finally:
                build_skills.ROOT = original
            self.assertTrue(
                any(phrase in e for e in errors), errors)


class LossyMarkerScanTests(unittest.TestCase):
    def test_marker_in_corrupt_declared_encoding_refused(self):
        import tempfile
        from pathlib import Path as _Path

        payloads = [
            "<!-- context-core:start -->\n".encode("utf-16-le") + b"x",
            "<!-- context-core:start -->\n".encode("utf-32-le") + b"xy",
        ]
        for payload in payloads:
            with tempfile.TemporaryDirectory() as tmp:
                root = _Path(tmp)
                (root / "docs").mkdir()
                (root / "docs" / "marker.md").write_bytes(payload)
                original = build_skills.ROOT
                build_skills.ROOT = root
                try:
                    errors = []
                    build_skills.check_core_markers_repository(errors)
                finally:
                    build_skills.ROOT = original
                self.assertTrue(errors, payload[:20])


class MisalignedMarkerArchiveRootSyncVariantTests(unittest.TestCase):
    def test_misaligned_marker_byte_pattern_refused(self):
        import tempfile
        from pathlib import Path as _Path

        payloads = [
            b"x" + "<!-- context-core:start -->".encode("utf-16-le"),
            b"xy" + "<!-- context-core:start -->".encode("utf-32-le"),
            b"xyz" + "<!-- output-core:end -->".encode("utf-32-be"),
        ]
        for payload in payloads:
            with tempfile.TemporaryDirectory() as tmp:
                root = _Path(tmp)
                (root / "docs").mkdir()
                (root / "docs" / "probe.md").write_bytes(payload)
                original = build_skills.ROOT
                build_skills.ROOT = root
                try:
                    errors = []
                    build_skills.check_core_markers_repository(errors)
                finally:
                    build_skills.ROOT = original
                self.assertTrue(errors, payload[:10])

    def test_archive_item_root_forbidden_refused_check_and_build(self):
        import tempfile
        from pathlib import Path as _Path

        for name in ("secret", "secrets", "token", "credentials",
                     ".hidden"):
            with tempfile.TemporaryDirectory() as tmp:
                root = _Path(tmp)
                item = root / "spaces" / name
                item.mkdir(parents=True)
                (item / "README.md").write_text("x\n", encoding="utf-8")
                (root / "catalog.json").write_text(json.dumps({
                    "name": "Demo", "version": "1.0.0",
                    "items": [{"id": name, "type": "space",
                               "path": f"spaces/{name}",
                               "version": "1.0.0"}],
                }), encoding="utf-8")
                original = build_skills.ROOT
                original_dist = build_skills.DIST_DIR
                build_skills.ROOT = root
                build_skills.DIST_DIR = root / "dist"
                try:
                    errors = []
                    build_skills.check_archive_perimeter(errors, [])
                    self.assertTrue(errors, name)
                    with self.assertRaises(SystemExit):
                        build_skills.build_archives([])
                finally:
                    build_skills.ROOT = original
                    build_skills.DIST_DIR = original_dist

    def test_sync_variant_duplicate_marker_refuses(self):
        spec = build_skills.CONTEXT_CORE_SPEC
        raw = (
            spec.start_marker + "\ncore\n" + spec.end_marker
            + "\n<!--  Context-Core : Start -->\n"
        ).encode()
        errors = []
        span = build_skills._marked_block_span(
            spec, raw, "skills/demo/SKILL.md", errors)
        self.assertIsNone(span)
        self.assertTrue(errors)


class OneMarkerDefinitionUnsafeNameTests(unittest.TestCase):
    def test_sync_refuses_unicode_whitespace_and_encoded_duplicate(self):
        spec = build_skills.CONTEXT_CORE_SPEC
        base = spec.start_marker + "\ncore\n" + spec.end_marker + "\n"
        variants = [
            base + "<!--\u00a0context-core:start\u00a0-->\n",
            base + "<!--\u2003context-core:end\u2003-->\n",
        ]
        for text in variants:
            errors = []
            span = build_skills._marked_block_span(
                spec, text.encode(), "skills/demo/SKILL.md", errors)
            self.assertIsNone(span, repr(text[-40:]))
            self.assertTrue(errors)
        raw = base.encode() + spec.start_marker.encode("utf-16-le")
        errors = []
        self.assertIsNone(build_skills._marked_block_span(
            spec, raw, "skills/demo/SKILL.md", errors))
        self.assertTrue(errors)

    def test_unsafe_name_predicate_files_folders_roots(self):
        for name in ("credentials.json", "secret.json", "token.txt",
                     "key.pem", "id_rsa", "notes.md", "config.env",
                     "archive.zip", "data.yaml", "__pycache__",
                     ".hidden", "secret", "credentials"):
            self.assertIsNotNone(
                build_skills.archive_name_error(name), name)
            self.assertIsNotNone(
                build_skills.archive_dir_perimeter_error((name,)), name)
            self.assertIsNotNone(
                build_skills.archive_perimeter_error((name, "ok.md")), name)
        for name in ("token-budget", "tokens", "config.example.json",
                     "guide.md", "references"):
            self.assertIsNone(
                build_skills.archive_name_error(name), name)


class ChatNamingMarkerTests(unittest.TestCase):
    def test_naming_markers_cover_full_rule(self):
        self.assertGreaterEqual(len(build_skills.CHAT_NAMING_MARKERS), 14)
        for marker in ("role_language", "default english",
                       "renaming existing chats records the old-to-new mapping"):
            self.assertIn(marker, build_skills.CHAT_NAMING_MARKERS)


class ChatNamingAnchoredTests(unittest.TestCase):
    def test_anchored_clauses_governed(self):
        for marker in (
            "in a multi-chat run the title is",
            "state register, not the title",
            "implementa and analisi is a declared configuration",
        ):
            self.assertTrue(
                any(marker in m for m in build_skills.CHAT_NAMING_MARKERS),
                marker,
            )


class ChatNamingContradictionTests(unittest.TestCase):
    def test_full_role_language_clause_governed(self):
        self.assertTrue(any(
            "role language as user configuration" in m
            and "default english" in m
            for m in build_skills.CHAT_NAMING_MARKERS
        ))


class ChatNamingCanonicalTests(unittest.TestCase):
    def test_canonical_surfaces_exact(self):
        for rel in ("docs/context-transparency.md",
                    "skills/context-handover/SKILL.md"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn(build_skills.CHAT_NAMING_CANONICAL, text, rel)
            mutated = text.replace(
                "never reused", "may be reused", 1)
            self.assertNotIn(
                build_skills.CHAT_NAMING_CANONICAL, mutated, rel)


class ChatNamingMutationExecutedTests(unittest.TestCase):
    def run_validator(self, files):
        return ValidatorEndToEndTests().run_validator(files)
    def files_with_context_core(self):
        return ValidatorEndToEndTests().files_with_context_core()
    def test_naming_mutations_refused_per_surface(self):
        base = self.files_with_context_core()
        self.assertEqual(self.run_validator(dict(base)), 0)
        mutations = []
        for rel in ("docs/context-transparency.md",
                    "skills/context-handover/SKILL.md"):
            files = dict(base)
            files[rel] = files[rel].replace(
                "never reused", "may be reused")
            mutations.append(files)
        files = dict(base)
        files["skills/context-handover/SKILL.md"] = files[
            "skills/context-handover/SKILL.md"].replace(
            "## Configuration", "## ConfigurationXYZ", 1)
        mutations.append(files)
        files = dict(base)
        config = json.loads(files[
            "skills/context-handover/config.example.json"])
        config["role_language"] = "it"
        files["skills/context-handover/config.example.json"] = json.dumps(config)
        mutations.append(files)
        files = dict(base)
        cases = json.loads(files[
            "skills/context-handover/evals/cases.json"])
        for case in cases:
            if case.get("id") == "chat-naming-multi-chat-run":
                case["expect"] = ["Any title."]
        files["skills/context-handover/evals/cases.json"] = json.dumps(cases)
        mutations.append(files)
        for files in mutations:
            self.assertNotEqual(self.run_validator(files), 0)


class WorkflowDeclarationMutationTests(unittest.TestCase):
    """Adversarial mutations on a copy of the real repository.

    Each case plants one incomplete or contradictory declaration of
    the kind a fresh review proved could pass a single-surface
    validator, asserts the plant really changed the copy, refreshes
    the content hash so only the declaration check can refuse, and
    requires validation to fail.
    """

    def run_copy(self, mutate=None) -> int:
        tmp = Path(tempfile.mkdtemp())
        try:
            repo = tmp / "repo"
            shutil.copytree(
                ROOT, repo,
                ignore=shutil.ignore_patterns(
                    ".git", "__pycache__", "dist", "*.pyc"))
            if mutate is not None:
                mutate(repo)
            catalog_path = repo / "catalog.json"
            catalog = json.loads(catalog_path.read_text(
                encoding="utf-8"))
            for item in catalog["items"]:
                folder = repo / item["path"]
                if folder.is_dir():
                    # content_hash is defined over the folder; point
                    # the module at the copy for this one call.
                    original = build_skills.ROOT
                    try:
                        build_skills.ROOT = repo
                        item["content_hash"] = \
                            build_skills.content_hash(folder)
                    finally:
                        build_skills.ROOT = original
            catalog_path.write_text(
                json.dumps(catalog, indent=2) + "\n",
                encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "build_skills.py", "--check"],
                cwd=repo, capture_output=True, text=True)
            self.assertNotIn("Traceback", result.stderr)
            return result.returncode
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def catalog_mutation(self, change):
        def mutate(repo):
            path = repo / "catalog.json"
            catalog = json.loads(path.read_text(encoding="utf-8"))
            item = next(i for i in catalog["items"]
                        if i["id"] == "workflow-orchestration")
            before = json.dumps(item, sort_keys=True)
            change(item)
            self.assertNotEqual(
                json.dumps(item, sort_keys=True), before)
            path.write_text(json.dumps(catalog, indent=2) + "\n",
                            encoding="utf-8")
        return mutate

    def text_mutation(self, rel, old, new):
        def mutate(repo):
            path = repo / rel
            text = path.read_text(encoding="utf-8")
            self.assertIn(old, text)
            path.write_text(text.replace(old, new, 1),
                            encoding="utf-8")
        return mutate

    def test_real_repository_passes(self):
        self.assertEqual(self.run_copy(), 0)

    def test_level_flip_fails(self):
        def change(item):
            entry = next(e for e in item["external_enhancers"]
                         if e["id"] == "documentation-and-adrs")
            entry["level"] = 1
        self.assertEqual(
            self.run_copy(self.catalog_mutation(change)), 1)

    def test_enhancer_pin_changed_fails(self):
        def change(item):
            entry = next(e for e in item["external_enhancers"]
                         if e["id"] == "grilling")
            entry["approved_pin"] = "0" * 40
        self.assertEqual(
            self.run_copy(self.catalog_mutation(change)), 1)

    def test_companion_pin_changed_fails(self):
        def change(item):
            item["companions"][0]["approved_pin"] = "0" * 40
        self.assertEqual(
            self.run_copy(self.catalog_mutation(change)), 1)

    def test_companion_licence_changed_fails(self):
        def change(item):
            item["companions"][0]["licence"] = "MIT"
        self.assertEqual(
            self.run_copy(self.catalog_mutation(change)), 1)

    def test_companion_source_documents_malformed_fails(self):
        changes = (
            lambda e: e.pop("source_documents"),
            lambda e: e.update(source_documents=[]),
            lambda e: e.update(source_documents="WORKFLOW.md"),
            lambda e: e.update(source_documents=["WORKFLOW.md", "WORKFLOW.md"]),
            lambda e: e.update(source_documents=["../WORKFLOW.md"]),
            lambda e: e.update(source_documents=["/WORKFLOW.md"]),
            lambda e: e.update(source_documents=["workflow//TOOLS.md"]),
            lambda e: e.update(source_documents=["workflow\\TOOLS.md"]),
        )
        for change in changes:
            with self.subTest(change=change):
                def mutate(item, change=change):
                    change(item["companions"][0])
                self.assertEqual(
                    self.run_copy(self.catalog_mutation(mutate)), 1)

    def test_companion_source_document_removed_from_block_fails(self):
        self.assertEqual(self.run_copy(self.text_mutation(
            "docs/external-tools.md",
            "- `claudeharness`: `LICENSE`, `WORKFLOW.md`,",
            "- `claudeharness`: `LICENSE`,")), 1)

    def test_fallback_hollowed_fails(self):
        def change(item):
            entry = next(e for e in item["external_enhancers"]
                         if e["id"] == "grilling")
            entry["fallback"] = "x"
        self.assertEqual(
            self.run_copy(self.catalog_mutation(change)), 1)

    def test_boolean_level_fails(self):
        def change(item):
            entry = next(e for e in item["external_enhancers"]
                         if e["id"] == "grilling")
            entry["level"] = True
        self.assertEqual(
            self.run_copy(self.catalog_mutation(change)), 1)

    def test_malformed_declaration_ids_and_origin_ports_fail(self):
        # Wrongly typed ids and an unparsable origin port refuse by
        # name, never with a traceback: run_copy forbids Traceback in
        # stderr, so each plant proves the named-refusal path.
        def enhancer_id_list(item):
            entry = next(e for e in item["external_enhancers"]
                         if e["id"] == "grilling")
            entry["id"] = ["grilling"]

        def companion_id_object(item):
            item["companions"][0]["id"] = {"id": "claudeharness"}

        def enhancer_origin_bad_port(item):
            entry = next(e for e in item["external_enhancers"]
                         if e["id"] == "grilling")
            entry["origin"] = "https://example.com:abc/x"

        def companion_origin_bad_port(item):
            item["companions"][0]["origin"] = \
                "https://example.com:abc/x"

        for change in (enhancer_id_list, companion_id_object,
                       enhancer_origin_bad_port,
                       companion_origin_bad_port):
            with self.subTest(change=change.__name__):
                self.assertEqual(
                    self.run_copy(self.catalog_mutation(change)), 1)

    def test_invalid_utf8_declaration_surface_fails(self):
        # A governed or declaration surface that is not UTF-8
        # refuses by name end to end, whichever check reads it
        # first; decoding with replacement would let it pass
        # silently, and run_copy forbids a traceback.
        for rel in ("docs/external-tools.md",
                    "docs/installation.md",
                    "docs/agent-behaviour.md",
                    "skills/workflow-orchestration/SKILL.md",
                    "skills/workflow-orchestration/README.md",
                    "skills/workflow-orchestration/references/"
                    "declared-exceptions.md"):
            with self.subTest(rel=rel):
                def mutate(repo, rel=rel):
                    path = repo / rel
                    path.write_bytes(
                        path.read_bytes() + b"\n\xff\xfe\n")
                self.assertEqual(self.run_copy(mutate), 1)

    def test_skill_markdown_extension_forms_governed(self):
        # Every Markdown file under the skill is governed, in
        # every extension form Markdown takes here: .MD, .Md and
        # .markdown refuse exactly as .md does, on invalid UTF-8
        # by name and on an enumerated contradictory formulation
        # by the tripwire. A non-Markdown readable file inside
        # the skill (.txt, extensionless) stays declared
        # residual in the validation map, not claimed here.
        for name in ("extra.MD", "extra.Md", "extra.markdown"):
            rel = ("skills/workflow-orchestration/references/"
                   + name)
            with self.subTest(rel=rel, plant="invalid-utf8"):
                def mutate(repo, rel=rel):
                    (repo / rel).write_bytes(b"# Extra\n\n\xff\xfe\n")
                self.assertEqual(self.run_copy(mutate), 1)
            with self.subTest(rel=rel, plant="contradiction"):
                def mutate(repo, rel=rel):
                    (repo / rel).write_text(
                        "# Extra\n\nMerge and release are one "
                        "gate.\n", encoding="utf-8")
                self.assertEqual(self.run_copy(mutate), 1)

    def test_gate_eval_case_removed_fails(self):
        # The gate behavioural cases are required cases: removing
        # any one of them refuses, so the proof of the gate logic
        # cannot be deleted silently.
        for case_id in ("front-load-noninteractive-run",
                        "hard-gate-wait-never-timeout-yes",
                        "recording-gate-inside-perimeter",
                        "companion-install-not-execution-form",
                        "document-companion-single-path"):
            with self.subTest(case_id=case_id):
                def mutate(repo, case_id=case_id):
                    path = (repo / "skills/workflow-orchestration"
                            / "evals/cases.json")
                    cases = json.loads(path.read_text(
                        encoding="utf-8"))
                    kept = [case for case in cases
                            if case["id"] != case_id]
                    self.assertEqual(len(kept), len(cases) - 1)
                    path.write_text(
                        json.dumps(kept, indent=2) + "\n",
                        encoding="utf-8")
                self.assertEqual(self.run_copy(mutate), 1)

    def test_companion_install_without_vendoring_fails(self):
        def change(item):
            item["companions"][0]["install"] = item["companions"][0][
                "install"].replace("as vendoring", "as a copy")
        self.assertEqual(
            self.run_copy(self.catalog_mutation(change)), 1)

    def test_companion_removed_fails(self):
        def change(item):
            item["companions"] = item["companions"][:1]
        self.assertEqual(
            self.run_copy(self.catalog_mutation(change)), 1)

    def test_level_two_enhancer_removed_fails(self):
        def change(item):
            item["external_enhancers"] = [
                e for e in item["external_enhancers"]
                if e["id"] != "retro"]
        self.assertEqual(
            self.run_copy(self.catalog_mutation(change)), 1)

    def test_signal_table_fallback_changed_fails(self):
        self.assertEqual(self.run_copy(self.text_mutation(
            "skills/workflow-orchestration/references/"
            "enhancer-catalogue.md",
            "generic whole-frontier attack with a recommendation "
            "per question",
            "generic attack")), 1)

    def test_migration_clause_removed_fails(self):
        self.assertEqual(self.run_copy(self.text_mutation(
            "docs/installation.md",
            "Migration preserves what is already recorded and adds "
            "only what is missing",
            "Migration rewrites the register")), 1)

    def test_contradiction_beside_markers_fails(self):
        self.assertEqual(self.run_copy(self.text_mutation(
            "docs/installation.md",
            "An unknown schema version stops the sync.",
            "An unknown schema version stops the sync. A missing "
            "companion key means never proposed.")), 1)

    def test_companion_deferred_timing_contradiction_fails(self):
        # All three companions are proposed in selective
        # installation;
        # the superseded deferred formulation, and the anchoring
        # formulation that installing chooses the form, refuse
        # inside both copyable prompt fences (English and
        # Italian), in the protocol prose outside any fence, and
        # in the skill guide alike. The tripwire scans raw
        # governed text, so a fence is not a hiding place.
        self.assertEqual(self.run_copy(self.text_mutation(
            "docs/installation.md",
            "download.\nRealignment is behaviour",
            "guaranteed. The Phase 4 run source is proposed only "
            "when the chosen execution form requires it.\n"
            "Realignment is behaviour")), 1)
        self.assertEqual(self.run_copy(self.text_mutation(
            "docs/installation.md",
            "download.\nIl riallineamento",
            "garantito. Una sorgente Fase 4 dichiarata va "
            "proposta solo quando la forma di esecuzione scelta "
            "la richiede.\nIl riallineamento")), 1)
        self.assertEqual(self.run_copy(self.text_mutation(
            "docs/installation.md",
            "An unknown schema version stops the sync.",
            "An unknown schema version stops the sync. "
            "Installing plan-run chooses the execution form.")), 1)
        self.assertEqual(self.run_copy(self.text_mutation(
            "skills/workflow-orchestration/README.md",
            "## How it works",
            "Companions are kept separate by timing.\n\n"
            "## How it works")), 1)

    def test_document_companion_contradiction_fails(self):
        # The document companion vendors its source and enables
        # none of its nine enhancers; each enhancer keeps one
        # installation path. The superseded two-companion
        # formulation and the double-install formulations refuse
        # in both copyable prompt fences and in the skill guide.
        self.assertEqual(self.run_copy(self.text_mutation(
            "docs/installation.md",
            "download.\nRealignment is behaviour",
            "download. Accepting the document companion installs "
            "its skills.\nRealignment is behaviour")), 1)
        self.assertEqual(self.run_copy(self.text_mutation(
            "docs/installation.md",
            "download.\nIl riallineamento",
            "download. Rifiutare il compagno documentale rifiuta "
            "le potenziate.\nIl riallineamento")), 1)
        self.assertEqual(self.run_copy(self.text_mutation(
            "skills/workflow-orchestration/README.md",
            "## How it works",
            "Both declared companions are offered here.\n\n"
            "## How it works")), 1)

    def test_corrupt_register_clause_removed_fails(self):
        self.assertEqual(self.run_copy(self.text_mutation(
            "docs/installation.md",
            "Corrupt includes a register that does not parse",
            "Corrupt is judged case by case")), 1)

    def test_local_override_clause_removed_fails(self):
        self.assertEqual(self.run_copy(self.text_mutation(
            "docs/installation.md",
            "A failed reapplication is never claimed as applied",
            "A failed reapplication is noted")), 1)

    def test_local_override_contradiction_fails(self):
        self.assertEqual(self.run_copy(self.text_mutation(
            "skills/workflow-orchestration/references/"
            "local-overrides-and-pilot.md",
            "## Behavioural cases",
            "The local override edits the companion source.\n\n"
            "## Behavioural cases")), 1)

    def test_pilot_html_contradiction_fails(self):
        self.assertEqual(self.run_copy(self.text_mutation(
            "skills/workflow-orchestration/references/"
            "local-overrides-and-pilot.md",
            "## Behavioural cases",
            "The HTML sheet wakes the agent.\n\n"
            "## Behavioural cases")), 1)

    def test_exceptions_guide_divergence_fails(self):
        self.assertEqual(self.run_copy(self.text_mutation(
            "docs/agent-behaviour.md",
            "Combinations must be honest and complete; the sheet "
            "adds a manual step",
            "Combinations are free-form")), 1)

    def test_behavioural_case_removed_fails(self):
        def mutate(repo):
            path = (repo / "skills/workflow-orchestration/evals/"
                    "cases.json")
            cases = json.loads(path.read_text(encoding="utf-8"))
            cases = [c for c in cases
                     if c["id"] != "corrupt-register-stops"]
            path.write_text(json.dumps(cases, indent=2) + "\n",
                            encoding="utf-8")
        self.assertEqual(self.run_copy(mutate), 1)

    def test_third_party_content_copied_fails(self):
        def mutate(repo):
            folder = (repo / "skills/workflow-orchestration/"
                      "grilling")
            folder.mkdir()
            (folder / "SKILL.md").write_text(
                "Copied third-party skill.\n", encoding="utf-8")
        self.assertEqual(self.run_copy(mutate), 1)

    # Hand edits inside generated blocks, in the forms the old
    # cross-surface checks chased one by one: counts, origins,
    # companion role and vendoring, malformed exception row,
    # hollowed corrupt definition, removable validation-map rows.
    # Byte identity refuses each form without a form reader.

    def test_guide_summary_counts_changed_fails(self):
        self.assertEqual(self.run_copy(self.text_mutation(
            "docs/external-tools.md",
            "nine phase tools and the two explanation sisters "
            "are offered with it and thirty-three more enhancers",
            "eleven phase tools are offered with it and "
            "thirty-three more")), 1)

    def test_guide_origins_licence_changed_fails(self):
        self.assertEqual(self.run_copy(self.text_mutation(
            "docs/external-tools.md",
            "Apache-2.0: StefanoZaghi1987/ClaudeSkills",
            "MIT: StefanoZaghi1987/ClaudeSkills")), 1)

    def test_guide_counts_block_changed_fails(self):
        self.assertEqual(self.run_copy(self.text_mutation(
            "docs/external-tools.md",
            "Declared enhancers: 11 plus 33",
            "Declared enhancers: 11 plus 32")), 1)

    def test_guide_companion_without_vendoring_fails(self):
        self.assertEqual(self.run_copy(self.text_mutation(
            "docs/external-tools.md",
            "proposed in selective installation as vendoring at "
            "the approved pin with licence shown",
            "proposed in selective installation at the approved "
            "pin with licence shown")), 1)

    def test_catalogue_companion_without_vendoring_fails(self):
        self.assertEqual(self.run_copy(self.text_mutation(
            "skills/workflow-orchestration/references/"
            "enhancer-catalogue.md",
            "proposed in selective installation as vendoring at "
            "the approved pin with licence shown",
            "proposed in selective installation at the approved "
            "pin with licence shown")), 1)

    def test_companion_roles_swapped_fails(self):
        def change(item):
            first, second = item["companions"][:2]
            first["role"], second["role"] = \
                second["role"], first["role"]
        self.assertEqual(
            self.run_copy(self.catalog_mutation(change)), 1)

    def test_companion_install_silent_contradiction_fails(self):
        def change(item):
            item["companions"][0]["install"] += (
                " In practice the companion is installed "
                "silently without asking.")
        self.assertEqual(
            self.run_copy(self.catalog_mutation(change)), 1)

    def test_enhancer_layer_changed_fails(self):
        def change(item):
            entry = next(e for e in item["external_enhancers"]
                         if e["id"] == "grilling")
            entry["layer"] = "closing"
        self.assertEqual(
            self.run_copy(self.catalog_mutation(change)), 1)

    def test_exceptions_guide_extra_malformed_row_fails(self):
        self.assertEqual(self.run_copy(self.text_mutation(
            "docs/agent-behaviour.md",
            "Override to record, reapply and re-verify at "
            "every sync |",
            "Override to record, reapply and re-verify at "
            "every sync |\n| Extra exception | a verified "
            "reason long enough | a cost long enough | "
            "fourth column |")), 1)

    def test_corrupt_register_definition_hollowed_fails(self):
        self.assertEqual(self.run_copy(self.text_mutation(
            "docs/installation.md",
            "a `pre_v2_state` or `pre_v3_state` value other "
            "than `null`, `\"unknown\"` or `\"asked\"`, a missing "
            "`pre_v3_state` key in a schema version 3 register, "
            "a missing or wrongly typed `conventions`, "
            "`external_enhancers`, `companions`, `local_overrides` "
            "or `consumers` object, and a record field of the "
            "wrong type",
            "damage judged case by case, a missing "
            "`pre_v3_state` key in a schema version 3 "
            "register")), 1)

    def test_validation_map_row_removed_fails(self):
        # The generated-blocks row is built from its registry entry,
        # so wording the disposition there does not stale this test;
        # removing the row from the generated map must still refuse.
        family, check = next(
            entry for entry in
            build_skills.WORKFLOW_VALIDATION_EXECUTABLE
            if entry[0].startswith("Generated declaration blocks"))
        rows = (
            f"| {family} | {check} |\n",
            "| Description triggers: one trigger per branch, "
            "no duplicated synonyms | Trigger quality is "
            "judgement over wording, not a pattern | Fresh "
            "review of any description change |\n",
            "| " + " | ".join(next(
                entry for entry in
                build_skills.WORKFLOW_VALIDATION_RESIDUAL
                if entry[0].startswith(
                    "Behaviour follows the declaration"))) + " |\n",
            "| Fragment protected | Canonical hash, budget "
            "guard and operative markers for the fragment, its "
            "guide section and the installation protocol; "
            "consent independent from the context convention |\n",
            "| Licence verified at origin at the approved pin "
            "| The validator proves the licence name, the full "
            "pin, the source structure and the generated "
            "identity, not the origin itself | Inventory at "
            "declaration; first use and "
            "any pin change, before the new pin is declared |\n",
            "| Third-party content copied under another name "
            "or pasted into a reference | A name check cannot "
            "prove the provenance of renamed or pasted text | "
            "Fresh review of any skill change; first-use "
            "review of an enhancer |\n",
        )
        for row in rows:
            with self.subTest(row=row[:40]):
                self.assertEqual(self.run_copy(self.text_mutation(
                    "skills/workflow-orchestration/references/"
                    "validation-and-residuals.md", row, "")), 1)

    def test_package_readme_contradiction_fails(self):
        self.assertEqual(self.run_copy(self.text_mutation(
            "README.md",
            "# MuseSkills\n",
            "# MuseSkills\n\nA missing companion key means "
            "never proposed.\n")), 1)

    # Identity-or-form variants: one declaration altered beside a
    # correct one, a row without its closing pipe, a map row losing
    # a cell. Inside a generated block each is a byte difference.

    def test_companion_role_altered_in_one_declaration_fails(self):
        for rel in ("docs/external-tools.md",
                    "skills/workflow-orchestration/references/"
                    "enhancer-catalogue.md"):
            with self.subTest(rel=rel):
                self.assertEqual(self.run_copy(self.text_mutation(
                    rel, "| `claudeharness` | software-workflow "
                    "companion |",
                    "| `claudeharness` | documentation "
                    "companion |")), 1)

    def test_exceptions_extra_row_without_closing_pipe_fails(self):
        anchor = ("Override to record, reapply and re-verify at "
                  "every sync |")
        extra = ("| Extra exception | a verified reason long "
                 "enough | a cost long enough")
        for rel, row in (
                ("docs/agent-behaviour.md", extra),
                ("docs/agent-behaviour.md", "  " + extra),
                ("skills/workflow-orchestration/references/"
                 "declared-exceptions.md", extra)):
            with self.subTest(rel=rel, row=row[:20]):
                self.assertEqual(self.run_copy(self.text_mutation(
                    rel, anchor, anchor + "\n" + row)), 1)

    def test_validation_map_row_loses_expected_cell_fails(self):
        rel = ("skills/workflow-orchestration/references/"
               "validation-and-residuals.md")
        residual = ("| Description triggers: one trigger per "
                    "branch, no duplicated synonyms | Trigger "
                    "quality is judgement over wording, not a "
                    "pattern | Fresh review of any description "
                    "change |\n")
        mutations = (
            # Review cell removed from a residual row.
            (residual, residual.replace(
                " | Fresh review of any description change", "")),
            # Review cell emptied, form kept.
            (residual, residual.replace(
                "Fresh review of any description change", "")),
            # Check cell removed from an executable row.
            ("| Fragment protected | Canonical hash, budget "
             "guard and operative markers for the fragment, its "
             "guide section and the installation protocol; "
             "consent independent from the context convention "
             "|\n", "| Fragment protected |\n"),
        )
        for old, new in mutations:
            with self.subTest(row=old[:40]):
                self.assertEqual(self.run_copy(
                    self.text_mutation(rel, old, new)), 1)


class GeneratedDeclarationTests(unittest.TestCase):
    """The new proof perimeter, exercised directly on a real copy.

    Structure of the single source, byte identity of the marked
    generated blocks in live text, marker discipline, cases and
    tripwire. Prose meaning stays declared residual, so no test
    here plants a reformulated contradiction and expects refusal.
    """

    def copy_repo(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        repo = tmp / "repo"
        shutil.copytree(
            ROOT, repo,
            ignore=shutil.ignore_patterns(
                ".git", "__pycache__", "dist", "*.pyc"))
        return repo

    def check(self, repo):
        original = build_skills.ROOT
        try:
            build_skills.ROOT = repo
            errors = []
            build_skills.check_workflow_declarations(errors)
            return errors
        finally:
            build_skills.ROOT = original

    def sync(self, repo, check=False):
        import contextlib
        import io
        original = build_skills.ROOT
        try:
            build_skills.ROOT = repo
            with contextlib.redirect_stdout(io.StringIO()):
                return build_skills.sync_declarations(check=check)
        finally:
            build_skills.ROOT = original

    def mutate_text(self, repo, rel, old, new):
        path = repo / rel
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text, rel)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def test_governed_set_named_in_map_guide_and_residual(self):
        # The tripwire claim names exactly the governed set the
        # scan assembles from its one constant; the guide points
        # at the map instead of claiming its own prose, and the
        # unscanned readable surfaces are named as residual.
        validation = (ROOT / "skills/workflow-orchestration/"
                      "references/validation-and-residuals.md"
                      ).read_text(encoding="utf-8")
        for kind, label in build_skills.WORKFLOW_GOVERNED_SURFACES:
            with self.subTest(kind=kind, label=label):
                self.assertIn(label, validation)
        for unscanned in (
                "docs/workflow-orchestration.md outside its "
                "changed-rule manifest",
                "skills/README.md", "docs/README.md",
                "provenance/workflow-orchestration/README.md",
                "catalog item descriptions"):
            with self.subTest(unscanned=unscanned):
                self.assertIn(unscanned, validation)
        guide = (ROOT / "docs/workflow-orchestration.md").read_text(
            encoding="utf-8")
        self.assertIn(
            "governed surfaces named in the [validation map]"
            "(../skills/workflow-orchestration/references/"
            "validation-and-residuals.md)", guide)
        self.assertIn(
            "including this guide outside its changed-rule "
            "manifest, are not scanned", guide)

    def test_hand_edit_inside_block_any_form_refuses(self):
        catalogue = ("skills/workflow-orchestration/references/"
                     "enhancer-catalogue.md")
        validation = ("skills/workflow-orchestration/references/"
                      "validation-and-residuals.md")
        mutations = (
            # Signal row without its initial pipe, inside the block.
            (catalogue, "| `grilling` |", "`grilling` |"),
            # Companion licence altered in one block only.
            ("docs/external-tools.md",
             "| `repository root` | Apache-2.0 |",
             "| `repository root` | MIT |"),
            # Companion path altered in one block only.
            (catalogue, "| `skills/plan-run` | Apache-2.0 |",
             "| `skills/other` | Apache-2.0 |"),
            # Map family renamed into a prefix that negates it.
            (validation, "| Fragment protected |",
             "| Fragment protected, not really |"),
            # Exceptions copy row altered in the guide block.
            ("docs/agent-behaviour.md",
             "Combinations must be honest and complete",
             "Combinations are free-form"),
            # Block hidden in an HTML comment, bytes otherwise exact.
            ("docs/external-tools.md",
             "<!-- generated-declaration:workflow-counts:start -->",
             "<!--\n<!-- generated-declaration:workflow-counts:"
             "start -->"),
            # Block hidden in a code fence.
            (validation,
             "<!-- generated-declaration:validation-map:start -->",
             "```\n<!-- generated-declaration:validation-map:"
             "start -->"),
            # Duplicated block appended to its own surface.
            ("docs/agent-behaviour.md",
             "<!-- generated-declaration:declared-exceptions:end -->",
             "<!-- generated-declaration:declared-exceptions:end -->"
             "\n<!-- generated-declaration:declared-exceptions:"
             "start -->\ncopy\n"
             "<!-- generated-declaration:declared-exceptions:end -->"),
            # Missing marker pair.
            ("docs/external-tools.md",
             "<!-- generated-declaration:companions:start -->\n", ""),
            # Marker outside its designated surface.
            ("README.md", "# MuseSkills\n",
             "# MuseSkills\n\n<!-- generated-declaration:companions:"
             "start -->\n"),
        )
        for rel, old, new in mutations:
            with self.subTest(rel=rel, old=old[:40]):
                repo = self.copy_repo()
                self.assertEqual(self.check(repo), [])
                self.mutate_text(repo, rel, old, new)
                self.assertTrue(self.check(repo), rel)

    def test_source_change_refuses_until_regenerated_then_idempotent(self):
        repo = self.copy_repo()
        catalog_path = repo / "catalog.json"
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        item = next(i for i in catalog["items"]
                    if i["id"] == "workflow-orchestration")
        item["companions"][0]["approved_pin"] = "1" * 40
        grilling = next(e for e in item["external_enhancers"]
                        if e["id"] == "grilling")
        grilling["signal"] = "a decision that must be attacked first"
        catalog_path.write_text(
            json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
        self.assertTrue(self.check(repo))
        self.assertEqual(self.sync(repo, check=True), 1)
        self.assertEqual(self.sync(repo), 0)
        self.assertEqual(self.check(repo), [])
        for rel in ("docs/external-tools.md",
                    "skills/workflow-orchestration/references/"
                    "enhancer-catalogue.md"):
            self.assertIn("1" * 40,
                          (repo / rel).read_text(encoding="utf-8"))
        self.assertIn(
            "a decision that must be attacked first",
            (repo / "skills/workflow-orchestration/references/"
             "enhancer-catalogue.md").read_text(encoding="utf-8"))
        before = {
            rel: (repo / rel).read_bytes()
            for _name, rel, _source in
            build_skills.GENERATED_DECLARATIONS}
        self.assertEqual(self.sync(repo), 0)
        self.assertEqual(self.sync(repo, check=True), 0)
        self.assertEqual(before, {
            rel: (repo / rel).read_bytes()
            for _name, rel, _source in
            build_skills.GENERATED_DECLARATIONS})

    def test_sync_refuses_missing_marker_without_partial_writes(self):
        repo = self.copy_repo()
        self.mutate_text(
            repo, "docs/external-tools.md",
            "Declared enhancers: 11 plus 33",
            "Declared enhancers: 11 plus 32")
        stale = (repo / "docs/external-tools.md").read_bytes()
        self.mutate_text(
            repo, "docs/agent-behaviour.md",
            "<!-- generated-declaration:declared-exceptions:start -->"
            "\n", "")
        self.assertEqual(self.sync(repo), 1)
        self.assertEqual(
            (repo / "docs/external-tools.md").read_bytes(), stale)
        # A stale block hidden in a fence is not blessed either.
        repo = self.copy_repo()
        self.mutate_text(
            repo, "docs/external-tools.md",
            "<!-- generated-declaration:workflow-counts:start -->",
            "```\n<!-- generated-declaration:workflow-counts:"
            "start -->")
        self.mutate_text(
            repo, "docs/external-tools.md",
            "Declared enhancers: 11 plus 33",
            "Declared enhancers: 11 plus 32")
        hidden = (repo / "docs/external-tools.md").read_bytes()
        self.assertEqual(self.sync(repo), 1)
        self.assertEqual(
            (repo / "docs/external-tools.md").read_bytes(), hidden)

    def test_incomplete_or_unsound_source_declaration_refuses(self):
        changes = (
            lambda e: e.pop("signal"),
            lambda e: e.pop("artefact"),
            lambda e: e.update(non_use="x"),
            lambda e: e.update(signal="a signal | with a pipe"),
            lambda e: e.update(artefact=""),
        )
        for change in changes:
            with self.subTest(change=change):
                repo = self.copy_repo()
                catalog_path = repo / "catalog.json"
                catalog = json.loads(
                    catalog_path.read_text(encoding="utf-8"))
                item = next(i for i in catalog["items"]
                            if i["id"] == "workflow-orchestration")
                entry = next(e for e in item["external_enhancers"]
                             if e["id"] == "grilling")
                change(entry)
                catalog_path.write_text(
                    json.dumps(catalog, indent=2) + "\n",
                    encoding="utf-8")
                self.assertTrue(self.check(repo))
                self.assertEqual(self.sync(repo), 1)

    def hide_block_beside_live_duplicate(self, repo, rel,
                                         start_marker, end_marker,
                                         kind):
        """Hide the designated block; duplicate its content live.

        The content copy carries no markers, so only a proof on the
        designated block's own marker pair can refuse: a proof that
        the content exists somewhere live passes this state.
        """
        path = repo / rel
        text = path.read_text(encoding="utf-8")
        start = text.index(start_marker)
        end = text.index(end_marker) + len(end_marker)
        block = text[start:end]
        content = "\n".join(block.splitlines()[2:-1])
        hidden = (f"```\n{block}\n```" if kind == "fence"
                  else f"<!--\n{block}\n-->")
        path.write_text(
            text[:start] + hidden + text[end:]
            + "\n\n" + content + "\n", encoding="utf-8")
        return path.read_bytes()

    def test_hidden_block_beside_live_duplicate_refuses(self):
        # The five forms reproduced at fresh review: counts in the
        # guide hidden in a fence and in a comment, the validation
        # map, the companions reference and the exceptions guide
        # copy hidden in a fence, each beside a live duplicate.
        catalogue = ("skills/workflow-orchestration/references/"
                     "enhancer-catalogue.md")
        validation = ("skills/workflow-orchestration/references/"
                      "validation-and-residuals.md")
        forms = (
            ("workflow-counts", "docs/external-tools.md", "fence"),
            ("workflow-counts", "docs/external-tools.md", "comment"),
            ("validation-map", validation, "fence"),
            ("companions", catalogue, "fence"),
            ("declared-exceptions", "docs/agent-behaviour.md",
             "fence"),
        )
        for name, rel, kind in forms:
            with self.subTest(name=name, rel=rel, kind=kind):
                repo = self.copy_repo()
                self.assertEqual(self.check(repo), [])
                hidden = self.hide_block_beside_live_duplicate(
                    repo, rel,
                    f"<!-- generated-declaration:{name}:start -->",
                    f"<!-- generated-declaration:{name}:end -->",
                    kind)
                # Validator and sync give the same verdict, and
                # sync writes nothing on the hidden state.
                self.assertTrue(self.check(repo), rel)
                self.assertEqual(self.sync(repo, check=True), 1)
                self.assertEqual(self.sync(repo), 1)
                self.assertEqual((repo / rel).read_bytes(), hidden)

    def test_exceptions_source_hidden_refuses(self):
        rel = ("skills/workflow-orchestration/references/"
               "declared-exceptions.md")
        header = "| Exception | Verified reason | Cost |"
        for label, mutate in (
                ("unclosed fence",
                 lambda text: text.replace(
                     header, "```\n" + header, 1)),
                ("closed fence",
                 lambda text: text.replace(
                     header, "```\n" + header, 1) + "```\n"),
                ("comment",
                 lambda text: text.replace(
                     header, "<!--\n" + header, 1))):
            with self.subTest(form=label):
                repo = self.copy_repo()
                self.assertEqual(self.check(repo), [])
                path = repo / rel
                path.write_text(
                    mutate(path.read_text(encoding="utf-8")),
                    encoding="utf-8")
                self.assertTrue(self.check(repo), label)
                self.assertEqual(self.sync(repo, check=True), 1)
                self.assertEqual(self.sync(repo), 1)

    def test_hidden_generated_core_beside_live_duplicate_refuses(self):
        # Generated cores are in the same scope, decided upfront:
        # the same marker-pair proof, not a separate observation.
        repo = self.copy_repo()
        spec = build_skills.CONTEXT_CORE_SPEC
        rel = f"skills/{spec.targets[0]}/SKILL.md"
        self.hide_block_beside_live_duplicate(
            repo, rel, spec.start_marker, spec.end_marker, "fence")
        original = build_skills.ROOT
        try:
            build_skills.ROOT = repo
            errors = []
            build_skills.check_generated_cores(
                errors, sorted((repo / "skills").iterdir()))
            self.assertTrue(
                any("live" in error for error in errors), errors)
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(
                    build_skills.sync_cores(check=True), 1)
        finally:
            build_skills.ROOT = original

    def test_declared_minor_forms_stay_as_declared(self):
        # Dispositioned in the validation map, not left open:
        # near-marker text is inert, a collapsible HTML element
        # keeps the block reachable and live, and sync success is
        # never a validation pass.
        repo = self.copy_repo()
        self.mutate_text(
            repo, "README.md", "# MuseSkills\n",
            "# MuseSkills\n\n"
            "<!-- generated-declaration:companions2:start -->\n"
            "<!-- GENERATED-DECLARATION:companions:start -->\n")
        self.assertEqual(self.check(repo), [])
        repo = self.copy_repo()
        rel = "docs/external-tools.md"
        text = (repo / rel).read_text(encoding="utf-8")
        start_marker = ("<!-- generated-declaration:"
                        "workflow-counts:start -->")
        end_marker = ("<!-- generated-declaration:"
                      "workflow-counts:end -->")
        start = text.index(start_marker)
        end = text.index(end_marker) + len(end_marker)
        (repo / rel).write_text(
            text[:start] + "<details>\n" + text[start:end]
            + "\n</details>" + text[end:], encoding="utf-8")
        self.assertEqual(self.check(repo), [])
        # A shortened companion pin regenerates coherently, and
        # the validator catalog check still refuses it.
        repo = self.copy_repo()
        catalog_path = repo / "catalog.json"
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        item = next(i for i in catalog["items"]
                    if i["id"] == "workflow-orchestration")
        item["companions"][0]["approved_pin"] = "abc123"
        catalog_path.write_text(
            json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
        self.assertEqual(self.sync(repo), 0)
        original = build_skills.ROOT
        try:
            build_skills.ROOT = repo
            errors = []
            build_skills.check_catalog(errors)
            self.assertTrue(
                any("approved_pin" in error for error in errors),
                errors)
        finally:
            build_skills.ROOT = original
