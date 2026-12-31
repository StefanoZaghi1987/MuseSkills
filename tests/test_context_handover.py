"""Tests for the context-handover state validator.

Negative cases plant one defect at a time in a valid state and assert
the substitution really happened before asserting rejection, so a
renamed string cannot turn a negative case into a silent pass.
"""

import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_module(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validate_state = load_module(
    "validate_state", "skills/context-handover/scripts/validate_state.py"
)
detect_watchdog = load_module(
    "detect_watchdog", "skills/context-handover/scripts/detect_watchdog.py"
)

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


def planted(original, old, new):
    mutated = original.replace(old, new, 1)
    assert mutated != original, f"planted defect did not apply: {old!r}"
    return mutated


class ValidateStateTests(unittest.TestCase):
    def test_valid_state_ledger_and_returns_pass(self):
        returns_text = json.dumps(VALID_RETURNS)
        data, errors = validate_state.parse_expected_returns(returns_text)
        self.assertEqual(errors, [])
        self.assertEqual(
            validate_state.validate_state(
                VALID_STATE, returns_data=data,
                structured_data=json.loads(json.dumps(VALID_STRUCTURED)),
            ),
            [],
        )
        self.assertEqual(validate_state.validate_ledger(VALID_LEDGER), [])
        self.assertEqual(validate_state.validate_expected_returns(returns_text), [])

    def test_done_without_check_result_rejected(self):
        mutated = planted(
            VALID_STATE, "unit tests green, fresh review passed", ""
        )
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("without a check result" in e for e in errors))

    def test_empty_next_step_rejected(self):
        mutated = planted(
            VALID_STATE, "**Next step:** U2, the next unit.", "**Next step:**"
        )
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("next step" in e for e in errors))

    def test_missing_approvals_section_rejected(self):
        mutated = planted(VALID_STATE, "## Approvals", "## Consent")
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("Approvals" in e for e in errors))

    def test_approvals_without_still_required_rejected(self):
        mutated = planted(
            VALID_STATE,
            "- Still required: merge; release",
            "Merge and release later.",
        )
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("still required" in e for e in errors))

    def test_placeholder_rejected(self):
        mutated = planted(VALID_STATE, "**Next step:** U2, the next unit.", "**Next step:** <next unit>")
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("placeholder" in e for e in errors))

    def test_unknown_unit_state_rejected(self):
        mutated = planted(VALID_STATE, "| U2 | not started |", "| U2 | pending |")
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("unknown state" in e for e in errors))

    def test_missing_section_rejected(self):
        mutated = planted(VALID_STATE, "## Rules that hold", "## Notes")
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("Rules that hold" in e for e in errors))

    def test_expect_commit_freshness(self):
        self.assertEqual(
            validate_state.validate_state(VALID_STATE, expect_commit="abc1234"),
            [],
        )
        errors = validate_state.validate_state(
            VALID_STATE, expect_commit="def5678"
        )
        self.assertTrue(any("expected commit" in e for e in errors))

    def test_ledger_defects_rejected(self):
        mutated = planted(VALID_LEDGER, "| measurement |", "| guess |")
        errors = validate_state.validate_ledger(mutated)
        self.assertTrue(any("unknown event" in e for e in errors))
        mutated = planted(VALID_LEDGER, "2026-01-15 09:30", "yesterday")
        errors = validate_state.validate_ledger(mutated)
        self.assertTrue(any("malformed" in e for e in errors))
        self.assertTrue(validate_state.validate_ledger(""))

    def test_done_malformed_two_cell_row_rejected(self):
        mutated = planted(
            VALID_STATE,
            "| U1 | done | unit tests green, fresh review passed |",
            "| U1 | done |",
        )
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("malformed" in e for e in errors))

    def test_done_dash_only_check_result_rejected(self):
        for filler in ("—", "–", "n/a", "none"):
            mutated = planted(
                VALID_STATE, "unit tests green, fresh review passed", filler
            )
            errors = validate_state.validate_state(mutated)
            self.assertTrue(
                any("without a check result" in e for e in errors), filler
            )

    def test_threshold_comparison_is_not_a_placeholder(self):
        mutated = planted(
            VALID_STATE,
            "readings are estimates.",
            "keep occupancy < 70% and > 30%; the TODO list is empty.",
        )
        self.assertEqual(validate_state.validate_state(mutated), [])

    def test_true_placeholder_markers_still_rejected(self):
        for filler in ("<next unit>", "TODO: decide", "[TBD]"):
            mutated = planted(VALID_STATE, "**Next step:** U2, the next unit.", f"**Next step:** {filler}")
            errors = validate_state.validate_state(mutated)
            self.assertTrue(any("placeholder" in e for e in errors), filler)

    def test_negated_approvals_rejected(self):
        mutated = planted(
            VALID_STATE,
            "- Given: plan approved\n- Still required:",
            "Not given: plan. Not still required:",
        )
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("approvals given" in e for e in errors))
        self.assertTrue(any("still required" in e for e in errors))

    def test_ledger_impossible_date_rejected(self):
        mutated = planted(VALID_LEDGER, "2026-01-15 09:30", "2026-99-99 99:99")
        errors = validate_state.validate_ledger(mutated)
        self.assertTrue(any("impossible date" in e for e in errors))

    def test_expect_commit_must_be_last_verified(self):
        mutated = planted(
            VALID_STATE,
            "readings are estimates.",
            "readings are estimates; def5678 was verified long ago.",
        )
        errors = validate_state.validate_state(
            mutated, expect_commit="def5678"
        )
        self.assertTrue(any("expected commit" in e for e in errors))

    def test_automatic_resume_without_approval_scope_rejected(self):
        mutated = planted(
            VALID_STATE, "- Policy: announce-and-ask",
            "- Policy: automatic-approved-run",
        )
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("approved run scope" in e for e in errors))

    def test_manual_resume_with_armed_watchdog_rejected(self):
        mutated = planted(
            VALID_STATE, "- Policy: announce-and-ask", "- Policy: manual"
        )
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("manual resumption" in e for e in errors))

    def test_watchdog_without_expiry_rejected(self):
        mutated = planted(
            VALID_STATE,
            "- Watchdog: armed; mode=hook; id=example-run; poll every 60 seconds; armed_at "
            "2026-01-15T09:30:00+01:00; expires 2026-01-16T09:30:00+01:00",
            "- Watchdog: armed",
        )
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("mode=<hook|cron|manual-declared>" in e for e in errors))

    def test_resume_claim_malformed_rejected(self):
        mutated = planted(VALID_STATE, "- Claim: none", "- Claim: taken")
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("idempotent" in e for e in errors))

    def test_expected_returns_summary_mismatch_rejected(self):
        mutated = planted(
            VALID_STATE, "- Open ids: review-verdict-u2", "- Open ids: none"
        )
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("open count disagrees" in e for e in errors))
        data, parse_errors = validate_state.parse_expected_returns(
            json.dumps(VALID_RETURNS)
        )
        self.assertEqual(parse_errors, [])
        errors = validate_state.validate_state(mutated, returns_data=data)
        self.assertTrue(any("structured register" in e for e in errors))

    def test_expected_returns_register_defects_rejected(self):
        defects = []
        duplicate = json.loads(json.dumps(VALID_RETURNS))
        duplicate["entries"].append(dict(duplicate["entries"][0]))
        defects.append((duplicate, "duplicate id"))
        duplicate_key = json.loads(json.dumps(VALID_RETURNS))
        second = dict(duplicate_key["entries"][0])
        second["id"] = "other-return"
        duplicate_key["entries"].append(second)
        defects.append((duplicate_key, "duplicate idempotency_key"))
        bad_dates = json.loads(json.dumps(VALID_RETURNS))
        bad_dates["entries"][0]["expiry_at"] = "2026-01-15T10:00:00+01:00"
        defects.append((bad_dates, "expiry_at is before expected_by"))
        no_timezone = json.loads(json.dumps(VALID_RETURNS))
        no_timezone["entries"][0]["expected_by"] = "2026-01-15T16:00:00"
        defects.append((no_timezone, "with timezone"))
        received_without_evidence = json.loads(json.dumps(VALID_RETURNS))
        received_without_evidence["entries"][0]["status"] = "received"
        received_without_evidence["entries"][0]["received_at"] = (
            "2026-01-15T15:00:00+01:00"
        )
        defects.append((received_without_evidence, "needs evidence"))
        unknown_field = json.loads(json.dumps(VALID_RETURNS))
        unknown_field["entries"][0]["surprise"] = True
        defects.append((unknown_field, "fields must be exactly"))
        for data, message in defects:
            errors = validate_state.validate_expected_returns(json.dumps(data))
            self.assertTrue(any(message in e for e in errors), (message, errors))
        self.assertTrue(validate_state.validate_expected_returns("not json"))

    def test_ledger_resume_return_watchdog_events_pass(self):
        ledger = VALID_LEDGER + (
            "2026-01-15 16:00 | return | coordinator | "
            "review-verdict-u2 received, evidence in state\n"
            "2026-01-16 09:30 | resume | coordinator | "
            "announce-and-ask, claim recorded\n"
        )
        self.assertEqual(validate_state.validate_ledger(ledger), [])

    def test_empty_resume_contract_and_approval_values_rejected(self):
        mutations = (
            ("- Policy: announce-and-ask", "- Policy:", "Policy"),
            ("- Approval scope: none", "- Approval scope:", "Approval scope"),
            (
                "- Watchdog: armed; mode=hook; id=example-run; poll every 60 seconds; armed_at "
                "2026-01-15T09:30:00+01:00; expires 2026-01-16T09:30:00+01:00",
                "- Watchdog:",
                "Watchdog",
            ),
            ("- Claim: none", "- Claim:", "Claim"),
        )
        for old, new, label in mutations:
            mutated = planted(VALID_STATE, old, new)
            errors = validate_state.validate_state(mutated)
            self.assertTrue(
                any(label in e and "empty" in e for e in errors),
                (label, errors),
            )
        mutated = planted(
            VALID_STATE,
            "- Given: plan approved\n- Still required: merge; release",
            "- Given:\n- Still required:",
        )
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("approvals given" in e for e in errors))
        self.assertTrue(any("still required" in e for e in errors))

    def test_expected_returns_temporal_relations_rejected(self):
        defects = []
        expected_early = json.loads(json.dumps(VALID_RETURNS))
        expected_early["entries"][0]["expected_by"] = (
            "2026-01-15T10:00:00+01:00"
        )
        defects.append((expected_early, "expected_by is before created_at"))
        received_early = json.loads(json.dumps(VALID_RETURNS))
        received_early["entries"][0]["status"] = "received"
        received_early["entries"][0]["received_at"] = (
            "2026-01-15T10:00:00+01:00"
        )
        received_early["entries"][0]["evidence"] = "fictional report"
        defects.append((received_early, "received_at is before created_at"))
        updated_early = json.loads(json.dumps(VALID_RETURNS))
        updated_early["updated_at"] = "2026-01-15T10:00:00+01:00"
        defects.append((updated_early, "updated_at is before created_at"))
        for data, message in defects:
            errors = validate_state.validate_expected_returns(json.dumps(data))
            self.assertTrue(any(message in e for e in errors), (message, errors))

    def test_placeholder_approvals_scope_and_claim_subfields_rejected(self):
        cases = (
            ("- Given: plan approved", "- Given: TODO", "approvals given"),
            ("- Still required: merge; release",
             "Still required: TODO.", "still required"),
            ("- Approval scope: none", "- Approval scope: TODO",
             "approval scope is a placeholder"),
            ("- Claim: none",
             "- Claim: id= ; checkpoint= ; status=claimed; "
             "claimed_at=2026-01-15T10:00:00+01:00; by=x",
             "resume claim id"),
        )
        for old, new, message in cases:
            errors = validate_state.validate_state(planted(VALID_STATE, old, new))
            self.assertTrue(any(message in e for e in errors), (message, errors))

    def test_duplicate_singleton_state_fields_rejected(self):
        scope = next(
            line for line in VALID_STATE.splitlines()
            if line.startswith("**Scope:**")
        )
        cases = (
            (scope, scope + "\n\n**Scope:** opposite scope.", "Scope"),
            ("**Next step:** U2, the next unit.", "**Next step:** U2, the next unit.\n\n**Next step:** other.",
             "Next step"),
            ("- Given: plan approved\n- Still required: merge; release",
             "- Given: plan approved\n- Still required: merge; release\n"
             "- Given: nothing\n- Still required: nothing",
             "Given duplicated"),
            ("## Approvals", "## Approvals\n\n## Approvals", "section duplicated"),
        )
        for old, new, message in cases:
            errors = validate_state.validate_state(planted(VALID_STATE, old, new))
            self.assertTrue(any(message in e for e in errors), (message, errors))

    def test_expected_return_still_expected_after_expiry_rejected(self):
        data = json.loads(json.dumps(VALID_RETURNS))
        data["updated_at"] = "2028-01-01T00:00:00+01:00"
        data["entries"][0]["last_checked_at"] = "2027-06-01T00:00:00+01:00"
        errors = validate_state.validate_expected_returns(json.dumps(data))
        self.assertTrue(any("still expected after expiry" in e for e in errors))

    def test_watchdog_cadence_armed_time_and_past_expiry_rejected(self):
        from datetime import datetime, timezone
        now = datetime(2026, 12, 27, tzinfo=timezone.utc)
        cases = (
            ("- Watchdog: armed; mode=hook; id=example-run; poll every 60 seconds", "- Watchdog: armed; mode=hook; id=example-run; poll every 999999 seconds",
             "cadence exceeds"),
            ("- Watchdog: armed; mode=hook; id=example-run; poll every 60 seconds; armed_at 2026-01-15T09:30:00+01:00; expires 2026-01-16T09:30:00+01:00",
             "- Watchdog: armed; mode=hook; id=example-run; poll every 60 seconds; armed_at 2026-01-15T09:30:00+01:00; expires 2026-02-16T09:30:00+01:00", "armed time exceeds"),
            ("- Watchdog: armed; mode=hook; id=example-run; poll every 60 seconds; armed_at 2026-01-15T09:30:00+01:00; expires 2026-01-16T09:30:00+01:00",
             "- Watchdog: armed; mode=hook; id=example-run; poll every 60 seconds; armed_at 2020-01-01T00:00:00+00:00; expires 2020-01-02T00:00:00+00:00", "already past"),
        )
        for old, new, message in cases:
            errors = validate_state.validate_state(
                planted(VALID_STATE, old, new), now=now
            )
            self.assertTrue(any(message in e for e in errors), (message, errors))

    def test_none_approvals_legitimate_todo_and_empty_rejected(self):
        ok = planted(
            VALID_STATE,
            "- Given: plan approved\n- Still required: merge; release",
            "- Given: none\n- Still required: none",
        )
        self.assertEqual(validate_state.validate_state(ok), [])
        for value in ("TODO.", "."):
            bad = planted(
                VALID_STATE,
                "- Still required: merge; release",
                f"Still required: {value}",
            )
            errors = validate_state.validate_state(bad)
            self.assertTrue(any("still required" in e for e in errors))

    def test_resume_contract_only_in_multiline_comment_rejected(self):
        start = VALID_STATE.index("## Resume contract")
        end = VALID_STATE.index("## Expected returns")
        section = VALID_STATE[start:end]
        mutated = VALID_STATE[:start] + "## Resume contract\n\n<!--\n" + section.split("\n", 1)[1] + "-->\n\n" + VALID_STATE[end:]
        assert mutated != VALID_STATE
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("Resume contract" in e for e in errors), errors)

    def test_register_temporal_coherence_against_validation_time(self):
        from datetime import datetime, timezone
        now = datetime(2026, 12, 27, tzinfo=timezone.utc)
        stale = json.loads(json.dumps(VALID_RETURNS))
        errors = validate_state.validate_expected_returns(
            json.dumps(stale), now=now
        )
        self.assertTrue(any("validation time" in e for e in errors), errors)
        future = json.loads(json.dumps(VALID_RETURNS))
        future["updated_at"] = "2027-06-01T00:00:00+01:00"
        errors = validate_state.validate_expected_returns(
            json.dumps(future), now=now
        )
        self.assertTrue(any("in the future" in e for e in errors), errors)
        early_expired = json.loads(json.dumps(VALID_RETURNS))
        early_expired["entries"][0]["status"] = "expired"
        errors = validate_state.validate_expected_returns(
            json.dumps(early_expired)
        )
        self.assertTrue(any("expired before expiry" in e for e in errors), errors)
        late_received = json.loads(json.dumps(VALID_RETURNS))
        late_received["entries"][0]["status"] = "received"
        late_received["entries"][0]["received_at"] = "2026-01-20T00:00:00+01:00"
        late_received["entries"][0]["evidence"] = "late fictional report"
        late_received["updated_at"] = "2026-01-20T01:00:00+01:00"
        late_received["entries"][0]["last_checked_at"] = "2026-01-20T01:00:00+01:00"
        late_received["entries"][0]["claim"] = {
            "by": "coordinator chat",
            "claimed_at": "2026-01-20T00:30:00+01:00",
            "idempotency_key": "example-run:review-verdict-u2:u1",
        }
        self.assertEqual(
            validate_state.validate_expected_returns(
                json.dumps(late_received), now=now
            ),
            [],
        )

    def test_register_placeholders_open_ids_and_units_rejected(self):
        data = json.loads(json.dumps(VALID_RETURNS))
        data["entries"][0]["origin"] = "TODO"
        errors = validate_state.validate_expected_returns(json.dumps(data))
        self.assertTrue(any("placeholder" in e for e in errors), errors)
        mutated = planted(
            VALID_STATE, "- Open ids: review-verdict-u2",
            "- Open ids: none, review-verdict-u2",
        )
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("mixes none" in e for e in errors), errors)
        unit_line = next(
            line for line in VALID_STATE.splitlines()
            if line.startswith("| U1 |")
        )
        mutated = planted(VALID_STATE, unit_line, unit_line + "\n" + unit_line)
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("duplicated unit" in e for e in errors), errors)

    def test_tilde_and_long_fences_hide_quoted_state(self):
        quoted = "~~~\n" + VALID_STATE + "\n~~~\n"
        errors = validate_state.validate_state(quoted)
        self.assertTrue(any("title" in e for e in errors), errors)
        nested = (
            VALID_STATE
            + "\n````\n~~~\n**Scope:** quoted example.\n~~~\n````\n"
        )
        self.assertEqual(validate_state.validate_state(nested), [])
        legitimate = VALID_STATE + "\n~~~text\nexample\n~~~\n"
        self.assertEqual(validate_state.validate_state(legitimate), [])

    def test_none_yet_and_template_placeholders_rejected_where_not_declared(self):
        cases = (
            ("- Policy: announce-and-ask", "- Policy: automatic-approved-run"),
        )
        automatic = planted(VALID_STATE, *cases[0])
        automatic = planted(
            automatic, "- Approval scope: none", "- Approval scope: none yet"
        )
        errors = validate_state.validate_state(automatic)
        self.assertTrue(any("approval scope" in e or "approved run scope" in e for e in errors), errors)
        for old, new, message in (
            ("- Trigger: user asks to continue or an expected return expires",
             "- Trigger: none yet", "trigger is empty"),
            ("- Register: expected-returns.json", "- Register: none yet",
             "register pointer is empty"),
            ("- Claim: none",
             "- Claim: id=none yet; checkpoint=none yet; status=claimed; "
             "claimed_at=2026-01-15T10:00:00+01:00; by=none yet",
             "resume claim id"),
        ):
            errors = validate_state.validate_state(planted(VALID_STATE, old, new))
            self.assertTrue(any(message in e for e in errors), (message, errors))
        scope = next(
            line for line in VALID_STATE.splitlines()
            if line.startswith("**Scope:**")
        )
        errors = validate_state.validate_state(
            planted(VALID_STATE, scope, "**Scope:** <what this run covers, or none>.")
        )
        self.assertTrue(any("placeholder" in e for e in errors), errors)
        threshold = planted(
            VALID_STATE, scope,
            "**Scope:** guardrail below < 70% of trigger stays green.",
        )
        self.assertEqual(validate_state.validate_state(threshold), [])

    def test_register_identity_evidence_and_json_shape_rejected(self):
        data = json.loads(json.dumps(VALID_RETURNS))
        data["run_id"] = "TODO"
        errors = validate_state.validate_expected_returns(json.dumps(data))
        self.assertTrue(any("run_id" in e for e in errors), errors)
        data = json.loads(json.dumps(VALID_RETURNS))
        data["entries"][0]["status"] = "expired"
        data["entries"][0]["evidence"] = "TODO"
        data["updated_at"] = "2026-01-20T00:00:00+01:00"
        errors = validate_state.validate_expected_returns(json.dumps(data))
        self.assertTrue(any("evidence" in e for e in errors), errors)
        duplicate = json.dumps(VALID_RETURNS).replace(
            '"run_id":', '"run_id": "x", "run_id":', 1
        )
        errors = validate_state.validate_expected_returns(duplicate)
        self.assertTrue(any("duplicate JSON key" in e for e in errors), errors)
        data = json.loads(json.dumps(VALID_RETURNS))
        data["schema_version"] = 1.0
        errors = validate_state.validate_expected_returns(json.dumps(data))
        self.assertTrue(any("schema_version" in e for e in errors), errors)

    def test_placeholder_semantics_cover_every_governed_value(self):
        register_cases = (
            ("origin", "<origin>"), ("return_to", "<destination>"),
            ("id", "<id>"), ("id", "TODO"), ("id", "has space"),
            ("idempotency_key", "<key>"), ("idempotency_key", "TODO-x"),
            ("origin", "fill TODO"),
        )
        for field, value in register_cases:
            data = json.loads(json.dumps(VALID_RETURNS))
            data["entries"][0][field] = value
            errors = validate_state.validate_expected_returns(json.dumps(data))
            self.assertTrue(errors, (field, value))
        data = json.loads(json.dumps(VALID_RETURNS))
        data["run_id"] = "<run?>"
        self.assertTrue(
            validate_state.validate_expected_returns(json.dumps(data))
        )
        data = json.loads(json.dumps(VALID_RETURNS))
        data["entries"][0]["status"] = "received"
        data["entries"][0]["received_at"] = "2026-01-15T12:00:00+01:00"
        data["entries"][0]["evidence"] = "fill TODO"
        data["updated_at"] = "2026-01-15T13:00:00+01:00"
        data["entries"][0]["last_checked_at"] = "2026-01-15T13:00:00+01:00"
        self.assertTrue(
            validate_state.validate_expected_returns(json.dumps(data))
        )
        scope = next(
            line for line in VALID_STATE.splitlines()
            if line.startswith("**Scope:**")
        )
        state_cases = (
            (scope, "**Scope:** TODO decide this later."),
            (scope, "**Scope:** <who decides?> the run."),
            (scope, "**Scope:** <decide (who)> the run."),
            ("**Next step:** U2, the next unit.", "**Next step:** TODO do it."),
            ("- Trigger: user asks to continue or an expected return expires",
             "- Trigger: fill TODO before stopping"),
            ("- Given: plan approved", "- Given: fill TODO"),
            ("- Claim: none",
             "- Claim: id=fill-TODO; checkpoint=c1; status=claimed; "
             "claimed_at=2026-01-15T10:00:00+01:00; by=chat"),
        )
        for old, new in state_cases:
            errors = validate_state.validate_state(planted(VALID_STATE, old, new))
            self.assertTrue(errors, new)
        legitimate = VALID_STATE + "\nThe TODO list is empty below < 70%.\n"
        self.assertEqual(validate_state.validate_state(legitimate), [])


