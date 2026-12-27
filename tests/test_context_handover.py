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

VALID_STATE = """# State: example-run
<!-- structured-state:start -->
Generated from state.json: run=open; units=U1=done,U2=not-started; approvals_given=["plan approved"]; approvals_still_required=["merge", "release"]; resume={"approval_scope": "none", "claim": "none", "policy": "announce-and-ask", "register": "expected-returns.json", "trigger": "user asks to continue or an expected return expires", "watchdog": "armed; poll every 60 minutes; armed_at 2026-01-15T09:30:00+01:00; expires 2026-01-16T09:30:00+01:00"}; next_step="U2, the next unit."; open_returns=["review-verdict-u2"].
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
- Watchdog: armed; poll every 60 minutes; armed_at 2026-01-15T09:30:00+01:00; expires 2026-01-16T09:30:00+01:00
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
2026-01-15 11:10 | watchdog | coordinator | armed, poll every 60 minutes, expires 2026-01-16 09:30
"""

VALID_RETURNS = {
    "schema_version": 1,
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
            "armed; poll every 60 minutes; "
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
            "- Watchdog: armed; poll every 60 minutes; armed_at "
            "2026-01-15T09:30:00+01:00; expires 2026-01-16T09:30:00+01:00",
            "- Watchdog: armed",
        )
        errors = validate_state.validate_state(mutated)
        self.assertTrue(any("poll cadence, armed_at and expiry" in e for e in errors))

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
                "- Watchdog: armed; poll every 60 minutes; armed_at "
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
            ("- Watchdog: armed; poll every 60 minutes", "- Watchdog: armed; poll every 999999 minutes",
             "cadence exceeds"),
            ("- Watchdog: armed; poll every 60 minutes; armed_at 2026-01-15T09:30:00+01:00; expires 2026-01-16T09:30:00+01:00",
             "- Watchdog: armed; poll every 60 minutes; armed_at 2026-01-15T09:30:00+01:00; expires 2026-02-16T09:30:00+01:00", "armed time exceeds"),
            ("- Watchdog: armed; poll every 60 minutes; armed_at 2026-01-15T09:30:00+01:00; expires 2026-01-16T09:30:00+01:00",
             "- Watchdog: armed; poll every 60 minutes; armed_at 2020-01-01T00:00:00+00:00; expires 2020-01-02T00:00:00+00:00", "already past"),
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
                "- Watchdog: armed; poll every 60 minutes; "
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
            "- Watchdog: armed; poll every 60 minutes; "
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
            "- Watchdog: armed; poll every 60 minutes; "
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
