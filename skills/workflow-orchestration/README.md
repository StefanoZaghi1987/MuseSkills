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

The skill is a complete heart on its own: declared external enhancers deepen a phase, or an explanation layer for the two explanation sisters, and are never required, and refusing one leaves the named generic fallback governing. Level One enhancers are proposed with the skill; Level Two enhancers are proposed when a declared route first requires one. Pure information and comparative analysis trigger no interview, and small clear work uses the smallest declared form.

Optional pieces are proposed separately and never installed silently. The always-active workflow-orchestration fragment, installed only with your consent into your instance rules, reminds every chat to declare the route before non-trivial work; refusing it leaves the skill invocable on request, with the automatic trigger declared inactive, and its consent is independent from the context-transparency convention. All three declared companions are offered in selective installation as vendoring (a pinned local copy of the source, with its licence shown) with pin and licence, each refusable on its own. Refusing the software-workflow companion leaves this heart complete for the essential, with the loss declared before you choose. The execution companion prepares and closes the run of an approved development plan and scales down to a single session for one or two units; installing it does not choose the execution form, which is chosen at the plan gate with the single session always among the alternatives, and refusing it leaves the other execution forms governing. It never declares the route or approves the work. It never writes the specification or the plan, and it never builds the units. No token saving is guaranteed. Its platform limits are declared before you choose: Claude Code context hooks and paid-session scripts, with an explicit yes for paid sessions, unattended work and parallel writers. The document companion, ClaudeSkills, is the source of nine Level Two enhancers: seven document skills for meeting reports, manuals, summaries, translations, use cases, website documents and operational documentation, and two consolidation skills that keep specifications and comments truthful at closing. Accepting it only keeps the source locally and enables none of the nine; each is offered on its own when a route first needs it and is then made invocable from that local copy, and refusing the companion does not refuse the skills, which can be installed alone from their origin. Its platform limits are declared before you choose: the consolidation skills need local files, a local git repository and Python 3.12 or newer, and the document skills build Word, PDF or Markdown with the platform document tools or local Python libraries, asked before any download.

Long work under this skill follows the generated context core copy it carries, byte-identical to the one editable source in the repository — three meters never conflated, measurement and one context line, state checkpointed on disk, resume contract and expected returns recorded, managed compaction by default, fresh chat only by decision test and visibility protocol, review never cut for context or quota; the full procedure lives in context-handover when installed, and the core is the minimum without it.

A local formulation that contradicts the heart, such as review profiles realised as gate subagents, is corrected as a declared local override in configuration and the register, reapplied and re-verified at every sync, never by editing a companion source. The default is earned in a light pilot on three real cases, with simple measures and success criteria declared in advance; exactly one case with a real question round carries an HTML question sheet as a declared pilot, after its wake limit is re-verified, and if no case has a real question round the HTML axis is declared unexercised.

Output follows the shared output quality core: understandable on its own, concepts before technique, declared language, readable documents; the full contract lives in explain-clearly when installed.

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

You ask for a non-trivial feature with unclear intent. Muse declares the route first, interview then grilling, generic fallbacks named for any enhancer you refused, specification and plan gates ahead, allowed effects listed. It researches the doubtful facts before asking, asks with hypotheses and a recommendation, and presents the specification with its decision sheet for fresh review before your approval. If the work grows mid-way, it stops, redeclares at the new size, and names the added gates before continuing.