if __name__ == "__main__":
    unittest.main()


class StructuredStateTests(unittest.TestCase):
    def structured_errors(self, mutate):
        data = json.loads(json.dumps(VALID_STRUCTURED))
        mutate(data)
        return validate_state.parse_structured_state(json.dumps(data))[1]

    def test_schema_file_agrees_with_validator_constants(self):
        # Exact equality of the whole declared form: any added,
        # removed or changed key, rule, title or wording in the
        # schema file fails this test. Enums, consts and markers
        # come from the validator constants, so code and schema
        # cannot drift in either direction.
        schema = json.loads(
            (
                ROOT
                / "skills/context-handover/references"
                / "structured-state-schema.json"
            ).read_text(encoding="utf-8")
        )
        vs = validate_state
        string_items = {"non_empty": True, "type": "string"}
        expected = {
            "additional_properties": False,
            "beside_files": {
                "expected-returns.json":
                    "mandatory expected-returns register, imposed "
                    "with no flag",
                "state.json":
                    "mandatory structured state, imposed with no flag",
            },
            "description": (
                "Governed fields live in state.json beside the "
                "narrative state.md; the narrative carries why, "
                "decisions and chronicle, plus the generated summary "
                "block materialised from state.json. state.json and "
                "expected-returns.json beside the narrative state "
                "are mandatory, imposed by the validator with no "
                "flag; neither is optional. Exact fields and exact "
                "types: a boolean is not an integer, duplicate JSON "
                "keys and non-standard JSON constants refuse."
            ),
            "generated_summary_block": {
                "markers": [vs.STRUCTURED_SUMMARY_START,
                            vs.STRUCTURED_SUMMARY_END],
                "rule": (
                    "Exactly one block in the narrative state, "
                    "byte-identical to the block generated from "
                    "state.json by scripts/validate_state.py "
                    "generated_summary_block; divergence refuses. "
                    "Regenerate it from state.json, never edit it "
                    "by hand."
                ),
            },
            "properties": {
                "approvals_given": {
                    "items": dict(string_items),
                    "matches": "exactly the narrative Approvals governed "
                               "list, same exhaustive set, labels "
                               "separated by semicolons",
                    "type": "array", "unique_items": True,
                },
                "approvals_still_required": {
                    "items": dict(string_items),
                    "matches": "exactly the narrative Approvals governed "
                               "list, same exhaustive set, labels "
                               "separated by semicolons",
                    "type": "array", "unique_items": True,
                },
                "next_step": {
                    "matches": "narrative Next step, exactly",
                    "non_empty": True, "type": "string",
                },
                "open_returns": {
                    "items": {"identity": True, "type": "string"},
                    "matches": "narrative open-ids summary and "
                               "register open entries, in register "
                               "order",
                    "type": "array", "unique_items": True,
                },
                "resume": {
                    "additional_properties": False,
                    "matches": "narrative resume contract, field by field",
                    "properties": {
                        "approval_scope": dict(string_items),
                        "claim": dict(string_items),
                        "policy": {
                            "enum": list(vs.RESUME_POLICIES),
                            "type": "string",
                        },
                        "register": {
                            "const": vs.REGISTER_FILENAME,
                            "type": "string",
                        },
                        "trigger": dict(string_items),
                        "watchdog": dict(string_items),
                    },
                    "required": ["policy", "approval_scope", "trigger",
                                 "register", "watchdog", "claim"],
                    "type": "object",
                },
                "run": {
                    "enum": list(vs.STRUCTURED_RUN_STATES),
                    "matches": "narrative Run line", "type": "string",
                },
                "run_id": {
                    "identity": True,
                    "matches": "narrative state title and register run_id",
                    "type": "string",
                },
                "schema_version": {
                    "const": vs.STRUCTURED_SCHEMA_VERSION,
                    "type": "integer",
                },
                "units": {
                    "keys": {"identity": True, "type": "string"},
                    "matches": "exactly the narrative unit rows, same "
                               "exhaustive set of unit ids and states",
                    "min_properties": 1, "type": "object",
                    "values": {
                        "enum": list(vs.STRUCTURED_UNIT_STATES),
                        "type": "string",
                    },
                },
            },
            "required": ["schema_version", "run_id", "run", "units",
                         "approvals_given", "approvals_still_required",
                         "resume", "next_step", "open_returns"],
            "schema_version": vs.STRUCTURED_SCHEMA_VERSION,
            "title": "Structured state beside the narrative state",
            "type": "object",
        }
        self.assertEqual(schema, expected)
        self.assertEqual(set(expected["required"]),
                         vs.STRUCTURED_STATE_FIELDS)
        self.assertEqual(
            set(expected["properties"]["resume"]["required"]),
            vs.STRUCTURED_RESUME_FIELDS)

    def test_structured_wrong_types_and_values_rejected(self):
        cases = (
            lambda d: d.update(schema_version=True),
            lambda d: d.update(schema_version="1"),
            lambda d: d.update(run="paused"),
            lambda d: d.update(units=["U1"]),
            lambda d: d["units"].update(U2="pending"),
            lambda d: d.update(approvals_given="plan approved"),
            lambda d: d.update(approvals_still_required=[1]),
            lambda d: d["resume"].update(policy="whenever"),
            lambda d: d["resume"].update(register="elsewhere.json"),
            lambda d: d.update(next_step=""),
            lambda d: d.update(open_returns="review-verdict-u2"),
            lambda d: d.update(open_returns=["a", "a"]),
            lambda d: d.update(extra_field=1),
            lambda d: d.pop("next_step"),
        )
        for mutate in cases:
            self.assertTrue(self.structured_errors(mutate), mutate)

    def test_structured_invalid_and_duplicate_keys_rejected(self):
        for text in (
            "{not json",
            '{"schema_version": 1, "schema_version": 1}',
            '{"schema_version": NaN}',
            "[]",
        ):
            data, errors = validate_state.parse_structured_state(text)
            self.assertTrue(errors, text)

    def test_summary_block_divergence_rejected(self):
        mutated = planted(
            VALID_STATE, "units=U1=done,U2=not-started",
            "units=U1=done,U2=in-progress",
        )
        errors = validate_state.validate_state(
            mutated,
            structured_data=json.loads(json.dumps(VALID_STRUCTURED)),
        )
        self.assertTrue(any("summary block diverges" in e for e in errors))
        missing = planted(
            VALID_STATE,
            validate_state.generated_summary_block(VALID_STRUCTURED), "",
        )
        errors = validate_state.validate_state(
            missing,
            structured_data=json.loads(json.dumps(VALID_STRUCTURED)),
        )
        self.assertTrue(any("summary block" in e for e in errors))

    def test_structured_narrative_divergence_rejected(self):
        for mutate in (
            lambda d: d.update(next_step="U3 instead."),
            lambda d: d["units"].update(U2="in-progress"),
            lambda d: d.update(open_returns=[]),
            lambda d: d["resume"].update(trigger="whenever"),
            lambda d: d.update(approvals_still_required=["merge", "tag"]),
        ):
            data = json.loads(json.dumps(VALID_STRUCTURED))
            mutate(data)
            errors = validate_state.validate_state(
                VALID_STATE, structured_data=data
            )
            self.assertTrue(errors, mutate)

    def test_cli_imposes_beside_files_without_flag(self):
        import subprocess
        import sys
        import tempfile

        script = ROOT / "skills/context-handover/scripts/validate_state.py"
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "state.md").write_text(VALID_STATE, encoding="utf-8")
            # Register dates are in the past for the CLI clock; use a
            # reconciled entry so only beside-file presence is tested.
            returns = json.loads(json.dumps(VALID_RETURNS))
            returns["entries"][0]["status"] = "reconciled"
            returns["entries"][0]["received_at"] = (
                "2026-01-15T12:00:00+01:00"
            )
            returns["entries"][0]["evidence"] = "verdict recorded in state"
            returns["entries"][0]["claim"] = {
                "by": "coordinator chat",
                "claimed_at": "2026-01-15T12:00:00+01:00",
                "idempotency_key": "example-run:review-verdict-u2:u1",
            }
            returns["entries"][0]["last_checked_at"] = (
                "2026-01-15T12:00:00+01:00"
            )
            returns["updated_at"] = "2026-01-15T12:00:00+01:00"
            structured = json.loads(json.dumps(VALID_STRUCTURED))
            structured["open_returns"] = []
            structured["resume"]["watchdog"] = "disarmed"
            state_text = VALID_STATE.replace(
                "- Open entries: 1\n- Open ids: review-verdict-u2",
                "- Open entries: 0\n- Open ids: none",
            ).replace(
                "- Watchdog: armed; mode=hook; id=example-run; poll every 60 seconds; "
                "armed_at 2026-01-15T09:30:00+01:00; "
                "expires 2026-01-16T09:30:00+01:00",
                "- Watchdog: disarmed",
            ).replace(
                validate_state.generated_summary_block(VALID_STRUCTURED),
                validate_state.generated_summary_block(structured),
            )
            assert state_text != VALID_STATE
            (folder / "state.md").write_text(state_text, encoding="utf-8")

            def run(*extra):
                result = subprocess.run(
                    [sys.executable, str(script), str(folder / "state.md"),
                     *extra],
                    capture_output=True, text=True,
                )
                self.assertNotIn("Traceback", result.stdout + result.stderr)
                return result

            # Both beside files deleted: refused, plain message.
            result = run()
            self.assertEqual(result.returncode, 1)
            self.assertIn("state.json missing beside", result.stdout)
            self.assertIn("expected-returns.json missing", result.stdout)
            # Register only: state.json still imposed.
            (folder / "expected-returns.json").write_text(
                json.dumps(returns), encoding="utf-8"
            )
            result = run()
            self.assertEqual(result.returncode, 1)
            self.assertIn("state.json missing beside", result.stdout)
            # Invalid state.json: refused.
            (folder / "state.json").write_text("{broken", encoding="utf-8")
            result = run()
            self.assertEqual(result.returncode, 1)
            self.assertIn("not valid JSON", result.stdout)
            # Both beside, no flag: passes.
            (folder / "state.json").write_text(
                json.dumps(structured), encoding="utf-8"
            )
            result = run()
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("structured state valid", result.stdout)
            # --returns pointing elsewhere refuses.
            elsewhere = folder / "elsewhere.json"
            elsewhere.write_text(json.dumps(returns), encoding="utf-8")
            result = run("--returns", str(elsewhere))
            self.assertEqual(result.returncode, 1)
            self.assertIn("beside the narrative state", result.stdout)


