# verify-codified-routine

Audits a routine, automation or implementation against the rules you stated, when it breaks, drifts or is about to change.

## How it works

```mermaid
flowchart TD
    A[Your stated rules] --> B[Wide analysis: every source and stage]
    B --> C[What is broken, what is latent, what holds]
    C --> D[Proposals: minimal fix vs robustness package]
    D --> E{Your confirmation}
    E -->|approved| F[Apply the fix]
    F --> G[Regenerate the real output and verify against the rules]
    E -->|not approved| H[Change nothing]
```

Your rules are the contract. The analysis covers the whole pipeline, not only the part you reported, because a silent failure in one source hides the next missing item. Nothing changes before you see the analysis and confirm the proposal. After the fix, the real output is regenerated and checked against your rules with concrete items.

Long work under this skill follows the generated context core copy it carries, byte-identical to the one editable source in the repository — three meters never conflated, measurement and one context line, state checkpointed on disk, resume contract and expected returns recorded, managed compaction by default, fresh chat only by decision test and visibility protocol, review never cut for context or quota; the full procedure lives in context-handover when installed, and the core is the minimum without it.

Output follows the shared output quality core: understandable on its own, concepts before technique, declared language, readable documents; the full contract lives in explain-clearly when installed.

## Data levels

This skill needs no personal data at any level.

| Field | Class | Without it |
| --- | --- | --- |
| Your stated rules and access to the system | Necessary, not stored | A method without evidence. |
| Learned audit preferences | Optional, stored locally | Defaults apply. |
| Credentials or unrelated data | Never requested | — |

## Portability

Portability: **portable core**. The audit method is plain text for any assistant that can read the system it audits, and no connectors or scheduled jobs are required by the method itself; the context core it carries describes Muse meters and chat mechanics, which another assistant applies to its own meters and conversation model, declaring what it cannot read.

## Example

Your listening queue keeps showing an old unfinished episode first and new episodes never appear. The audit checks fetching, classification, registration, ordering and cutting across every source, finds the implicit precedence and the early cut, proposes the minimal fix and the robustness package, waits for your confirmation, then regenerates the queue and verifies the ordering against your rules.
