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
    F --> G{Proposal recipients?}
    G -- Yes --> H[Proposals module]
    G -- No --> I[Decisions that remain yours]
    H --> I
```

The scheduled `repository-watch` automation is only the trigger: cadence, baseline, silence when unchanged, delivery. This skill is the reusable core, on demand or scheduled. When you declare a canonical prompt file — one plain-text file in your private instance, the single source — every run reads it fresh, so editing it propagates everywhere. Without one, the skill's own text is the bundled core. Issue and pull-request comments inside the declared budget count as change signals. Decided boundaries can be archived by type and checked before proposing. Technical evaluation is delegated by default, with your explicit request for options always winning.

Long work under this skill follows the generated context core copy it carries, byte-identical to the one editable source in the repository — three meters never conflated, measurement and one context line, state checkpointed on disk, resume contract and expected returns recorded, managed compaction by default, fresh chat only by decision test and visibility protocol, review never cut for context or quota; the full procedure lives in context-handover when installed, and the core is the minimum without it.

The plain conclusion about what changed stands in the one-line answer; its technical detail comes after a brief concept map, unless you explicitly ask for delta only. No visible chat cites the document or appendices before delivery without the labelled openable draft present there. Delivery is two layers by default under the shared output quality core, and under the full explain-clearly contract when installed: a chat layer understandable on its own and a document layer with file evidence, delivered as a native attachment. A configured single layer is honoured instead and carries concepts, differences, verdict and decisions standalone, with no document promised. Before writing, the concept map is built: mental model in one plain sentence, concepts it stands on in reader order with base concepts re-presented briefly, one concrete case crossing the system, the view decided. Architecture, flow, state and system comparisons carry a view in the form the surface renders, or a declared exception — under the trigger the only exceptions are an explicit user request for text only or a surface that cannot carry any view, both declared. No cap on themes, sentences or length in any form, and delivery never recompresses a scheduled or delegated report into a brief layer. An analysis that fails the quality gate, or whose promised document is unreachable, is not complete, and no baseline advances on it.

## Data levels

| Field | Class | Zero stored | Partial | Complete |
|---|---|---|---|---|
| Focal repository | necessary | asked on the spot | stored | stored |
| Comparison repositories | optional | none | stored | stored with baselines |
| Proposal recipients | optional | none | stored | stored |
| Purpose and focus | optional | asked | stored | stored |
| Canonical prompt file | optional | bundled skill core, declared | declared private path, read each run | declared private path, read each run |
| Typed boundary archive | optional | none, check declared vacuous | stored | stored with dates and reopen conditions |
| Baseline and comment state | optional | first run is a full scan | identifiers, update times, hashes | identifiers, update times, hashes |
| Delegation preference | optional | delegated by default | stored | stored |
| Credentials | never requested | never | never | never |

## Portability

Portable core: the analysis works in any assistant that can read the repositories; scheduled watching by scheduled job is Muse only. Prerequisites: read access to the configured repositories.

## Learning

Corrections are codified in local configuration with scope and undo, and survive updates unless you delete them.