class StructuredStateCliMatrixTests(unittest.TestCase):
    """Wrong types refuse through the command, plainly, every field.

    Schema is a gate before any use of structured data: the CLI
    matrix covers each governed field with wrong JSON types, so a
    protection that holds only for an internal function cannot
    pass as the declared command behaviour.
    """

    def test_cli_wrong_type_matrix_every_governed_field(self):
        import subprocess
        import sys
        import tempfile

        script = ROOT / "skills/context-handover/scripts/validate_state.py"
        returns = json.loads(json.dumps(VALID_RETURNS))
        returns["entries"][0]["status"] = "reconciled"
        returns["entries"][0]["received_at"] = "2026-01-15T12:00:00+01:00"
        returns["entries"][0]["evidence"] = "verdict recorded in state"
        returns["entries"][0]["claim"] = {
            "by": "coordinator chat",
            "claimed_at": "2026-01-15T12:00:00+01:00",
            "idempotency_key": "example-run:review-verdict-u2:u1",
        }
        returns["entries"][0]["last_checked_at"] = (
            "2026-01-15T12:00:00+01:00")
        returns["updated_at"] = "2026-01-15T12:00:00+01:00"
        base = json.loads(json.dumps(VALID_STRUCTURED))
        base["open_returns"] = []
        base["resume"]["watchdog"] = "disarmed"
        state_text = VALID_STATE.replace(
            "- Open entries: 1\n- Open ids: review-verdict-u2",
            "- Open entries: 0\n- Open ids: none",
        ).replace(
            "- Watchdog: armed; mode=hook; id=example-run; poll every 60 seconds; "
            "armed_at 2026-01-15T09:30:00+01:00; "
            "expires 2026-01-16T09:30:00+01:00",
            "- Watchdog: disarmed",
        ).replace(
            validate_state.generated_summary_block(VALID_STRUCTURED),
            validate_state.generated_summary_block(base),
        )
        wrong = ([], {}, 1, 1.5, True, None, "text")
        mutations = []
        for field in ("schema_version", "run_id", "run", "units",
                      "approvals_given", "approvals_still_required",
                      "resume", "next_step", "open_returns"):
            for value in wrong:
                if field in ("run_id", "run", "next_step") and value == "text":
                    continue  # right type, wrong value: covered elsewhere
                if field == "schema_version" and value == 1:
                    continue  # the one valid value
                if field in ("approvals_given",
                             "approvals_still_required",
                             "open_returns") and value == []:
                    continue  # empty list is schema-valid
                mutations.append((field, value))
        for field in ("policy", "approval_scope", "trigger", "register",
                      "watchdog", "claim"):
            for value in wrong:
                mutations.append((f"resume.{field}", value))
        mutations.append(("units.U1", 1))
        mutations.append(("units.U1", None))
        mutations.append(("approvals_given.0", 1))
        mutations.append(("open_returns.0", 1))
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "state.md").write_text(state_text, encoding="utf-8")
            (folder / "expected-returns.json").write_text(
                json.dumps(returns), encoding="utf-8")

            def run(structured):
                (folder / "state.json").write_text(
                    json.dumps(structured), encoding="utf-8")
                return subprocess.run(
                    [sys.executable, str(script), str(folder / "state.md")],
                    capture_output=True, text=True)

            result = run(base)
            self.assertEqual(result.returncode, 0, result.stdout)
            for field, value in mutations:
                structured = json.loads(json.dumps(base))
                if field == "open_returns.0":
                    structured["open_returns"] = [value]
                elif "." in field:
                    head, tail = field.split(".", 1)
                    if isinstance(structured[head], list):
                        structured[head][0] = value
                    else:
                        structured[head][tail] = value
                else:
                    structured[field] = value
                result = run(structured)
                self.assertEqual(
                    result.returncode, 1, (field, value, result.stdout))
                self.assertNotIn(
                    "Traceback", result.stdout + result.stderr,
                    (field, value))
                self.assertIn("error:", result.stdout, (field, value))


