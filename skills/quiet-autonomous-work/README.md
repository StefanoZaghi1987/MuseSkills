# quiet-autonomous-work

Runs background or download-heavy work with the fewest interruptions: you answer once at the start, then the work runs quietly.

## How it works

```mermaid
flowchart TD
    A[Initial analysis: downloads, hosts, approvals, questions] --> B[All questions and approvals asked up front, in one block]
    B --> C[Essential work first, inside what is approved]
    C --> D[Optional work, only if already approved]
    D --> E[Closing summary: done, skipped, decided autonomously]
```

Before starting, Muse inventories everything the work may need and asks you everything at once. Essential work runs first, in an order that leaves a usable result. Optional candidates that would need a new approval are dropped, not chased. The closing summary names what was skipped and every autonomous decision you might want to revisit.

Long work under this skill follows the generated context core copy it carries, byte-identical to the one editable source in the repository — three meters never conflated, measurement and one context line, state checkpointed on disk, resume contract and expected returns recorded, managed compaction by default, fresh chat only by decision test and visibility protocol, review never cut for context or quota; the full procedure lives in context-handover when installed, and the core is the minimum without it.

Output follows the shared output quality core: understandable on its own, concepts before technique, declared language, readable documents; the full contract lives in explain-clearly when installed.

## Data levels

This skill needs no personal data at any level.

| Field | Class | Without it |
| --- | --- | --- |
| Task, approvals and decisions | Necessary, not stored | Nothing to run quietly. |
| Standing autonomy and style preferences | Optional, stored locally | Asked up front each time. |
| Anything beyond the task | Never requested | — |

## Portability

Portability: **portable core**. The method is plain text and travels anywhere. The approval-prompt details describe Muse; another assistant applies the same logic to its own confirmation system.

## Example

You ask for a benchmark of local transcription models and say "work autonomously, do not disturb me". Muse first lists the models already installed, the one new download that is essential and the three optional candidates, asks for the single approval that covers them, runs the essential set, skips what was not approved, and closes with a summary of what ran, what was skipped and what that narrows.
