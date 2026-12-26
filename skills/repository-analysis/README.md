# repository-analysis

Analyse one focal repository, alone or compared with one or more repositories yours or anyone else's.

## How it works

```mermaid
flowchart TD
    A[Configuration: roles, purpose, recipient] --> B[Read each repository read-only]
    B --> C[Core: facts, ideas, direction]
    C --> D{At least two repositories?}
    D -- Yes --> E[Comparison module]
    D -- No --> F[Verdict]
    E --> F
    F --> G{Proposal recipient?}
    G -- Yes --> H[Proposals module]
    G -- No --> I[Decisions that remain yours]
    H --> I
```

The scheduled `repository-watch` automation is only the trigger: cadence, baseline, silence when unchanged, delivery. This skill is the reusable core, on demand or scheduled.

## Data levels

| Field | Class | Zero stored | Partial | Complete |
|---|---|---|---|---|
| Focal repository | necessary | asked on the spot | stored | stored |
| Comparison repositories | optional | none | stored | stored with baselines |
| Proposal recipient | optional | none | stored | stored |
| Purpose and focus | optional | asked | stored | stored |
| Credentials | never requested | never | never | never |

## Portability

Portable core: the analysis works in any assistant that can read the repositories; scheduled watching is Muse only.

## Learning

Corrections are codified in local configuration with scope and undo, and survive updates unless you delete them.