class StructuredStateCombinationTests(unittest.TestCase):
    """Valid value x wrong type combinations refuse plainly.

    The combination class: a valid automatic-approved-run policy combined
    with a wrong-typed approval_scope crashed inside the schema
    check itself. Type validation now gates every semantic and
    string operation, and combinations are fuzzed, not only single
    fields.
    """

    def test_schema_gate_fuzz_combinations_never_crash(self):
        import itertools

        pool = ([], {}, 1, 1.5, True, None, ["x"], {"x": 1})
        fields = ("schema_version", "run_id", "run", "units",
                  "approvals_given", "approvals_still_required",
                  "resume", "next_step", "open_returns")
        resume_fields = ("policy", "approval_scope", "trigger",
                         "register", "watchdog", "claim")
        checked = 0
        # Every pair of governed fields with wrong-typed values.
        list_fields = {"approvals_given", "approvals_still_required",
                       "open_returns"}
        for first, second in itertools.combinations(fields, 2):
            for value in pool:
                if value in ([], ["x"]) and {first, second} <= list_fields:
                    continue  # empty lists are schema-valid
                data = json.loads(json.dumps(VALID_STRUCTURED))
                data[first] = value
                data[second] = value
                errors = validate_state.structured_schema_errors(data)
                self.assertTrue(errors, (first, second, value))
                checked += 1
        # Valid policy values x wrong-typed resume fields.
        for policy in validate_state.RESUME_POLICIES:
            for field in resume_fields:
                if field == "policy":
                    continue
                for value in pool:
                    data = json.loads(json.dumps(VALID_STRUCTURED))
                    data["resume"]["policy"] = policy
                    data["resume"][field] = value
                    errors = validate_state.structured_schema_errors(data)
                    self.assertTrue(errors, (policy, field, value))
                    checked += 1
        # Valid run/schema_version x wrong type anywhere.
        for field in fields:
            for value in pool:
                if value in ([], ["x"]) and field in list_fields:
                    continue
                if field == "schema_version" and value == 1:
                    continue
                data = json.loads(json.dumps(VALID_STRUCTURED))
                data["run"] = "closed"
                data[field] = value
                errors = validate_state.structured_schema_errors(data)
                self.assertTrue(errors, (field, value))
                checked += 1
        self.assertGreater(checked, 400)

    def test_cli_valid_policy_wrong_approval_scope_refuses_plainly(self):
        import subprocess
        import sys
        import tempfile

        script = ROOT / "skills/context-handover/scripts/validate_state.py"
        returns = json.loads(json.dumps(VALID_RETURNS))
        returns["entries"][0]["status"] = "reconciled"
        returns["entries"][0]["received_at"] = "2026-01-15T12:00:00+01:00"
        returns["entries"][0]["evidence"] = "verdict recorded in state"
        returns["entries"][0]["claim"] = {
            "by": "coordinator chat",
            "claimed_at": "2026-01-15T12:00:00+01:00",
            "idempotency_key": "example-run:review-verdict-u2:u1",
        }
        returns["entries"][0]["last_checked_at"] = (
            "2026-01-15T12:00:00+01:00")
        returns["updated_at"] = "2026-01-15T12:00:00+01:00"
        base = json.loads(json.dumps(VALID_STRUCTURED))
        base["open_returns"] = []
        base["resume"]["watchdog"] = "disarmed"
        state_text = VALID_STATE.replace(
            "- Open entries: 1\n- Open ids: review-verdict-u2",
            "- Open entries: 0\n- Open ids: none",
        ).replace(
            "- Watchdog: armed; mode=hook; id=example-run; poll every 60 seconds; "
            "armed_at 2026-01-15T09:30:00+01:00; "
            "expires 2026-01-16T09:30:00+01:00",
            "- Watchdog: disarmed",
        ).replace(
            validate_state.generated_summary_block(VALID_STRUCTURED),
            validate_state.generated_summary_block(base),
        )
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "state.md").write_text(state_text, encoding="utf-8")
            (folder / "expected-returns.json").write_text(
                json.dumps(returns), encoding="utf-8")
            for value in (123, ["scope"], {"x": 1}, True, 1.5, None):
                structured = json.loads(json.dumps(base))
                structured["resume"]["policy"] = "automatic-approved-run"
                structured["resume"]["approval_scope"] = value
                (folder / "state.json").write_text(
                    json.dumps(structured), encoding="utf-8")
                result = subprocess.run(
                    [sys.executable, str(script),
                     str(folder / "state.md")],
                    capture_output=True, text=True)
                self.assertEqual(result.returncode, 1, value)
                self.assertNotIn(
                    "Traceback", result.stdout + result.stderr, value)
                self.assertIn("error:", result.stdout, value)


