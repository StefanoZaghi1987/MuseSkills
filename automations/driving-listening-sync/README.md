# Automation recipe: driving listening sync

```mermaid
flowchart TD
    A[Scheduled sync] --> B[Fetch every configured source]
    B --> C[Per-source report: new, failed, filtered]
    C --> D{Changed or failed?}
    D -- No --> E[Silence]
    D -- Yes --> F[Rebuild queue, report once]
```
Optional module of the `driving-listening-queue` skill. A scheduled synchronisation that keeps candidates and the queue fresh before you ask.

## Recipe

- **Cadence**: daily by default, before the usual departure time; the user chooses.
- **Work**: fetch every configured source, update candidates, rebuild the queue with the ordering rules, and record a per-source sync report: new items, failures with both primary and fallback errors, fallback provenance, and filtered counts by kind, language, topic and backlog.
- **Visibility rule**: the report is kept with the queue, so a source that silently stops delivering new items is visible at the next glance, not discovered on the road.
- **Silence rule**: no message when nothing changed and no failure occurred. Failures are reported once, with the source named and both errors declared; a source recovered by fallback is reported as recovered, with dates explicitly absent.
- **Ledger rule**: synchronisation never marks anything listened. Only the user's report moves markers.

## Setup choices

Cadence, departure time, whether a ready queue is posted in chat or only kept in the Space. Either way the queue arrives as one ready link verified to resolve, on its own line with a clear label, or inside the presented Space; a bare playlist name or unverified link is not delivery. Removing the automation leaves the skill fully working on request.

## Data levels

| Field | Class | Without it |
| --- | --- | --- |
| Configured sources | Necessary | Nothing to sync; the skill asks for sources on request. |
| Cadence and departure time | Optional | Daily default at a time you confirm at setup. |
| Location and calendar | Never requested | Sync follows the clock you chose, not where you are. |

## Portability

Portability: **Muse only**. Prerequisites: scheduled jobs, the driving-listening-queue skill, accounts on the configured platforms.

Idempotency: a run records source outcomes with timestamps; a failure already reported is not reported again until its state changes. Runs never overlap with manual queue preparation; the later writer wins and says so in the report.

## Learning from corrections

Corrections about sync cadence and source filters are codified in local configuration, never in this template: current request first, learned rule second, default last. A one-off correction is not a permanent rule until you confirm it; every learned rule can be reviewed and undone.
