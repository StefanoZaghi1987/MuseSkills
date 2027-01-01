# context-handover

Makes context, quota, resumption and hand-over visible and managed: Muse measures the three meters, checkpoints canonical state on disk, records the resume contract and expected returns under an armed, verified watchdog, stays in the conversation with managed compaction by default, and opens a fresh conversation only where that genuinely helps — never silently, and never just because a number crossed a line.

## How it works

```mermaid
flowchart TD
    A[Measure at the codified points] --> B{Guardrail or decision test}
    B -->|green or yellow| C[Continue, checkpoint state at boundaries]
    B -->|red| D[Stable point, verify, write state and resume contract, stay]
    D --> E[Managed compaction: prepare before, re-anchor after]
    B -->|fresh-eyes, substantial unit, pollution, parallelism| F[Fresh chat under the visibility protocol]
    F --> G[Restart verified from files, report returns to origin]
    C --> H[One context line at the close]
    E --> H
    G --> H
```

Three meters, never conflated: context is per conversation and estimated, plan quota is aggregate and a percentage, subagent contexts are separate windows whose reports return to the coordinator. Before substantial work you get a preventive estimate with the required review as a non-optional line. Yellow finishes the unit and checkpoints; red reaches a stable point and stays, managing compaction; quota red warns before starting, you decide, and scope, quality, subagents and review are never cut — the lever is time, with the resume contract and expected returns recorded before stopping. A fresh chat opens only for fresh-eyes review, a substantial planned unit with verified state, demonstrated pollution, or real parallelism, always announced in the origin chat with exact title, return, your action, the chat's fate and the intermediate state of anything it cites, explained in a first message that stands alone with no pending citation, and closed by a report that returns; worker chats are designed to be opened, so silent means no action needed and nothing cited that you cannot open there, never invisibility. State lives in a durable workspace location as a narrative file carrying why, decisions and chronicle, structured `state.json` beside it carrying the governed fields with a generated summary block materialised into the narrative, an append-only ledger and a structured expected-returns register; `state.json` and the register beside the narrative state are mandatory, imposed by the included validator with no flag, and completeness is proven by a restart test. Resumption is automatic only inside an approved run, announce-and-ask by default, or manual when declared; taking charge is an exactly-once claim, expired returns are reconciled rather than assumed failed, and one watchdog per run is armed and verified before the work chat opens, waking coordination on the worker's evidence file or at the recorded check time, only while a chain is open. There is no quota event, missed executions are not recovered, and manual-declared waiting is a declaration, not a protection, and the work opens under it only after the user explicitly accepts it.

This skill carries the generated context core copy, byte-identical to the one editable source `shared/context-core.md` in the repository and to the copies in the long-work skills — quiet-autonomous-work, verify-codified-routine, repository-analysis and workflow-orchestration — so installing one of them alone never loses the minimum even without this skill or the always-on convention; the catalog proposes this skill alongside each of them as an enhancement, never a requirement. Do not edit the generated copy; edit the source and regenerate. No semantic absence elsewhere is promised: a reformatted copy elsewhere is a quotation or drift to correct in review.

Output follows the shared output quality core: understandable on its own, concepts before technique, declared language, readable documents; the full contract lives in explain-clearly when installed.

## Prerequisites

- A context meter and a quota reading where the harness exposes them; an unavailable meter is declared, never invented.
- A durable workspace location for narrative state, structured `state.json`, ledger and expected-returns register; never a temporary folder.
- Python 3 for the state validator and watchdog detector scripts; the procedure works without them, with the checks done by reading — but the validator script itself needs its detector sibling beside it, because it recomputes `check_at` from the one coded formula and refuses in plain words when the sibling is missing, so the two scripts travel together.
- A periodic local check that can wake the agent, or a scheduled wake as the declared reserve; with neither, waiting is declared manual before it starts.
- Optional: an imported handoff skill, which this skill wraps when installed; no hard dependency.

## Data levels

| Field | Class | Without it |
| --- | --- | --- |
| Meter readings, colour state, reset time | Necessary, not stored beyond the ledger event | The meters cannot be reported; the limit is declared. |
| State file, ledger and expected-returns register for the run | Necessary, stored locally in the durable location you choose | No checkpoint, no restart test, resumption and hand-over rest on the summary. |
| Reporting mode, thresholds, context-line language, resume default, watchdog cadence and maximum armed time, locations | Optional, stored locally | Provisional defaults apply: announce-and-ask resume, watchdog local check every 60 seconds, max armed 7 days, open chain only. |
| Conversation content beyond decisions and next step | Never requested | — |

State that contains private material never goes in a public repository, and quota values stay out of public files.

## Portability

Portability: **Muse only / portable core**. The decision test, state discipline, resume contract, expected-returns register, visibility protocol and review gate travel anywhere. The meter readings, compaction behaviour and fresh-chat mechanics describe Muse; another assistant applies the same logic to its own meters and conversation model, declaring what it cannot read. Honest limits: the triggering convention is behavioural, not deterministic; there is no compaction hook and no quota event; context readings are estimates; a subagent cannot self-measure; missed watchdog executions are not recovered and exhausted quota can block a useful wake; no meter can be added to the native chat interface from here.

## Example

A long development reaches red in the coordinator chat. Muse finishes the current unit, verifies it, writes state, and stays: compaction is prepared for, and when it is detected Muse re-reads the state, declares what was recovered from disk and what rests only on the summary, and continues. At the unit boundary the review gate asks for fresh eyes, so Muse announces a review chat in this conversation, opens it with a first message naming this conversation and where the report returns, and the reviewer works from specification, state and diff alone. The verdict is an expected return in the register until it comes back here and is reconciled into state; the closing context line names the meters, the compaction, the subagents used and the quota state.
