# workflow-orchestration

Declares the route before non-trivial work, so phase tools are reached by signal instead of by the agent remembering to look for them.

The user guide, including the changed-rule manifest for consumer realignment, is [docs/workflow-orchestration.md](../../docs/workflow-orchestration.md).

## How it works

```mermaid
flowchart TD
    A[Non-trivial work] --> B[Declare route: kind, size, tools or fallbacks, gates, allowed effects]
    B --> C[Research facts, then ask with hypotheses and recommendation]
    C --> D[Specification with decision sheet, fresh-review gate]
    D --> E[Plan gate chooses the execution form]
    E --> F[Execute inside allowed effects, stop and redeclare on deviation]
    F --> G[Fresh review, human approval, closing summary]
```

Before Phase 1 the agent names the kind and size of work, the route, the tool or generic fallback per phase, the gates and the allowed effects. An effect outside the declaration stops the work and redeclares the route before it runs. Questions come after researching the facts, with hypotheses, trade-offs and a motivated recommendation. Gates present a plain-language decision sheet beside the full artefact, checked first by a reviewer in a fresh chat. Merge and release are separate gates.

The skill is a complete heart on its own: declared external enhancers deepen one phase each and are never required, and refusing one leaves the named generic fallback governing. Level One enhancers are proposed with the skill; Level Two enhancers are proposed when a declared route first requires one. Pure information and comparative analysis trigger no interview, and small clear work uses the smallest declared form.

Two optional pieces make the trigger automatic and the software detail complete, each proposed separately and never installed silently. The always-active workflow-orchestration fragment, installed only with your consent into your instance rules, declares the route in every chat; refusing it leaves the skill invocable on request, with the automatic trigger declared inactive, and its consent is independent from the context-transparency convention. The declared companions, a software-workflow companion and a Phase 4 run source, are offered as vendoring with pin and licence; refusing them leaves this heart complete for the essential, with the loss declared before you choose.

Long work under this skill follows the generated context core copy it carries, byte-identical to the one editable source in the repository — three meters never conflated, measurement and one context line, state checkpointed on disk, resume contract and expected returns recorded, managed compaction by default, fresh chat only by decision test and visibility protocol, review never cut for context or quota; the full procedure lives in context-handover when installed, and the core is the minimum without it.

A local formulation that contradicts the heart, such as review profiles realised as gate subagents, is corrected as a declared local override in configuration and the register, reapplied and re-verified at every sync, never by editing a companion source. The default is earned in a light pilot on three real cases, with simple measures, success criteria declared in advance and one HTML question sheet as a declared pilot whose wake limit is re-verified.

Output follows the shared output quality core: understandable on its own, concepts before technique, declared language, readable documents; the full contract lives in explain-clearly when installed.

## Data levels

This skill needs no personal data at any level.

| Field | Class | Without it |
| --- | --- | --- |
| Task, decisions and approvals | Necessary, not stored | Nothing to orchestrate. |
| Standing preferences: declaration language, question form, preferred rhythm, worker chat names | Optional, stored locally | General defaults apply. |
| Anything beyond the task | Never requested | — |

## Portability

Portability: **portable core**. The route declaration, scale, question logic, decision sheet and fallbacks are plain text and travel anywhere. The declared Muse exceptions in the skill references name where this platform realises the heart differently: question interface, fresh-chat gate reviewer, always-active fragment, native artefact delivery.

## Example

You ask for a non-trivial feature with unclear intent. Muse declares the route first, interview then grilling, generic fallbacks named for any enhancer you refused, specification and plan gates ahead, allowed effects listed. It researches the doubtful facts before asking, asks with hypotheses and a recommendation, and presents the specification with its decision sheet for fresh review before your approval. If the work grows mid-way, it stops, redeclares at the new size, and names the added gates before continuing.
