# Expected-returns register template

The register is structured JSON beside the state file, under the same durable-location rule: never a temporary folder, and never a public repository when it contains private material. It records every return the run is waiting for — a chat report, a subagent report, a review verdict, a scheduled run, an external reply or an approval — so a pause, a quota stop or a missed wake does not turn into an unverified assumption that the return arrived, failed or is still coming.

Copy this form to `expected-returns.json` beside the state and keep the state's open-entries summary reconciled with it. Open means `expected`, or `received` but not yet reconciled into state and the next step. An expired return is reconciled, not assumed failed: check the origin, record what is known, then retry, escalate or cancel under the resume contract.

```json
{
  "schema_version": 2,
  "run_id": "example-run",
  "updated_at": "2026-01-15T11:05:00+01:00",
  "entries": [
    {
      "id": "review-verdict-u3",
      "kind": "review-verdict",
      "origin": "U3 review chat",
      "return_to": "coordinator chat",
      "created_at": "2026-01-15T11:05:00+01:00",
      "expected_by": "2026-01-15T16:00:00+01:00",
      "expiry_at": "2026-01-16T11:05:00+01:00",
      "status": "expected",
      "last_checked_at": "2026-01-15T11:05:00+01:00",
      "received_at": null,
      "evidence": null,
      "next_action_on_expiry": "check the review chat, announce the expired return, and ask before opening a replacement review",
      "idempotency_key": "example-run:review-verdict-u3:checkpoint-u3",
      "check_at": "2026-01-15T16:29:30+01:00",
      "evidence_path": "returns/review-verdict-u3.md",
      "attempts": 0,
      "claim": null
    }
  ]
}
```

## Schema

Top level, exactly these fields: `schema_version` is `2` (schema `1`, without the four watchdog fields below, is accepted only with no open returns and refuses in plain words while a chain is open, because the watchdog cannot watch it); `run_id` names the run; `updated_at` is an ISO datetime with timezone; `entries` is a list, possibly empty when no chain is open.

Each entry, exactly these fields:

| Field | Meaning |
|---|---|
| `id` | Stable unique id for this expected return, in the one id grammar `^[A-Za-z0-9][A-Za-z0-9._-]*$` with `..` refused — the same grammar governs `run_id` and the watchdog id, because an id names files inside `returns/` and cannot escape it |
| `kind` | `chat-report`, `subagent-report`, `review-verdict`, `scheduled-run`, `external-reply` or `approval` |
| `origin` | Who or what owes the return |
| `return_to` | Where the return must land |
| `created_at` | ISO datetime with timezone when the expectation was recorded |
| `expected_by` | ISO datetime with timezone when it should normally arrive |
| `expiry_at` | ISO datetime with timezone after which it is reconciled as expired if still missing |
| `status` | `expected`, `received`, `reconciled`, `expired` or `cancelled` |
| `last_checked_at` | ISO datetime with timezone of the last reconciliation check |
| `received_at` | ISO datetime with timezone for `received` and `reconciled`; otherwise `null` |
| `evidence` | Pointer to the report, verdict, message or state entry that proves receipt; required for `received` and `reconciled`, optional note for `expired` and `cancelled`, `null` while `expected`. A return received after `expiry_at` is late and this field declares it with the word `late` — this register field is the exact surface the validator checks; the evidence file's verdict says late too, for the reader |
| `next_action_on_expiry` | The recorded next action if expiry passes without the return |
| `idempotency_key` | Stable unique key for this expectation, so a duplicate return is reconciled once, not acted on twice |
| `check_at` | ISO datetime with timezone of the next due check, computed by the coded formula (grace 10 percent of the expected duration, 5 to 30 minutes; rearm 15, 30, 60, then 60 minutes, capped at `expiry_at`); required while `expected`, retained afterwards |
| `evidence_path` | `returns/<id>.md`, where the worker writes evidence before its return message; `null` only for a return with no worker file, whose due check is the only wake reason |
| `attempts` | Integer count of due checks already made, between 0 and 10000; drives the rearm formula. A larger count is corruption and refuses, in the validator and the detector alike |
| `claim` | `null` until received; from `received` onward exactly `by`, `claimed_at` and `idempotency_key`, reflected from the exclusively created `returns/<id>.claim` file that decides taking charge exactly once; that file is exactly three lines, in order, `claimed_by=<who>`, `claimed_at=<ISO datetime with timezone>` and `idempotency_key=<this entry's key>`, and an empty or incoherent claim file — `claimed_at` before `created_at` or in the future included — refuses in plain words instead of suppressing the wake. A claim won at a due check whose outcome is `expired` or `cancelled` is not reflected here; its audit trail is the claim file, the ledger and the state |

Validate with `scripts/validate_state.py <state-file>`: the register beside the narrative state is mandatory and imposed with no flag, as is structured `state.json` beside it; neither beside file is optional. The validator proves schema, dates, unique ids and idempotency keys, status fields, the `check_at` formula, claim relations, a late return declaring itself late in the register `evidence` field, the watchdog id equal to the run id, a cron wake landing no later than the first open deadline — an expected `check_at` or a received return's `expiry_at` — or `expires`, watchdog `expires` covering the farthest open `expiry_at` unless that cron wake is the recorded renewal inside the armed window, `attempts` incremented only at a formula due check and inside its cap, and agreement with the state's open summary and structured open returns; open returns with a disarmed watchdog refuse outside manual policy. It does not prove the return truly arrived, or that the platform hook exists; evidence, arming verification and review are the evidence for those. `scripts/detect_watchdog.py` reads this register and decides silent, wake-evidence, wake-due or wake-claimed-unreconciled — a claimed return still open at `expiry_at` — without writing anything, and refuses malformed entries in plain words instead of deciding silent: unique ids and idempotency keys, `created_at` ≤ `expected_by` ≤ `expiry_at`, `last_checked_at` no earlier than `created_at`, `check_at` inside `expected_by`..`expiry_at` whenever present, a register claim only from `received` onward, and a coherent claim file with `claimed_at` between `created_at` and now. That list is the detector's whole claim: the exact formula value of `check_at`, `received_at` and evidence relations, and the text fields are the validator's proof, and an entry malformed only there still wakes at its recorded check or at expiry. Two loud edges are declared, never silence: a poll between a claim file's exclusive creation and its three lines being written, a claim file or this register carrying a UTF-8 byte-order mark (CRLF is accepted; both files are plain UTF-8 without a byte-order mark), or a `claimed_at` ahead of the detector's clock each refuse exit 2 instead of suppressing or deciding, throttled as a register error; and a closed entry malformed in a detector-proved relation refuses the whole decision exit 2 even beside an open return already due, so the exit-2 wake replaces the due wake and the wake reason and per-return repeat budget are lost to that throttle until coordination repairs the closed entry — never silence past expiry, because the refusal itself wakes coordination.