class ExhaustiveAgreementTests(unittest.TestCase):
    """One exhaustive version, not substring/subset/intersection."""

    def _errors(self, structured, state=VALID_STATE):
        return validate_state.validate_state(
            state,
            structured_data=json.loads(json.dumps(structured)),
            structured_checked=True,
        )

    def test_approvals_subset_and_substring_refused(self):
        for field, value in (
            ("approvals_given", ["plan"]),
            ("approvals_given", ["plan approved", "extra approval"]),
            ("approvals_still_required", ["merge"]),
            ("approvals_still_required", ["merge", "release", "tag"]),
        ):
            structured = json.loads(json.dumps(VALID_STRUCTURED))
            structured[field] = value
            errors = self._errors(structured)
            self.assertTrue(
                any("exhaustive" in e for e in errors), (field, value, errors))

    def test_units_extra_either_side_refused(self):
        structured = json.loads(json.dumps(VALID_STRUCTURED))
        structured["units"]["U9"] = "done"
        errors = self._errors(structured)
        self.assertTrue(any("exhaustive" in e for e in errors), errors)
        state = VALID_STATE.replace(
            "| U2 | not started |",
            "| U2 | not started |\n| U9 | done |")
        self.assertNotEqual(state, VALID_STATE)
        errors = self._errors(VALID_STRUCTURED, state)
        self.assertTrue(any("exhaustive" in e for e in errors), errors)


class GovernedUnitRowTests(unittest.TestCase):
    def test_duplicate_and_off_pattern_rows_refused(self):
        for extra in ("| U1 duplicate | done | x |",
                      "| setup task | done | x |",
                      "| 9 | done | x |",
                      "| **U9** extra | done | x |"):
            state = VALID_STATE.replace(
                "| U2 | not started |",
                "| U2 | not started |\n" + extra)
            errors = validate_state.validate_state(
                state,
                structured_data=json.loads(json.dumps(VALID_STRUCTURED)),
                structured_checked=True)
            self.assertTrue(errors, extra)


class UnitsGrammarRegisterSummaryTests(unittest.TestCase):
    def _errors(self, state):
        return validate_state.validate_state(
            state,
            structured_data=json.loads(json.dumps(VALID_STRUCTURED)),
            structured_checked=True)

    def test_units_grammar_bypasses_refused(self):
        for extra in ("U9 | done | contradictory |",
                      "| Unit | done | contradictory |",
                      "| --- | done | contradictory |",
                      "| - | done | contradictory |",
                      "| U9 | done | x | contradictory |"):
            state = VALID_STATE.replace(
                "| U2 | not started |",
                "| U2 | not started |\n" + extra)
            self.assertTrue(self._errors(state), extra)

    def test_register_entries_non_list_is_none_not_traceback(self):
        for value in (123, None, True, "x", {}):
            data = json.loads(json.dumps(VALID_RETURNS))
            data["entries"] = value
            parsed, errors = validate_state.parse_expected_returns(
                json.dumps(data))
            self.assertIsNone(parsed, value)
            self.assertTrue(errors, value)

    def test_summary_hidden_in_fence_or_comment_refused(self):
        block = validate_state.generated_summary_block(VALID_STRUCTURED)
        for wrapped in ("```\n" + block + "\n```",
                        "<!--\n" + block + "\n-->"):
            state = VALID_STATE.replace(block, wrapped)
            self.assertNotEqual(state, VALID_STATE)
            self.assertTrue(self._errors(state), wrapped[:20])


class DeepJsonUnitsExactSummaryPositionTests(unittest.TestCase):
    def _errors(self, state):
        return validate_state.validate_state(
            state,
            structured_data=json.loads(json.dumps(VALID_STRUCTURED)),
            structured_checked=True)

    def test_deep_json_plain_refusal(self):
        deep = "[" * 20000 + "]" * 20000
        for text in (deep, '{"entries": ' + deep + "}"):
            parsed, errors = validate_state.parse_expected_returns(text)
            self.assertIsNone(parsed)
            self.assertTrue(errors)

    def test_units_double_pipes_and_dashless_separator_refused(self):
        for mutated in (
            VALID_STATE.replace("| U1 | done |", "|| U1 | done | x ||")
            if "| U1 | done |" in VALID_STATE else
            VALID_STATE.replace("| U2 | not started |",
                                "|| U2 | not started | x ||"),
            VALID_STATE.replace("|---|---|---|", "| : | : | : |"),
        ):
            self.assertNotEqual(mutated, VALID_STATE)
            self.assertTrue(self._errors(mutated))

    def test_summary_hidden_with_live_duplicate_line_refused(self):
        block = validate_state.generated_summary_block(VALID_STRUCTURED)
        line = block.splitlines()[1]
        for wrapped in ("```\n" + block + "\n```\n" + line,
                        "<!--\n" + block + "\n-->\n" + line):
            state = VALID_STATE.replace(block, wrapped)
            self.assertTrue(self._errors(state), wrapped[:20])


class WatchdogTimingTests(unittest.TestCase):
    """Formula boundaries: grace clamp, rearm sequence, wake budget."""

    def _dt(self, text):
        from datetime import datetime
        return datetime.fromisoformat(text)

    def test_grace_clamps_at_five_and_thirty_minutes(self):
        from datetime import timedelta
        created = self._dt("2026-01-15T11:00:00+01:00")
        # 40 minutes expected: 10 percent is 4, floor 5 governs.
        self.assertEqual(
            detect_watchdog.grace(
                created, self._dt("2026-01-15T11:40:00+01:00")),
            timedelta(minutes=5))
        # 4 hours expected: 10 percent is 24, inside the clamp.
        self.assertEqual(
            detect_watchdog.grace(
                created, self._dt("2026-01-15T15:00:00+01:00")),
            timedelta(minutes=24))
        # 24 hours expected: 10 percent is 144, ceiling 30 governs.
        self.assertEqual(
            detect_watchdog.grace(
                created, self._dt("2026-01-16T11:00:00+01:00")),
            timedelta(minutes=30))

    def test_first_check_and_rearm_sequence_capped_at_expiry(self):
        created = self._dt("2026-01-15T11:00:00+01:00")
        expected = self._dt("2026-01-15T15:00:00+01:00")
        expiry = self._dt("2026-01-16T11:00:00+01:00")
        self.assertEqual(
            detect_watchdog.first_check_at(created, expected, expiry),
            self._dt("2026-01-15T15:24:00+01:00"))
        # Expiry before expected plus grace caps the first check.
        self.assertEqual(
            detect_watchdog.first_check_at(
                created, expected, self._dt("2026-01-15T15:10:00+01:00")),
            self._dt("2026-01-15T15:10:00+01:00"))
        checked = self._dt("2026-01-15T15:24:00+01:00")
        for attempts, minutes in ((1, 15), (2, 30), (3, 60), (4, 60),
                                  (9, 60)):
            from datetime import timedelta
            self.assertEqual(
                detect_watchdog.next_check_at(checked, attempts, expiry),
                checked + timedelta(minutes=minutes))
        self.assertEqual(
            detect_watchdog.next_check_at(
                checked, 3, self._dt("2026-01-15T15:40:00+01:00")),
            self._dt("2026-01-15T15:40:00+01:00"))

    def test_wake_budget_twelve_first_hour_then_hourly_final(self):
        start = self._dt("2026-01-15T15:24:00+01:00")
        expiry = self._dt("2026-01-15T19:24:00+01:00")
        budget = detect_watchdog.wake_budget(start, expiry)
        self.assertEqual(budget[0], start)
        self.assertEqual(budget[-1], expiry)
        first_hour = [item for item in budget
                      if item < self._dt("2026-01-15T16:24:00+01:00")]
        self.assertEqual(len(first_hour), 12)
        self.assertEqual(
            budget[12], self._dt("2026-01-15T16:24:00+01:00"))

    def test_wake_budget_first_wake_after_expiry_never_past(self):
        expiry = self._dt("2026-01-15T19:24:00+01:00")
        after = self._dt("2026-01-15T20:00:00+01:00")
        # The first wake is itself final; no instant in the past.
        self.assertEqual(
            detect_watchdog.wake_budget(after, expiry), [after])
        self.assertEqual(
            detect_watchdog.wake_budget(expiry, expiry), [expiry])

    def test_wake_budget_clamps_near_datetime_max(self):
        from datetime import datetime, timedelta, timezone
        expiry = datetime.max.replace(tzinfo=timezone.utc)
        # First wake two minutes before the maximum: the cursor
        # addition clamps at expiry instead of overflowing.
        first = expiry - timedelta(minutes=2)
        self.assertEqual(
            detect_watchdog.wake_budget(first, expiry),
            [first, expiry])
        # Ninety minutes before: twelve five-minute wakes, one
        # hourly wake, then the clamped final wake at expiry.
        first = expiry - timedelta(minutes=90)
        budget = detect_watchdog.wake_budget(first, expiry)
        self.assertEqual(budget[0], first)
        self.assertEqual(budget[-1], expiry)
        self.assertEqual(len(budget), 14)
        self.assertEqual(budget[12], first + timedelta(hours=1))


