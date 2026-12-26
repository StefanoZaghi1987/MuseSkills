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


Output follows the shared output quality core: understandable on its own, concepts before technique, declared language, readable documents; the full contract lives in explain-clearly when installed.

## Data levels

This skill needs no personal data at any level.

| Field | Class | Without it |
| --- | --- | --- |
| Your stated rules and access to the system | Necessary, not stored | A method without evidence. |
| Learned audit preferences | Optional, stored locally | Defaults apply. |
| Credentials or unrelated data | Never requested | — |

## Portability

Portability: **portable**. A plain-text method for any assistant that can read the system it audits. No connectors or scheduled jobs are required by the method itself.

## Example

Your listening queue keeps showing an old unfinished episode first and new episodes never appear. The audit checks fetching, classification, registration, ordering and cutting across every source, finds the implicit precedence and the early cut, proposes the minimal fix and the robustness package, waits for your confirmation, then regenerates the queue and verifies the ordering against your rules.
