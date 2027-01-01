# Route declaration, checkable stop and scale

Read this reference when the size or kind of work is not obvious from the request, when a route deviates, or when a phase form must shrink to its smallest legal version.

## The declaration

The declaration happens before Phase 1, at the start of every non-trivial building or decision work, and is brief: kind of work, size, route chosen and why, tools per phase or named fallbacks, research expected, gates expected, execution form to decide at the plan gate, stop conditions, allowed effects per phase. For medium and large work it also enters the run state on disk. For small clear work the smallest legal form is one line naming intent and exit criterion. Pure information and comparative analysis declare no building route; the crossing into decision is where the declaration happens, and it says so.

## The checkable stop

The stop fires at every phase boundary, tool substitution, scope change or discovery invalidating the declared size. Compare the real work with the declaration: match means proceed; deviation means stop, declare the deviation and the new route, and ask approval when scope, cost, gates or execution form change. In approved autonomous work, record the deviation with its reason in state and report it at the gate; deviations inside the approved perimeter do not interrupt. Wrong-route signals: the plan does not sequence cleanly; a phase reopens a question believed closed; the session fills and the work is not finished. Each returns to the right phase instead of pushing on.

## Scale by size

Size is judged on observable signals, named in the declaration, never on adjectives: reversibility, number of surfaces touched, unknowns that change the result, duration beyond one session, external effects, cost in time and tokens.

| Size | Signals | Form |
| --- | --- | --- |
| Small | One surface, reversible, intent and exit criterion in a few lines | Smallest legal form declared in one line, proportional review, approval on the diff or the three lines |
| Medium | Several surfaces, or one decision costly to reverse | Written specification and plan, decision sheet, full gates, expected reading of the artefact |
| Large | Several units, several sessions, or structural unknowns | Map or capability map before single specifications, run with state and watchdog, multi-level review |

## Scale by kind

Kind decides artefact forms without imposing specification and plan where they do not serve. A software feature uses the five phases in canonical form. A bug enters through diagnosis, and the cause in one sentence is its specification; fixing the symptom is declared failure. Its gates stay due however short: specification and plan may collapse into a paragraph each, and each still gets fresh review and human approval, the first gate on the cause sentence and the second on the plan. The fast path never waives a due gate: a bug whose cause must be stated carries a normative clause, so no fast path, and a truly trivial change with no cause to state is declared small work, not a bug route. A document uses intent, structure with acceptance criteria, drafting, review, without a separate implementation plan unless large. A skill, routine, automation, Space or app is structured work and receives the full treatment, with a generalisation inventory when it is born from a local instance. Research or a decision uses questions and archiving under the question logic. Small personal or logistical work stays small even when important, with confirmation before external effects.

Skipping a phase is always a declared choice with a reason, never silence. Reducing a phase form to its smallest legal version is the normal scale.

## Artefact register: canonical or ephemeral, one home for paths

Every route keeps an artefact register in general form: one single place defines the paths, concrete paths are project configuration, and every other document names the register key instead of repeating a path. Each artefact is canonical or ephemeral, never both. A canonical artefact is a source of truth and is edited in place. An ephemeral artefact is regenerated from its source and never becomes a second truth; classifying one as the other is an equivalence finding. The specification describes the system as it is now: the sentence is corrected, revision notes are never appended. A decision record is append-only: superseded, never deleted. One file never does both jobs. Review dossiers stay outside commits through a local exclude, not a tracked ignore file. A map and the tasks of the same route live on the same tracker. The state artefact says where the work is now. A research note declares where it is saved. An intent file is optional only when another Phase 1 artefact already carries the intent, an idea, a design document, a map or the small-work line, and the choice is declared, because Phase 1 closes with an artefact that exists as a file.

Assignments are normative per artefact: phase, who writes, who reads, and lifetime. The general assignments, with concrete paths left to project configuration:

| Artefact | Phase | Writes | Reads | Lifetime |
| --- | --- | --- | --- | --- |
| Intent or map | Intent | Person with the agent | Specification phase | Canonical; the map stays canonical after closure |
| Decision register from a closed map | Transition | Agent, from the map | Specification phase and audit | Ephemeral, regenerable from the map |
| Specification | Specification | Agent, approved at its gate | Plan, implementation, reviewers | Canonical, describes the system now |
| Decision record | When taken | Agent, confirmed by the person | Later phases and sessions | Canonical, append-only, superseded never deleted |
| Plan | Plan | Agent, approved at its gate | Execution and plan reviewer | Canonical for the run |
| Run state | Execution | Coordination | Every later session | Canonical for the run, says where work is now |
| Research note feeding a decision | Before questions | Agent | Questions and decision sheet | Canonical where the project keeps notes |
| Review dossier | Gate | Fresh reviewer | Gate and coordination | Ephemeral, outside commits |
| Closing summary and debrief | Close | Coordination | Person and next session | Canonical record of the run |

## Phase transitions carry their own artefact

Intent to specification is a boundary with its own artefact. What crosses: the problem, the agreed scope, the decisions already closed with what each one governs, and the non-goals. Everything else falls, the conversation included. Three declared modes with their trade-off: conversation alone into a design document, cheapest and weakest because intent and specification arrive together and the first gate has nothing to measure against; intent or idea into the specification phase, the normal mode; a closed map into the transition below, most costly because its decisions are already closed.

A closed map is not a specification: decisions later overturned carry no mark in it. Entry: every ticket resolved, and the not-yet-specified remainder holds only questions decided not to pursue. The transition builds a decision register from four sources: the closed tickets; the map's out-of-scope as non-goals; the rest of the not-yet-specified as open questions; destination and notes as problem and goal. Each register row names the decision, what it governs now in one sentence rewritten only when a later decision changed it, amended or superseded by whom by name, the owning capability, the section that hosts it, and a state of current, amended-by, superseded-by, out-of-scope or open. Every decision has exactly one home, one section; the register is ephemeral and regenerable, the map stays canonical, and what remains of the register is the Decisions section of the document plus the audit reference set. Two passes: ticket reading in parallel without interpretation, quoting verbatim what names or contradicts an earlier ticket, then amendment resolution in sequence, in closing order, in one session. The capability map is formalised from the register itself: groups of live rows by area become modules with stable identifiers, one-way dependencies and a build order, with its own gate approving the map before single specifications are written. Only the formalisation step of the specification phase runs, never its intent step, which would reopen closed decisions. Answers already in the register are never re-decided: the specification takes its decisions from the register. Output: one umbrella document, one specification per capability, and an audit in both directions, a register row without a requirement is a forgotten decision and a requirement without a row is an invented requirement, with disagreements recorded as to be confirmed and never resolved on the spot. Three distinct checks hold: grilling tests the decisions, the specification reviewer tests the document against the code, the audit tests register-to-requirement traceability. One ticket per session, and no agent answers a grilling ticket in the person's place. Map and tickets stay on the tracker, with the project tracker or a task-breakdown section of the umbrella document as the declared reserve when a tracker integration is absent, never presupposed; the umbrella document's phases are already the breakdown, so no second planning pass runs in the plan phase.

## Behavioural cases

- Non-trivial feature with missing intent: declaration with interview, then grilling.
- Small clear change with a nameable file: small form declared in one line, no interview.
- Document with uncertain structure: document route with structure questions, no implementation plan.
- Bug with symptom and no cause: bug route, diagnosis before any fix.
- Work growing mid-way from small to several surfaces: stop, new declaration at medium size, added gates declared.
- Bug with a stated cause presented as a trivial diff: fast path refused, both gates due however short, fresh review and human approval on cause and plan.
- Closed map handed over as if it were the specification: transition runs, decision register built, audit in both directions, answers in the register not re-decided.
- Artefact claimed as both source of truth and regenerable: register corrected to one lifetime before the route proceeds.
