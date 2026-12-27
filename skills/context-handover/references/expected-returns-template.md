# Expected-returns register template

The register is structured JSON beside the state file, under the same durable-location rule: never a temporary folder, and never a public repository when it contains private material. It records every return the run is waiting for — a chat report, a subagent report, a review verdict, a scheduled run, an external reply or an approval — so a pause, a quota stop or a missed wake does not turn into an unverified assumption that the return arrived, failed or is still coming.

Copy this form to `expected-returns.json` beside the state and keep the state's open-entries summary reconciled with it. Open means `expected`, or `received` but not yet reconciled into state and the next step. An expired return is reconciled, not assumed failed: check the origin, record what is known, then retry, escalate or cancel under the resume contract.

```json
{
  "schema_version": 1,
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
      "idempotency_key": "example-run:review-verdict-u3:checkpoint-u3"
    }
  ]
}
```

## Schema

Top level, exactly these fields: `schema_version` is `1`; `run_id` names the run; `updated_at` is an ISO datetime with timezone; `entries` is a list, possibly empty when no chain is open.

Each entry, exactly these fields:

| Field | Meaning |
|---|---|
| `id` | Stable unique id for this expected return |
| `kind` | `chat-report`, `subagent-report`, `review-verdict`, `scheduled-run`, `external-reply` or `approval` |
| `origin` | Who or what owes the return |
| `return_to` | Where the return must land |
| `created_at` | ISO datetime with timezone when the expectation was recorded |
| `expected_by` | ISO datetime with timezone when it should normally arrive |
| `expiry_at` | ISO datetime with timezone after which it is reconciled as expired if still missing |
| `status` | `expected`, `received`, `reconciled`, `expired` or `cancelled` |
| `last_checked_at` | ISO datetime with timezone of the last reconciliation check |
| `received_at` | ISO datetime with timezone for `received` and `reconciled`; otherwise `null` |
| `evidence` | Pointer to the report, verdict, message or state entry that proves receipt; required for `received` and `reconciled`, optional note for `expired` and `cancelled`, `null` while `expected` |
| `next_action_on_expiry` | The recorded next action if expiry passes without the return |
| `idempotency_key` | Stable unique key for this expectation, so a duplicate return is reconciled once, not acted on twice |

Validate with `scripts/validate_state.py <state-file>`: the register beside the narrative state is mandatory and imposed with no flag, as is structured `state.json` beside it; neither beside file is optional. The validator proves schema, dates, unique ids and idempotency keys, status fields and agreement with the state's open summary and structured open returns. It does not prove the return truly arrived; evidence and review carry that.