class WatchdogDetectTests(unittest.TestCase):
    """Detector branches with injected time and a real returns folder."""

    def _register(self):
        return json.loads(json.dumps(VALID_RETURNS))

    def _now(self, text):
        from datetime import datetime
        return datetime.fromisoformat(text)

    def test_silent_before_check_and_wake_due_at_check(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            decision, waking = detect_watchdog.decide(
                self._register(),
                self._now("2026-01-15T16:29:29+01:00"), Path(tmp))
            self.assertEqual((decision, waking), ("silent", []))
            decision, waking = detect_watchdog.decide(
                self._register(),
                self._now("2026-01-15T16:29:30+01:00"), Path(tmp))
            self.assertEqual(decision, "wake-due")
            self.assertEqual(waking[0]["id"], "review-verdict-u2")
            self.assertEqual(waking[0]["reason"], "due")

    def test_evidence_wakes_early_and_claim_suppresses(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "review-verdict-u2.md").write_text(
                "verdict", encoding="utf-8")
            decision, waking = detect_watchdog.decide(
                self._register(),
                self._now("2026-01-15T12:00:00+01:00"), folder)
            self.assertEqual(decision, "wake-evidence")
            self.assertEqual(waking[0]["reason"], "evidence")
            # Claim file on disk wins before the register catches up.
            (folder / "review-verdict-u2.claim").write_text(
                "claimed_by=coordinator chat\n"
                "claimed_at=2026-01-15T12:05:00+01:00\n"
                "idempotency_key=example-run:review-verdict-u2:u1\n",
                encoding="utf-8")
            decision, waking = detect_watchdog.decide(
                self._register(),
                self._now("2026-01-15T17:00:00+01:00"), folder)
            self.assertEqual((decision, waking), ("silent", []))
            # A claim reflected in the register suppresses too,
            # from received onward only.
            register = self._register()
            register["entries"][0]["status"] = "received"
            register["entries"][0]["received_at"] = (
                "2026-01-15T12:00:00+01:00")
            register["entries"][0]["evidence"] = "fictional report"
            register["entries"][0]["claim"] = {
                "by": "coordinator chat",
                "claimed_at": "2026-01-15T12:05:00+01:00",
                "idempotency_key": "example-run:review-verdict-u2:u1",
            }
            (folder / "review-verdict-u2.claim").unlink()
            decision, _ = detect_watchdog.decide(
                register, self._now("2026-01-15T17:00:00+01:00"), folder)
            self.assertEqual(decision, "silent")

    def test_exclusive_claim_second_attempt_loses(self):
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            claim = Path(tmp) / "review-verdict-u2.claim"
            first = os.open(claim, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.close(first)
            with self.assertRaises(FileExistsError):
                os.open(claim, os.O_CREAT | os.O_EXCL | os.O_WRONLY)

    def test_schema_one_open_refused_closed_silent(self):
        import tempfile
        register = self._register()
        register["schema_version"] = 1
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                detect_watchdog.decide(
                    register, self._now("2026-01-15T12:00:00+01:00"),
                    Path(tmp))
            register["entries"][0]["status"] = "reconciled"
            decision, waking = detect_watchdog.decide(
                register, self._now("2026-01-15T12:00:00+01:00"),
                Path(tmp))
            self.assertEqual((decision, waking), ("silent", []))

    def test_malformed_register_plain_value_error(self):
        import tempfile
        for register in (
                [], {"schema_version": 2},
                {**self._register(), "schema_version": 3},
                {**self._register(), "entries": {}}):
            with tempfile.TemporaryDirectory() as tmp:
                with self.assertRaises(ValueError):
                    detect_watchdog.decide(
                        register, self._now("2026-01-15T12:00:00+01:00"),
                        Path(tmp))

    def test_cli_exit_codes_and_no_traceback(self):
        import subprocess
        import sys
        import tempfile
        script = ROOT / "skills/context-handover/scripts/detect_watchdog.py"
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            register = folder / "expected-returns.json"
            register.write_text(json.dumps(self._register()),
                                encoding="utf-8")
            silent = subprocess.run(
                [sys.executable, str(script), str(register),
                 "--now", "2026-01-15T12:00:00+01:00"],
                capture_output=True, text=True)
            self.assertEqual(silent.returncode, 0, silent.stderr)
            self.assertEqual(json.loads(silent.stdout)["decision"],
                             "silent")
            due = subprocess.run(
                [sys.executable, str(script), str(register),
                 "--now", "2026-01-15T16:30:00+01:00"],
                capture_output=True, text=True)
            self.assertEqual(due.returncode, 10, due.stderr)
            self.assertEqual(json.loads(due.stdout)["decision"],
                             "wake-due")
            malformed = self._register()
            malformed["entries"][0]["check_at"] = None
            register.write_text(json.dumps(malformed),
                                encoding="utf-8")
            refused = subprocess.run(
                [sys.executable, str(script), str(register),
                 "--now", "2026-01-17T00:00:00+01:00"],
                capture_output=True, text=True)
            self.assertEqual(refused.returncode, 2)
            self.assertIn("error:", refused.stderr)
            self.assertNotIn("Traceback",
                             refused.stdout + refused.stderr)
            register.write_text("{not json", encoding="utf-8")
            broken = subprocess.run(
                [sys.executable, str(script), str(register)],
                capture_output=True, text=True)
            self.assertEqual(broken.returncode, 2)
            self.assertIn("error:", broken.stderr)
            self.assertNotIn("Traceback", broken.stdout + broken.stderr)



    def test_malformed_open_entries_refuse_never_silent(self):
        import copy
        import tempfile
        cases = []

        def case(name, mutate):
            register = self._register()
            mutate(register)
            cases.append((name, register))

        case("check_at null past expiry", lambda r: (
            r["entries"][0].update(check_at=None)))
        case("received without claim", lambda r: (
            r["entries"][0].update(
                status="received",
                received_at="2026-01-15T17:00:00+01:00",
                evidence="fictional report")))
        case("claim string", lambda r: (
            r["entries"][0].update(claim="bogus")))
        case("claim wrong key", lambda r: (
            r["entries"][0].update(
                status="received",
                received_at="2026-01-15T12:00:00+01:00",
                evidence="fictional report",
                claim={
                    "by": "coordinator chat",
                    "claimed_at": "2026-01-15T12:05:00+01:00",
                    "idempotency_key": "wrong-key"})))
        case("evidence path escapes", lambda r: (
            r["entries"][0].update(
                evidence_path="../../review-verdict-u2.md")))
        case("unknown kind", lambda r: (
            r["entries"][0].update(kind="smoke-signal")))
        case("check_at after expiry", lambda r: (
            r["entries"][0].update(
                check_at="2027-01-15T16:29:30+01:00")))
        case("check_at before expected_by", lambda r: (
            r["entries"][0].update(
                check_at="2026-01-15T15:00:00+01:00")))
        case("expected_by before created_at", lambda r: (
            r["entries"][0].update(
                expected_by="2026-01-15T10:00:00+01:00")))
        case("expiry_at before expected_by", lambda r: (
            r["entries"][0].update(
                expiry_at="2026-01-15T15:00:00+01:00",
                check_at="2026-01-15T15:00:00+01:00")))
        case("last_checked_at before created_at", lambda r: (
            r["entries"][0].update(
                last_checked_at="2026-01-15T10:00:00+01:00")))
        case("register claim on expected", lambda r: (
            r["entries"][0].update(claim={
                "by": "coordinator chat",
                "claimed_at": "2026-01-15T12:05:00+01:00",
                "idempotency_key":
                    "example-run:review-verdict-u2:u1"})))
        case("attempts over cap", lambda r: (
            r["entries"][0].update(attempts=100000)))
        case("closed entry unknown kind", lambda r: (
            r["entries"][0].update(
                status="cancelled", kind="smoke-signal")))
        duplicate_key = self._register()
        twin = copy.deepcopy(duplicate_key["entries"][0])
        twin["id"] = "review-verdict-u3"
        twin["evidence_path"] = "returns/review-verdict-u3.md"
        duplicate_key["entries"].append(twin)
        cases.append(("duplicate idempotency keys", duplicate_key))
        duplicate = self._register()
        duplicate["entries"].append(
            copy.deepcopy(duplicate["entries"][0]))
        cases.append(("duplicate ids", duplicate))
        for name, register in cases:
            with tempfile.TemporaryDirectory() as tmp:
                # Evidence present too: malformed still refuses, it
                # does not wake on a reinterpreted path or claim.
                (Path(tmp) / "review-verdict-u2.md").write_text(
                    "verdict", encoding="utf-8")
                with self.assertRaises(ValueError, msg=name):
                    detect_watchdog.decide(
                        register,
                        self._now("2026-01-17T00:00:00+01:00"),
                        Path(tmp))

    def test_id_grammar_refused_by_detector(self):
        import tempfile
        for bad_id in ("../evil", "a/b", "a..b", ".hidden"):
            register = self._register()
            register["entries"][0]["id"] = bad_id
            register["entries"][0]["evidence_path"] = (
                f"returns/{bad_id}.md")
            with tempfile.TemporaryDirectory() as tmp:
                with self.assertRaises(ValueError, msg=bad_id):
                    detect_watchdog.decide(
                        register,
                        self._now("2026-01-15T12:00:00+01:00"),
                        Path(tmp))
        register = self._register()
        register["run_id"] = "../evil"
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                detect_watchdog.decide(
                    register, self._now("2026-01-15T12:00:00+01:00"),
                    Path(tmp))

    def test_claimed_unreconciled_wakes_at_expiry(self):
        import tempfile
        expiry = "2026-01-16T09:30:00+01:00"
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "review-verdict-u2.md").write_text(
                "verdict", encoding="utf-8")
            (folder / "review-verdict-u2.claim").write_text(
                "claimed_by=coordinator chat\n"
                "claimed_at=2026-01-15T17:05:00+01:00\n"
                "idempotency_key=example-run:review-verdict-u2:u1\n",
                encoding="utf-8")
            # Claimed, before expiry: silent, exactly once holds.
            decision, waking = detect_watchdog.decide(
                self._register(),
                self._now("2026-01-16T09:29:59+01:00"), folder)
            self.assertEqual((decision, waking), ("silent", []))
            # Still open and unreconciled at expiry: distinct wake.
            decision, waking = detect_watchdog.decide(
                self._register(), self._now(expiry), folder)
            self.assertEqual(decision, "wake-claimed-unreconciled")
            self.assertEqual(waking[0]["reason"],
                             "claimed-unreconciled")
            # A valid claim reflected in the register wakes the
            # same way, with no claim file present.
            register = self._register()
            register["entries"][0]["status"] = "received"
            register["entries"][0]["received_at"] = (
                "2026-01-15T17:00:00+01:00")
            register["entries"][0]["evidence"] = "fictional report"
            register["entries"][0]["claim"] = {
                "by": "coordinator chat",
                "claimed_at": "2026-01-15T17:05:00+01:00",
                "idempotency_key": "example-run:review-verdict-u2:u1",
            }
            (folder / "review-verdict-u2.claim").unlink()
            decision, waking = detect_watchdog.decide(
                register, self._now(expiry), folder)
            self.assertEqual(decision, "wake-claimed-unreconciled")
            self.assertEqual(waking[0]["reason"],
                             "claimed-unreconciled")


    def test_check_at_equal_expiry_wakes_due(self):
        import tempfile
        register = self._register()
        register["entries"][0]["check_at"] = (
            register["entries"][0]["expiry_at"])
        with tempfile.TemporaryDirectory() as tmp:
            decision, waking = detect_watchdog.decide(
                register,
                self._now("2026-01-16T09:30:00+01:00"), Path(tmp))
            self.assertEqual(decision, "wake-due")
            self.assertEqual(waking[0]["reason"], "due")

    def test_broken_claim_file_refuses_never_suppresses(self):
        import tempfile
        contents = (
            "",
            "coordinator\n",
            "claimed_by=coordinator chat\n"
            "claimed_at=2026-01-15T12:05:00+01:00\n"
            "idempotency_key=wrong-key\n",
            "claimed_by=coordinator chat\n"
            "idempotency_key=example-run:review-verdict-u2:u1\n",
            "claimed_by=\n"
            "claimed_at=2026-01-15T12:05:00+01:00\n"
            "idempotency_key=example-run:review-verdict-u2:u1\n",
        )
        for content in contents:
            with tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                (folder / "review-verdict-u2.md").write_text(
                    "verdict", encoding="utf-8")
                (folder / "review-verdict-u2.claim").write_text(
                    content, encoding="utf-8")
                with self.assertRaises(ValueError, msg=content):
                    detect_watchdog.decide(
                        self._register(),
                        self._now("2026-01-15T17:00:00+01:00"),
                        folder)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "review-verdict-u2.claim").mkdir()
            with self.assertRaises(ValueError):
                detect_watchdog.decide(
                    self._register(),
                    self._now("2026-01-15T17:00:00+01:00"), folder)

    def test_claim_file_claimed_at_coherence_boundaries(self):
        import tempfile
        # Entry created_at 11:05; injected now 17:00. A claim dated
        # before the return existed, or after now, refuses instead
        # of suppressing; the exact boundaries suppress.
        cases = (
            ("2026-01-15T11:04:59+01:00", False),
            ("2026-01-15T11:05:00+01:00", True),
            ("2026-01-15T17:00:00+01:00", True),
            ("2026-01-15T17:00:01+01:00", False),
            ("2027-01-15T17:00:00+01:00", False),
        )
        for claimed_at, suppresses in cases:
            with tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                (folder / "review-verdict-u2.md").write_text(
                    "verdict", encoding="utf-8")
                (folder / "review-verdict-u2.claim").write_text(
                    "claimed_by=coordinator chat\n"
                    f"claimed_at={claimed_at}\n"
                    "idempotency_key="
                    "example-run:review-verdict-u2:u1\n",
                    encoding="utf-8")
                if suppresses:
                    decision, waking = detect_watchdog.decide(
                        self._register(),
                        self._now("2026-01-15T17:00:00+01:00"),
                        folder)
                    self.assertEqual(
                        (decision, waking), ("silent", []),
                        claimed_at)
                else:
                    with self.assertRaises(ValueError, msg=claimed_at):
                        detect_watchdog.decide(
                            self._register(),
                            self._now("2026-01-15T17:00:00+01:00"),
                            folder)


