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

Delivery is two layers under the shared output quality core, and under the full explain-clearly contract when installed: a chat layer understandable on its own, starting from the basics, theme by theme, with no cap on themes or length, and a document layer with the component-by-component deep dive, file evidence, a map above 300 lines and appendices as separate linked files. Language is declared in configuration or follows the conversation. The document is delivered as a native attachment the user can open and download from the message, appendices reachable from it. An analysis that fails the quality gate, or whose document is unreachable, is not complete, and no baseline advances on it.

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
