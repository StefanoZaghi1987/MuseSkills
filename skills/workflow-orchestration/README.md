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

Before Phase 1, the agent names the kind and size of work. It names the route and the tool or generic fallback per phase. It also names the gates and allowed effects. An effect outside the declaration stops the work and redeclares the route before it runs. Questions come after researching the facts, with hypotheses, trade-offs and a motivated recommendation. Gates present a plain-language decision sheet beside the full artefact, checked first by a reviewer in a fresh chat. Merge and release are separate gates.

The skill is a complete heart on its own. Think of it as the conductor. Declared external enhancers deepen a phase. The two explanation sisters deepen an explanation layer. Enhancers are never required. Refusing one leaves the named generic fallback governing. Level One enhancers are proposed with the skill. Level Two enhancers are proposed when a declared route first requires one. Pure information and comparative analysis trigger no interview. Small clear work uses the smallest declared form.

Optional pieces are proposed separately. They are never installed silently.

| Layer | Role | If absent |
| --- | --- | --- |
| Heart | Route, gates, effects, stop and fallback | No workflow orchestration |
| Fragment | Reminds every chat to declare the route | Invoke the skill on request |
| Enhancer | Specialist work in one phase or layer | Named generic fallback governs |
| Companion source | Deeper meaning or specialist source | Heart stays complete; declared loss applies |

The always-active workflow-orchestration fragment is installed only with your consent. It goes into your instance rules. It reminds every chat to declare the route before non-trivial work. Refusing it leaves the skill invocable on request. The automatic trigger is declared inactive. Its consent is independent from the context-transparency convention.

The three companions are ClaudeHarness, OrchestrationLab plan-run and ClaudeSkills. Their comparable profiles are in the [user guide](../../docs/workflow-orchestration.md#choices-you-can-refuse). All three declared companions are offered in selective installation. They are offered as vendoring: a pinned local copy of the source, with its licence shown. Pin and licence are shown. Each companion is refusable on its own. Refusing ClaudeHarness leaves this heart complete for the essential. The loss is declared before you choose.

Plan-run prepares and closes the run of an approved development plan. It scales down to a single session for one or two units. Installing it does not choose the execution form. The form is chosen at the plan gate. The single session is always among the alternatives. Refusing it leaves the other execution forms governing. It never declares the route or approves the work. It never writes the specification or the plan. It never builds the units. No token saving is guaranteed. Its platform limits are declared before you choose. They include Claude Code context hooks and paid-session scripts. Paid sessions, unattended work and parallel writers each need an explicit yes.

The document companion, ClaudeSkills, is the source of nine Level Two enhancers. Seven document skills cover meeting reports, manuals, summaries and translations. They also cover use cases, website documents and operational documentation. Two consolidation skills keep specifications and comments truthful at closing. Accepting the companion only keeps the source locally. It enables none of the nine. Each skill is offered on its own when a route first needs it. It is then made invocable from that local copy. Refusing the companion does not refuse the skills. They can be installed alone from their origin. Platform limits are declared before you choose. Consolidation skills need local files, a local git repository and Python 3.12 or newer. Document skills build Word, XLSX, PDF or Markdown. They use platform document tools or local Python libraries. A missing library is asked about before any download.

Long work under this skill follows the generated context core copy it carries. That copy is byte-identical to the one editable source in the repository. It keeps three meters separate. It requires measurement and one context line. State is checkpointed on disk. Resume contract and expected returns are recorded. Compaction is managed by default. A fresh chat needs the decision test and visibility protocol. Review is never cut for context or quota. The full procedure lives in context-handover when installed. The core is the minimum without it.

A local formulation may contradict the heart. Review profiles realised as gate subagents are one example. The correction is a declared local override in configuration and the register. It is reapplied and re-verified at every sync. A companion source is never edited for this. The default is earned in a light pilot on three real cases. Simple measures and success criteria are declared in advance. Exactly one case with a real question round carries an HTML question sheet as a declared pilot. Its wake limit is re-verified first. If no case has a real question round, the HTML axis is declared unexercised.

Output follows the shared output quality core. It is understandable on its own. Concepts come before technique. Language is declared. Documents are readable. The full contract lives in explain-clearly when installed.

## Data levels

This skill needs no personal data at any level.

| Field | Class | Without it |
| --- | --- | --- |
| Task, decisions and approvals | Necessary, not stored | Nothing to orchestrate. |
| Standing preferences: declaration language, question form, preferred rhythm, worker chat names | Optional, stored locally | General defaults apply. |
| Anything beyond the task | Never requested | — |

## Portability

Portability: **portable core**. The route declaration, scale, question logic, decision sheet and fallbacks are plain text and travel anywhere. Where this platform realises the heart differently, the closed list in [references/declared-exceptions.md](references/declared-exceptions.md) is the single source; outside that list no divergent logic is allowed.

## Example

You ask for a non-trivial feature with unclear intent. Muse declares the route first, interview then grilling, generic fallbacks named for any enhancer you refused, specification and plan gates ahead, allowed effects listed. It researches doubtful facts before asking. It asks with hypotheses and a recommendation. It presents the specification with its decision sheet. Fresh review comes before your approval. If the work grows mid-way, it stops, redeclares at the new size, and names the added gates before continuing.