class WatchdogSiblingTests(unittest.TestCase):
    """The validator refuses a schema 2 register without its
    detector sibling, expected entry or not; schema 1 closed does
    not need the sibling."""

    def test_schema_two_without_sibling_refuses_schema_one_does_not(self):
        import copy
        import shutil
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            alone = Path(tmp) / "validate_state.py"
            shutil.copy(
                ROOT / "skills/context-handover/scripts/"
                "validate_state.py", alone)
            spec = importlib.util.spec_from_file_location(
                "validate_state_alone", alone)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            # Schema 2, no expected entry: still refuses.
            register = copy.deepcopy(VALID_RETURNS)
            entry = register["entries"][0]
            entry.update(
                status="reconciled",
                received_at="2026-01-15T17:00:00+01:00",
                evidence="fictional report",
                claim={
                    "by": "coordinator chat",
                    "claimed_at": "2026-01-15T17:05:00+01:00",
                    "idempotency_key":
                        "example-run:review-verdict-u2:u1",
                })
            register["updated_at"] = "2026-01-15T17:10:00+01:00"
            errors = module.validate_expected_returns(
                json.dumps(register))
            self.assertTrue(
                any("detect_watchdog.py missing" in e
                    for e in errors), errors)
            # Schema 1 closed: no sibling refusal.
            register["schema_version"] = 1
            for field in ("check_at", "evidence_path", "attempts",
                          "claim"):
                del entry[field]
            errors = module.validate_expected_returns(
                json.dumps(register))
            self.assertFalse(
                any("detect_watchdog.py missing" in e
                    for e in errors), errors)


