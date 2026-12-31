# Ledger template

The ledger is append-only and small: one line per event, per chat, so the history of a conversation's context is auditable without bloating the state. It lives beside the state file, under the same durable-location rule: never a temporary folder, never a public repository when it contains private material. Quota values and conversation content stay out of a public ledger; record the colour and the event, not personal numbers.

Writing is event-driven, never per message and never on a timer alone. Events: `measurement`, `compaction`, `subagent-batch`, `hand-over`, `checkpoint`, `review`, `resume`, `return`, `watchdog`. A line is:

```text
<YYYY-MM-DD HH:MM> | <event> | <chat label> | <detail>
```

Detail carries what the event needs and nothing more: for a measurement, the estimated tokens, window, percentage of the compaction trigger and colour, declared as an estimate; for a compaction, how it was detected and what was re-anchored from disk; for a subagent batch, count, purpose and what returned; for a hand-over, origin, destination title, which decision-test condition held, and where the report returns; for a checkpoint, the state location and unit boundary; for a review, staffing, verdict and where findings were recorded; for a resume, policy, claim id and checkpoint; for a return, register id, status change and evidence pointer; for a watchdog, armed and verified with mode, cadence and expiry, woke with return id and reason, re-armed after a live check, expired unclaimed with the gap, or disarmed when the chain closed.

Example, with fictional values:

```text
2026-01-15 09:30 | measurement | coordinator | baseline ~60,000/200,000 estimated tokens, 35% of trigger, green
2026-01-15 11:05 | checkpoint | coordinator | unit U2 verified, state updated before review
2026-01-15 11:10 | hand-over | coordinator | fresh-eyes review of U2, report returns to coordinator
2026-01-15 14:40 | compaction | coordinator | detected by occupancy drop, re-anchored from state, no decision rested only on the summary
2026-01-15 15:00 | subagent-batch | coordinator | 2 checks inside U3, conclusions returned, detail in files
2026-01-15 16:20 | review | U3 review | fresh reviewer plus code-review-and-quality, verdict recorded in state
2026-01-15 17:00 | return | coordinator | review-verdict-u3 received, evidence in state, reconciliation pending
2026-01-15 17:05 | watchdog | coordinator | disarmed, chain closed after reconciliation
2026-01-16 09:30 | resume | coordinator | announce-and-ask, user approved continuation, claim resume-u4-1 recorded
```

Validate with `scripts/validate_state.py <state-file> --ledger <ledger-file>` (structured `state.json` and the `expected-returns.json` register beside the narrative state are mandatory and imposed with no flag): every non-empty, non-heading line must match the line form and a known event. The validator proves form, not truth; the state file and the restart test carry completeness.
