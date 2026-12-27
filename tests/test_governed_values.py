"""Shared live-text cases against both validators; governed surfaces
against the state validator, which is the one that reads them.

The definition lives in
skills/context-handover/references/governed-values.md. The state
validator travels inside the skill and cannot import build_skills,
so this suite executes the same cases against both implementations.
"""

import importlib.util
import json
import unittest
from pathlib import Path

import build_skills

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads(
    (ROOT / "tests/fixtures/governed-values-cases.json").read_text(
        encoding="utf-8"
    )
)
_spec = importlib.util.spec_from_file_location(
    "validate_state",
    ROOT / "skills/context-handover/scripts/validate_state.py",
)
validate_state = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validate_state)


class GovernedValuesSharedCasesTests(unittest.TestCase):
    def test_live_text_cases_match_both_validators(self):
        for case in CASES["live_text"]:
            for name, live in (
                ("build_skills", build_skills.live_text(case["input"])),
                ("validate_state", validate_state._live_state_text(case["input"])),
            ):
                for expected in case["live_contains"]:
                    self.assertIn(expected, live, (case["name"], name))
                for hidden in case["live_excludes"]:
                    self.assertNotIn(hidden, live, (case["name"], name))

    def test_placeholder_cases_match_state_validator(self):
        for case in CASES["placeholder_values"]:
            self.assertEqual(
                validate_state._is_placeholder_value(case["value"]),
                case["placeholder"],
                case,
            )

    def test_marker_exception_is_per_implementation(self):
        text = "<!-- context-core:start -->\ncore\n<!-- context-core:end -->\n"
        self.assertIn("context-core:start", build_skills.live_text(text))
        self.assertNotIn(
            "context-core:start", validate_state._live_state_text(text)
        )

    def test_fence_inside_comment_fails_closed_in_both(self):
        text = "<!--\n~~~\n-->\nlive after\n"
        self.assertNotIn("live after", build_skills.live_text(text))
        self.assertNotIn(
            "live after", validate_state._live_state_text(text)
        )

    def test_placeholder_on_each_governed_surface_rejected(self):
        from tests.test_context_handover import VALID_RETURNS, VALID_STATE

        def planted(old, new):
            assert old in VALID_STATE, old
            return VALID_STATE.replace(old, new, 1)

        unit_line = next(
            line for line in VALID_STATE.splitlines()
            if line.startswith("| U1 |")
        )
        cases = (
            planted("# State: example-run", "# State: TODO"),
            planted("Updated: 15 January 2026", "Updated: TODO"),
            planted(unit_line, "| U1 | done | evidence TODO |"),
            planted("- Open ids: review-verdict-u2", "- Open ids: TODO"),
            planted(
                "- Claim: none",
                "- Claim: id=my id; checkpoint=cp 1; status=claimed; "
                "claimed_at=2026-01-15T10:00:00+01:00; by=chat",
            ),
        )
        for mutated in cases:
            self.assertTrue(validate_state.validate_state(mutated), mutated[:80])
        data = json.loads(json.dumps(VALID_RETURNS))
        data["run_id"] = "example run"
        self.assertTrue(
            validate_state.validate_expected_returns(json.dumps(data))
        )
        legitimate = VALID_STATE + "\nThe TODO: list is empty. Use <b>bold</b>.\n"
        self.assertEqual(validate_state.validate_state(legitimate), [])

    def test_enumerated_surfaces_hidden_in_comment_or_fence_rejected(self):
        import shutil
        import tempfile

        def errors_for(mutate):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                for rel in (
                    "docs/agent-behaviour.md",
                    "docs/context-transparency.md",
                    "docs/README.md",
                    "docs/installation.md",
                ):
                    target = root / rel
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(ROOT / rel, target)
                mutate(root)
                original = build_skills.ROOT
                build_skills.ROOT = root
                try:
                    errors = []
                    build_skills.check_context_transparency(errors)
                    return errors
                finally:
                    build_skills.ROOT = original

        self.assertEqual(errors_for(lambda root: None), [])

        def wrap(root, rel, needle, wrapper):
            path = root / rel
            text = path.read_text(encoding="utf-8")
            assert needle in text, needle
            path.write_text(text.replace(needle, wrapper.format(needle), 1))

        cases = (
            ("docs/installation.md", "**Never proposed**", "<!--\n{}\n-->"),
            ("docs/installation.md", "**Never proposed**", "~~~~\n{}\n~~~~"),
            ("docs/installation.md", "show me exactly the fragment",
             "<!--\n{}\n-->"),
            ("docs/README.md", "context-transparency.md", "<!-- {} -->"),
        )
        for rel, needle, wrapper in cases:
            errors = errors_for(lambda root, r=rel, n=needle, w=wrapper: wrap(root, r, n, w))
            self.assertTrue(errors, (rel, needle, wrapper))

        def wrap_fragment(root):
            path = root / "docs/agent-behaviour.md"
            text = path.read_text(encoding="utf-8")
            start = text.index(build_skills.CONTEXT_FRAGMENT_START)
            end = text.index(build_skills.CONTEXT_FRAGMENT_END) + len(
                build_skills.CONTEXT_FRAGMENT_END
            )
            path.write_text(text[:start] + "<!--\n" + text[start:end] + "\n-->" + text[end:])

        self.assertTrue(errors_for(wrap_fragment))

    def test_updated_placeholder_after_separator_rejected(self):
        from tests.test_context_handover import VALID_STATE

        for new in (
            "Updated: 15 January 2026, U1 done · Plan: <plan pointer> · Branch: <branch>",
            "Updated: 15 January 2026 · TODO fill pointers",
        ):
            old = next(
                line for line in VALID_STATE.splitlines()
                if line.startswith("Updated:")
            )
            mutated = VALID_STATE.replace(old, new, 1)
            self.assertTrue(validate_state.validate_state(mutated), new)

    def test_hidden_enumerated_surfaces_rejected(self):
        import shutil
        import tempfile

        def with_root(files, check):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                for rel in files:
                    target = root / rel
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(ROOT / rel, target)
                original = build_skills.ROOT
                original_skills = build_skills.SKILLS_DIR
                build_skills.ROOT = root
                build_skills.SKILLS_DIR = root / "skills"
                try:
                    return check(root)
                finally:
                    build_skills.ROOT = original
                    build_skills.SKILLS_DIR = original_skills

        def wrap(root, rel, needle):
            path = root / rel
            text = path.read_text(encoding="utf-8")
            assert needle in text, needle
            path.write_text(text.replace(needle, "<!--\n" + needle + "\n-->", 1))

        # Context-handover procedure hidden.
        files = ("skills/context-handover/SKILL.md",)
        errors = with_root(files, lambda root: (
            wrap(root, files[0], "## Watchdog"),
            build_skills.check_context_transparency(e := []), e)[2])
        self.assertTrue(errors)
        # Output core hidden in a skill.
        core = build_skills.extract_output_core(
            (ROOT / "skills/explain-clearly/SKILL.md").read_text()
        )
        errors = []
        build_skills.check_one_core(
            errors, "x/SKILL.md", "<!--\n" + core + "\n-->", core
        )
        self.assertTrue(errors)
        # Skill README, WORKFLOW, PR template, delivery hidden.
        for rel, needle, check in (
            ("skills/context-handover/README.md", "Portability",
             lambda: build_skills.check_skills([])),
            ("WORKFLOW.md", "classified loss inventory",
             lambda: build_skills.check_generalisation_method([])),
            (".github/pull_request_template.md", "Classified loss inventory",
             lambda: build_skills.check_generalisation_method([])),
        ):
            def run(root, rel=rel, needle=needle, check=check):
                wrap(root, rel, needle)
                errors = []
                check.__wrapped__ if False else None
                if "check_skills" in check.__code__.co_names:
                    build_skills.check_skills(errors)
                else:
                    build_skills.check_generalisation_method(errors, [])
                return errors
            self.assertTrue(with_root((rel,), run), rel)

    def test_marker_prefix_comment_does_not_hide_copyable(self):
        hidden = "<!-- context-transparency:start show me exactly the fragment -->"
        self.assertNotIn("show me exactly", build_skills.copyable_text(hidden))
        exact = "<!-- context-transparency:start -->\nfragment\n<!-- context-transparency:end -->"
        self.assertIn("fragment", build_skills.copyable_text(exact))
        nested = "<!-- Generated from x <!-- --> MARKER -->"
        self.assertNotIn("MARKER", build_skills.live_text(nested))

    def test_nested_comment_and_missing_inventoried_files(self):
        wrapped = "<!-- <!-- --> Status: version 1.0.0 -->"
        self.assertNotIn("Status", build_skills.live_text(wrapped))
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "spaces" / "demo").mkdir(parents=True)
            (root / "automations" / "repository-watch").mkdir(parents=True)
            original = build_skills.ROOT
            build_skills.ROOT = root
            try:
                errors = []
                build_skills.check_delivery_surfaces(errors)
                self.assertTrue(any("missing README" in e for e in errors), errors)
            finally:
                build_skills.ROOT = original


if __name__ == "__main__":
    unittest.main()