class WatchdogValidatorTests(unittest.TestCase):
    """Inverse rule, grammar modes and schema 2 field relations."""

    def _state_with_watchdog(self, watchdog, policy="announce-and-ask"):
        state = VALID_STATE.replace(
            "- Policy: announce-and-ask", f"- Policy: {policy}")
        return state.replace(
            "- Watchdog: armed; mode=hook; id=example-run; "
            "poll every 60 seconds; armed_at 2026-01-15T09:30:00+01:00; "
            "expires 2026-01-16T09:30:00+01:00",
            f"- Watchdog: {watchdog}")

    def test_open_returns_disarmed_watchdog_refused(self):
        errors = validate_state.validate_state(
            self._state_with_watchdog("disarmed"))
        self.assertTrue(any("watchdog disarmed" in e for e in errors),
                        errors)

    def test_manual_policy_disarmed_open_returns_allowed(self):
        errors = validate_state.validate_state(
            self._state_with_watchdog("disarmed", policy="manual"))
        self.assertFalse(any("watchdog disarmed" in e for e in errors),
                         errors)

    def test_manual_declared_grammar_and_poll_rules(self):
        ok = self._state_with_watchdog(
            "armed; mode=manual-declared; id=example-run; "
            "poll every 0 seconds; armed_at 2026-01-15T09:30:00+01:00; "
            "expires 2026-01-16T09:30:00+01:00")
        self.assertEqual(validate_state.validate_state(ok), [])
        for watchdog, message in (
                ("armed; mode=manual-declared; id=example-run; "
                 "poll every 60 seconds; "
                 "armed_at 2026-01-15T09:30:00+01:00; "
                 "expires 2026-01-16T09:30:00+01:00",
                 "polls nothing"),
                ("armed; mode=hook; id=example-run; "
                 "poll every 0 seconds; "
                 "armed_at 2026-01-15T09:30:00+01:00; "
                 "expires 2026-01-16T09:30:00+01:00",
                 "at least"),
                ("armed; mode=smoke-signal; id=example-run; "
                 "poll every 60 seconds; "
                 "armed_at 2026-01-15T09:30:00+01:00; "
                 "expires 2026-01-16T09:30:00+01:00",
                 "mode=<hook|cron|manual-declared>")):
            errors = validate_state.validate_state(
                self._state_with_watchdog(watchdog))
            self.assertTrue(any(message in e for e in errors),
                            (message, errors))

    def test_watchdog_expiry_before_first_check_refused(self):
        state = self._state_with_watchdog(
            "armed; mode=hook; id=example-run; poll every 60 seconds; "
            "armed_at 2026-01-15T09:30:00+01:00; "
            "expires 2026-01-15T16:00:00+01:00")
        data, errors = validate_state.parse_expected_returns(
            json.dumps(VALID_RETURNS))
        self.assertEqual(errors, [])
        errors = validate_state.validate_state(state, returns_data=data)
        self.assertTrue(
            any("before the first check_at" in e for e in errors), errors)

    def test_schema_one_closed_accepted_open_refused(self):
        data = json.loads(json.dumps(VALID_RETURNS))
        for field in ("check_at", "evidence_path", "attempts", "claim"):
            del data["entries"][0][field]
        data["schema_version"] = 1
        errors = validate_state.validate_expected_returns(json.dumps(data))
        self.assertTrue(any("schema_version 1 with an open" in e
                            for e in errors), errors)
        data["entries"][0]["status"] = "cancelled"
        self.assertEqual(
            validate_state.validate_expected_returns(json.dumps(data)), [])

    def test_schema_two_field_relations_refused(self):
        cases = []
        wrong_check = json.loads(json.dumps(VALID_RETURNS))
        wrong_check["entries"][0]["check_at"] = "2026-01-15T17:00:00+01:00"
        cases.append((wrong_check, "not the formula value"))
        no_check = json.loads(json.dumps(VALID_RETURNS))
        no_check["entries"][0]["check_at"] = None
        cases.append((no_check, "needs check_at"))
        wrong_path = json.loads(json.dumps(VALID_RETURNS))
        wrong_path["entries"][0]["evidence_path"] = "elsewhere.md"
        cases.append((wrong_path, "evidence_path must be"))
        null_path = json.loads(json.dumps(VALID_RETURNS))
        null_path["entries"][0]["evidence_path"] = None
        cases.append((null_path, "evidence_path must be"))
        bool_attempts = json.loads(json.dumps(VALID_RETURNS))
        bool_attempts["entries"][0]["attempts"] = True
        cases.append((bool_attempts, "attempts must be"))
        claimed_early = json.loads(json.dumps(VALID_RETURNS))
        claimed_early["entries"][0]["claim"] = {
            "by": "coordinator chat",
            "claimed_at": "2026-01-15T12:00:00+01:00",
            "idempotency_key": "example-run:review-verdict-u2:u1",
        }
        cases.append((claimed_early, "only from received"))
        for data, message in cases:
            errors = validate_state.validate_expected_returns(
                json.dumps(data))
            self.assertTrue(any(message in e for e in errors),
                            (message, errors))

    def test_rearm_formula_and_approval_without_evidence_file(self):
        data = json.loads(json.dumps(VALID_RETURNS))
        entry = data["entries"][0]
        entry["attempts"] = 1
        entry["last_checked_at"] = "2026-01-15T16:29:30+01:00"
        entry["check_at"] = "2026-01-15T16:44:30+01:00"
        data["updated_at"] = "2026-01-15T16:29:30+01:00"
        self.assertEqual(
            validate_state.validate_expected_returns(json.dumps(data)), [])
        approval = json.loads(json.dumps(VALID_RETURNS))
        approval["entries"][0]["kind"] = "approval"
        approval["entries"][0]["evidence_path"] = None
        self.assertEqual(
            validate_state.validate_expected_returns(
                json.dumps(approval)), [])

    def test_received_claim_and_late_declaration(self):
        data = json.loads(json.dumps(VALID_RETURNS))
        entry = data["entries"][0]
        entry["status"] = "received"
        entry["received_at"] = "2026-01-20T00:00:00+01:00"
        entry["evidence"] = "fictional report"
        entry["last_checked_at"] = "2026-01-20T01:00:00+01:00"
        data["updated_at"] = "2026-01-20T01:00:00+01:00"
        errors = validate_state.validate_expected_returns(json.dumps(data))
        self.assertTrue(any("needs the claim" in e for e in errors),
                        errors)
        self.assertTrue(any("declare it late" in e for e in errors),
                        errors)
        entry["evidence"] = "late fictional report"
        entry["claim"] = {
            "by": "coordinator chat",
            "claimed_at": "2026-01-20T00:30:00+01:00",
            "idempotency_key": "wrong-key",
        }
        errors = validate_state.validate_expected_returns(json.dumps(data))
        self.assertTrue(any("claim idempotency_key disagrees" in e
                            for e in errors), errors)

    def test_id_grammar_refused_by_validator(self):
        # One grammar in validator and detector, asserted equal.
        self.assertEqual(validate_state.ID_PATTERN,
                         detect_watchdog.ID_PATTERN)
        for bad_id in ("../evil", "a/b", "a..b", ".hidden"):
            data = json.loads(json.dumps(VALID_RETURNS))
            data["entries"][0]["id"] = bad_id
            data["entries"][0]["evidence_path"] = f"returns/{bad_id}.md"
            errors = validate_state.validate_expected_returns(
                json.dumps(data))
            self.assertTrue(
                any("id grammar" in e for e in errors), (bad_id, errors))
            data = json.loads(json.dumps(VALID_RETURNS))
            data["run_id"] = bad_id
            errors = validate_state.validate_expected_returns(
                json.dumps(data))
            self.assertTrue(
                any("run_id" in e and "id grammar" in e for e in errors),
                (bad_id, errors))
        state = self._state_with_watchdog(
            "armed; mode=hook; id=../evil; poll every 60 seconds; "
            "armed_at 2026-01-15T09:30:00+01:00; "
            "expires 2026-01-16T09:30:00+01:00")
        errors = validate_state.validate_state(state)
        self.assertTrue(any("watchdog id" in e for e in errors), errors)

    def test_watchdog_id_must_be_run_id(self):
        state = self._state_with_watchdog(
            "armed; mode=hook; id=other-run; poll every 60 seconds; "
            "armed_at 2026-01-15T09:30:00+01:00; "
            "expires 2026-01-16T09:30:00+01:00")
        data, errors = validate_state.parse_expected_returns(
            json.dumps(VALID_RETURNS))
        self.assertEqual(errors, [])
        errors = validate_state.validate_state(state, returns_data=data)
        self.assertTrue(
            any("is not the run id" in e for e in errors), errors)

    def test_cron_poll_after_check_or_expiry_refused_renewal_legal(self):
        data, errors = validate_state.parse_expected_returns(
            json.dumps(VALID_RETURNS))
        self.assertEqual(errors, [])
        # First open check_at is 2026-01-15T16:29:30+01:00.
        late = self._state_with_watchdog(
            "armed; mode=cron; id=example-run; "
            "poll every 86400 seconds; "
            "armed_at 2026-01-15T09:30:00+01:00; "
            "expires 2026-01-16T09:30:00+01:00")
        errors = validate_state.validate_state(late, returns_data=data)
        self.assertTrue(
            any("after the first open check_at" in e for e in errors),
            errors)
        past_expiry = self._state_with_watchdog(
            "armed; mode=cron; id=example-run; "
            "poll every 3600 seconds; "
            "armed_at 2026-01-15T09:30:00+01:00; "
            "expires 2026-01-15T10:00:00+01:00")
        errors = validate_state.validate_state(
            past_expiry, returns_data=data)
        self.assertTrue(
            any("after the watchdog expires" in e for e in errors),
            errors)
        # A renewal wake before the check is legal.
        renewal = self._state_with_watchdog(
            "armed; mode=cron; id=example-run; "
            "poll every 3600 seconds; "
            "armed_at 2026-01-15T09:30:00+01:00; "
            "expires 2026-01-16T09:30:00+01:00")
        self.assertEqual(
            validate_state.validate_state(renewal, returns_data=data),
            [])
        # Hook poll keeps only the ceiling rule: a long interval
        # landing after the check is not the cron refusal.
        hook = self._state_with_watchdog(
            "armed; mode=hook; id=example-run; "
            "poll every 86400 seconds; "
            "armed_at 2026-01-15T09:30:00+01:00; "
            "expires 2026-01-16T09:30:00+01:00")
        errors = validate_state.validate_state(hook, returns_data=data)
        self.assertFalse(
            any("cron watchdog" in e for e in errors), errors)

    def test_attempts_before_first_formula_check_refused(self):
        data = json.loads(json.dumps(VALID_RETURNS))
        entry = data["entries"][0]
        # Checked after expected_by but before the formula first
        # check (16:29:30), attempts already incremented.
        entry["attempts"] = 1
        entry["last_checked_at"] = "2026-01-15T16:10:00+01:00"
        entry["check_at"] = "2026-01-15T16:25:00+01:00"
        data["updated_at"] = "2026-01-15T16:10:00+01:00"
        errors = validate_state.validate_expected_returns(
            json.dumps(data))
        self.assertTrue(
            any("cannot precede the formula check" in e
                for e in errors), errors)

    def test_watchdog_expires_must_cover_farthest_open_expiry(self):
        data, errors = validate_state.parse_expected_returns(
            json.dumps(VALID_RETURNS))
        self.assertEqual(errors, [])
        # Return expiry is 2026-01-16T09:30+01:00, check 16:29:30
        # on the 15th: a hook expiring after the check but before
        # the return expiry stops while the return is still open.
        hook = self._state_with_watchdog(
            "armed; mode=hook; id=example-run; poll every 60 seconds; "
            "armed_at 2026-01-15T09:30:00+01:00; "
            "expires 2026-01-15T20:00:00+01:00")
        errors = validate_state.validate_state(hook, returns_data=data)
        self.assertTrue(
            any("before the farthest open expiry_at" in e
                for e in errors), errors)
        self.assertFalse(
            any("before the first check_at" in e for e in errors),
            errors)
        # Covering exactly the farthest expiry is legal.
        covering = self._state_with_watchdog(
            "armed; mode=hook; id=example-run; poll every 60 seconds; "
            "armed_at 2026-01-15T09:30:00+01:00; "
            "expires 2026-01-16T09:30:00+01:00")
        self.assertEqual(
            validate_state.validate_state(covering, returns_data=data),
            [])
        # The cron reserve records its renewal wake: expiring
        # before the return expiry is legal when the single wake
        # lands inside the armed window, before the deadline.
        cron = self._state_with_watchdog(
            "armed; mode=cron; id=example-run; "
            "poll every 3600 seconds; "
            "armed_at 2026-01-15T09:30:00+01:00; "
            "expires 2026-01-15T10:30:00+01:00")
        self.assertEqual(
            validate_state.validate_state(cron, returns_data=data), [])

    def test_cron_wake_after_claimed_expiry_refused(self):
        data = json.loads(json.dumps(VALID_RETURNS))
        entry = data["entries"][0]
        entry["status"] = "received"
        entry["received_at"] = "2026-01-15T17:00:00+01:00"
        entry["evidence"] = "fictional report"
        entry["claim"] = {
            "by": "coordinator chat",
            "claimed_at": "2026-01-15T17:05:00+01:00",
            "idempotency_key": "example-run:review-verdict-u2:u1",
        }
        # Claimed expiry is 2026-01-16T09:30+01:00; a cron wake
        # after it misses the claimed-unreconciled wake.
        late = self._state_with_watchdog(
            "armed; mode=cron; id=example-run; "
            "poll every 86400 seconds; "
            "armed_at 2026-01-15T10:00:00+01:00; "
            "expires 2026-01-16T12:00:00+01:00")
        errors = validate_state.validate_state(late, returns_data=data)
        self.assertTrue(
            any("claimed expiry_at" in e for e in errors), errors)
        # A renewal wake before the claimed expiry is legal even
        # though the armed window ends before that expiry.
        renewal = self._state_with_watchdog(
            "armed; mode=cron; id=example-run; "
            "poll every 3600 seconds; "
            "armed_at 2026-01-15T09:30:00+01:00; "
            "expires 2026-01-15T10:30:00+01:00")
        self.assertEqual(
            validate_state.validate_state(renewal, returns_data=data),
            [])

    def test_huge_poll_and_attempts_refuse_in_plain_words(self):
        state = self._state_with_watchdog(
            "armed; mode=hook; id=example-run; poll every "
            + "9" * 5000
            + " seconds; armed_at 2026-01-15T09:30:00+01:00; "
            "expires 2026-01-16T09:30:00+01:00")
        errors = validate_state.validate_state(state)
        self.assertTrue(
            any("exceeds the declared maximum" in e for e in errors),
            errors)
        self.assertEqual(validate_state.MAX_ATTEMPTS,
                         detect_watchdog.MAX_ATTEMPTS)
        data = json.loads(json.dumps(VALID_RETURNS))
        data["entries"][0]["attempts"] = 100000
        errors = validate_state.validate_expected_returns(
            json.dumps(data))
        self.assertTrue(
            any("attempts must be an integer between" in e
                for e in errors), errors)
