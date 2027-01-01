# Workflow orchestration

Workflow orchestration makes the agent declare how non-trivial work will move before it starts building or deciding. The declaration names the route, the tools or generic fallbacks, the gates, the stop conditions and the effects allowed. If the real work deviates, work stops before the deviated step and the route is declared again.

This guide explains the behaviour in plain words. The operative procedure lives in the [workflow-orchestration skill](../skills/workflow-orchestration/SKILL.md). Installation, register fields and synchronisation live in [installation and selective sync](installation.md). Declared external tools and companions live in [external tools and models](external-tools.md).

## Map

- [Words used here](#words-used-here) defines the small vocabulary.
- [How work moves](#how-work-moves) shows the route from declaration to closure.
- [Size and kind](#size-and-kind) explains when the full form shrinks.
- [Questions, research and gates](#questions-research-and-gates) explains decisions before approval.
- [Choices you can refuse](#choices-you-can-refuse) separates the fragment, enhancers and companions.
- [Local overrides and the light pilot](#local-overrides-and-the-light-pilot) explains declared local corrections and how the default is earned on real cases.
- [Updating and realignment](#updating-and-realignment) explains drift, consumers and proof.
- [Changed-rule manifest](#changed-rule-manifest) is the manifest to copy into the local register for this rule change.
- [Honest limits](#honest-limits) states what checks cannot prove.

## Words used here

A **route** is the path chosen for one piece of work. It says which phase tools or fallbacks will be used, which gates will occur and which effects are allowed.

A **phase** is a durable step that produces an artefact. An **artefact** is a file or other durable object that crosses into the next phase.

A **gate** is a checkpoint with two halves. A reviewer with fresh context checks the artefact first. The person then approves it or sends it back.

An **enhancer** is a declared external skill that deepens a phase, or an explanation layer for the two explanation sisters. It is never copied into this package and never required.

A **fallback** is the generic procedure used when an enhancer is absent or refused. The fallback closes the same decision in a simpler declared way.

A **companion** is a declared external source repository offered as vendoring. Vendoring means keeping a pinned local copy of that source, with its licence shown, instead of copying its content into this package.

A **decision sheet** is the plain-language layer beside the full artefact at a gate. It helps the approver read and question the artefact. It does not replace reading the artefact where the route requires that reading.

A **unit** is one piece of a plan, small enough to build and review on its own. A **plan gate** is the gate where the plan is approved; the execution form is chosen there, not before. A **preflight** is the set of checks run before a plan starts executing, so missing decisions surface before work begins.

A **consumer** is a place that applies a rule. Examples are a scheduled job, a canonical prompt, a convention, a Space, an automation, a saved instruction and an installed skill.

## How work moves

```mermaid
flowchart TD
    A[Request] --> B{Pure information or comparison?}
    B -- Yes --> C[Answer; no building route]
    B -- No --> D[Declare route and allowed effects]
    D --> E[Research facts, then ask decisions]
    E --> F[Specification and decision sheet]
    F --> G[Fresh review, then human gate]
    G --> H[Plan; choose execution form at plan gate]
    H --> I[Execute inside allowed effects]
    I --> J{Deviation?}
    J -- Yes --> K[Stop and redeclare]
    K --> D
    J -- No --> L[Fresh review and human approval]
    L --> M[Close, record and realign]
```

Before Phase 1, the agent declares the kind and size of work. It also declares the route and why it fits. For each phase it names a tool or a generic fallback. It states expected research, expected gates and stop conditions. It lists allowed effects, such as writes, commits, pushes, installations, deletions or external sends.

The execution form is not guessed at the start. It is chosen at the plan gate, when the approved plan shows whether one session, separate units, parallel work or another form is justified, with a motivated comparison and the single session always among the alternatives. An installed execution companion does not make that choice in advance.

Pure information and comparative analysis do not trigger an interview or a building route. If analysis must become a decision, the declaration happens at that crossing. Small clear work uses the smallest legal form: one line naming intent and exit criterion.

The checkable stop is the control during execution. A phase boundary, tool substitution, scope change or discovery that invalidates the declared size requires comparison with the declaration. A match proceeds. A deviation stops before the deviated step, declares the new route and asks approval when scope, cost, gates or execution form change. An effect outside the declaration is not allowed merely because a tool presents it as its normal next step.

## Size and kind

Size is judged from observable signals, not adjectives. The signals include reversibility, number of surfaces touched, unknowns that change the result, duration beyond one session, external effects and cost in time and tokens.

| Size | Typical signals | Form |
| --- | --- | --- |
| Small | One surface, reversible, intent and exit criterion fit in a few lines | One-line declaration and proportional review |
| Medium | Several surfaces, or one decision costly to reverse | Written specification and plan, decision sheet and full gates |
| Large | Several units, several sessions or structural unknowns | Map or capability map first, state on disk and multi-level review |

Kind also matters. A software feature uses the phase form directly. A bug starts with diagnosis, and the cause in one sentence is its specification. A document uses intent, structure, drafting and review, without a separate implementation plan unless it is large. A skill, routine, automation, Space or app is structured work and receives the full treatment. Research or a decision uses the question and archiving logic below.

Skipping a phase is always a declared choice with a reason. Reducing a phase to its smallest legal form is normal scaling. Silence is not a scale decision.

## Questions, research and gates

Facts are researched before questions are asked. The agent first looks in files, memory, recorded decisions and primary sources. Research is the default when a documented fact would change the recommendation and the decision is costly to reverse. Research that feeds a decision is archived where the project keeps notes. Information-only research is answered in chat and leaves no document.

Only decisions that change the result are asked. Each question carries solution hypotheses, what each would do, the trade-off and a motivated recommendation. A free alternative and asking the question again with better explanation are always allowed.

Questions and foreseeable requests are front-loaded. The opening analysis deepens doubtful points and missing information, and every foreseeable question, clarification and approval is put to you at the start, so execution then proceeds as far as possible without interrupting you. This holds in interactive sessions and above all in non-interactive work such as a night run, where an unasked foreseeable question can cost the whole run. What still surfaces during execution is classified first: a blocking issue stops that unit cleanly with state and the question ready for your return, while a non-blocking issue is decided with judgement inside the approved perimeter, recorded with its reason, and listed in the closing summary for you to review and correct course where needed.

The interface is hybrid where the platform supports it. Chat carries the explanation. A tappable list may carry the recommended combination and the main honest alternatives. Voice and free text remain equal answers. Incoherent combinations receive no forced list. An interactive HTML sheet is only a declared pilot until its platform behaviour and benefit are measured in a real case.

At medium and large gates, the decision sheet and the complete artefact arrive together. Both must be openable where they are cited. The fresh-chat reviewer goes first and checks, among other things, that no normative clause in the artefact exceeds what the sheet declares. The person decides last, and approval names its object and version.

Approving an idea is not approving a specification. Approving a specification is not approving a plan. Neither approval is a merge or a release. Merge and release remain separate gates.

Every expected gate also carries a class, declared with the route, that decides what waiting means. A **hard gate** blocks always until you approve explicitly: merge, release, external effects, spending, messages to third parties, deletions and anything irreversible. If it waits past its declared wait it is signalled with state and options; silence is never a yes and timeout never approves. A **route gate** blocks only on change: while the work stays inside the declared scope, cost and gates it records and proceeds, and a deviation stops and redeclares. A **recording gate** governs reversible work inside an autonomy perimeter you approved: work proceeds, verdicts and decisions are recorded, and you review the record at the next gate instead of at every step. A recording gate never removes a due review or approval; it records inside the perimeter, it does not approve past it. An unclear class takes the harder one.

The gate reviewer works in a fresh chat with pointers to the artefact, specification, state and diff. A subagent inherits the launching context, so it is a useful pre-check inside a unit but never fresh eyes at a gate. Self-review is also only a pre-check. If the required review cannot run, the unit is not done and that limit is declared.

The fast path is narrow. It holds only for a trivial diff with no normative clause, such as formatting, a typo or a mechanical regeneration with proof, with automatic checks green and human reading of the diff. A bug whose cause must be stated carries a normative clause, so its gates remain due however short the fix is.

## Choices you can refuse

The skill works alone. Three kinds of optional addition are kept separate, so one refusal never silently refuses or accepts another.

The **always-active fragment** is a short convention proposed for the instance rules file. With consent, it reminds every chat to declare the route before non-trivial work. Without it, the skill remains invocable on request and the automatic trigger is declared inactive. Its consent, refusal, configuration and hash are independent from the context-transparency convention. A guide-only change does not reopen a refused fragment.

**Level One enhancers** are proposed with the skill. Each can be refused on its own. **Level Two enhancers** are declared in the catalog and proposed only when a declared route first requires one. Never proposed does not mean refused, and the register keeps those states apart. Refusing any enhancer leaves its named generic fallback governing.

**Companions** are proposed together and kept separate by role. All three are proposed in selective installation as vendoring at an approved pin with licence shown, each refusable on its own. None is copied into this package, required or installed silently. All three are managed the same way in the register: pin, source-document hashes, refusal per pin and drift at sync.

The software-workflow companion carries detailed software meaning, canonical routes and the complete tool catalogue. Refusing it leaves this heart complete for the essential, with that loss declared before the choice.

The execution companion prepares and closes the run of an approved development plan in general, aiming at quality and at containing token cost. It scales down: a plan of one or two units needs no preflight and is proposed as a single session. Installing it does not choose the execution form. The form is chosen at the plan gate with a motivated comparison, and the single session is always among the alternatives. The execution companion never declares the route, approves the work, writes the specification or the plan, or builds the units. Refusing it leaves the other execution forms governing.

No token saving is guaranteed. Quality and token containment come from the chosen form, state on disk and debrief measures, and the first complete use and a comparative token measurement remain open. Its platform limits are declared before the choice: context hooks and paid-session scripts are Claude Code mechanisms, and paid sessions, unattended work and parallel writers each need an explicit yes.

The document companion, ClaudeSkills, is the source of nine skills declared as Level Two enhancers. Seven make finished documents: a formal meeting report from a transcript, a training manual from a course, operational documentation about how a system works or is repaired, a structured summary, a technical translation, use cases from requirements, and one document from a website. Two keep documents truthful at closing: one realigns specifications with the code, one prunes comments that only repeat the code. The companion and its skills are separate choices, so there is never a double installation. Accepting the companion keeps a pinned local copy of the source and enables none of the nine. When a route first needs one skill, that skill is proposed on its own; if you accept, it is made invocable from the local copy, with its platform name and any local adaptation recorded and checked by opening it. Refusing the companion refuses none of the nine: a skill can still be installed alone from its origin at the same pin. Refusing a skill leaves its simpler generic procedure governing, named in the route declaration. Platform limits are declared before the choice: the two consolidation skills need local files, a local git repository, Python 3.12 or newer and their documentation-lifecycle files installed beside them; the document skills build Word, PDF or Markdown with the platform document tools or local Python libraries, and a missing library is asked before any download.

For each companion, the source documents are enumerated in `catalog.json` as `source_documents`, relative to the companion path. The generated companion blocks in the skill catalogue and the external-tools guide repeat that exact set. An installed companion records `source_hashes` in the register, and the keys of `source_hashes` are exactly that enumerated set. Each value is SHA-256 over the file bytes with line endings normalised to LF, written as `sha256:` plus lowercase hexadecimal. No agent invents a different document set at install time. If a later approved pin changes the enumerated set, the added and removed documents are shown as part of that update choice.

## Local overrides and the light pilot

Sometimes a local text says the opposite of this heart. The worked example is review profiles: a local adaptation may realise the architect, specification, plan and code reviewers as subagents at gates, while the gate rule requires a reviewer in a fresh chat, because a subagent inherits the launching context.

The correction is a **declared local override**, not an edit to the companion source and not a private fork. The register records what formulation is superseded, what replaces it, why, and when it is reapplied. Every sync reapplies it and re-verifies it, with a simulated gate where gate behaviour changes. If reapplication fails, that failure is recorded, the heart rule governs, and the sync stays open. An override never removes a gate, an approval or a review; a change that would do that is a deviation for decision, not an override.

Before this orchestration becomes the default, it is piloted lightly on three real cases you would do anyway. No work is invented for the pilot. At least one case has a question round and a gate, at least one is small, a bug or a document, and any coverage gap is declared instead of relabelled. Each case records simple measures at closing: route declared before work, decisions changed by questions, your approximate minutes, estimated cost against the previous way, deviations and stops, sheet-coverage findings, and friction from 1 to 5 with its cause in one line. Success criteria are declared before the first case and can fail on value and cost. If the cases buy nothing measurable, the value criterion is missed. It is also missed if your time or the estimated cost is disproportionate to the decision and gate value exercised. Then the questions or the form are reduced or corrected. The corrected form is piloted again on the next real case of each failing kind before it becomes the default. Exactly one case with a real question round carries an interactive HTML question sheet as a declared pilot, after re-verifying whether tapping it sends a message or wakes the agent. If none of the cases has a real question round, the HTML axis is declared unexercised and the verdict claims no HTML comparison. The hybrid chat-plus-list form stays the default unless time, completeness, corrections and friction measures prove the sheet better. The full protocol is in the skill reference on local overrides and the pilot.

## Updating and realignment

Updating files is not the same as realigning behaviour. Installed-file parity proves that installed items match the catalog. It does not prove that scheduled jobs, prompts, conventions, Spaces, automations, saved instructions or installed skills stopped applying a superseded rule.

When a sync changes a rule, it starts from a changed-rule manifest, not from inference over a diff. The manifest names the rule in plain words, the superseded formulations and close variants to search for, and the consumer kinds expected to carry it. Whoever synchronises copies each manifest row into the local register before searching.

The scan then discovers consumers kind by kind, searches for the old wording and for semantic equivalents in other words, and shows each superseded formulation old beside new. Each consumer is updated or kept as a declared exception only as the user confirms. Silence is not an exception. A kind that cannot be enumerated, or a consumer that cannot be read, is recorded as unsearched with the reason.

Closure requires behaviour proof. One run exercises the changed rule through a consumer that carried the old formulation, with the expected outcome stated before the run. If no such consumer exists, or every such consumer is a declared exception, the proof uses a registered non-exception consumer or a controlled fixture and says which. Side effects require a controlled or dry run, or specific consent recorded for a real run.

The scan closes only when every expected consumer kind is reconciled as searched or none-found, every discovered consumer is updated or an exception, no consumer is unsearched, the gate outcome is favourable and the proof passed. An incomplete manifest closes nothing. Parity alone never closes a rule change.

The same discipline applies when a declared source changes. The agent compares the catalog declaration, the register and the installed or vendored state, then produces a drift report before closure. It does not generate operative prose from a companion, silently update the heart from a companion, or treat a changed pin as approval.

## Changed-rule manifest

Copy each row into one `consumers` entry in the local register. Set `introduced_by` to the catalog version that introduces the change in that sync. Search for the listed formulations and close variants, and also for the same rule expressed in other words. The consumer kinds are the closed set used by the installation protocol.

| Rule now | Search for superseded formulations | Expected consumer kinds |
| --- | --- | --- |
| Declare the route, allowed effects and checkable stop before non-trivial building or decision work; stop and redeclare on deviation | start coding and declare later; use phase tools when remembered; skip the declaration; deviation is fine if the result looks right; effects not listed are allowed as a tool next step | scheduled job, canonical prompt, convention, automation, saved instruction, installed skill |
| Explanation layers stay on top of every substantive explanation, analysis or study | brief layer only; answer first and stop; phase tool replaces explanation; visual layer is optional decoration; compress to fit a length cap | scheduled job, canonical prompt, convention, Space, automation, saved instruction, installed skill |
| Research documented facts before asking; archive research that feeds a decision | ask the maintainer for researchable facts; research only if requested; decision research stays only in chat; questions before checking recorded decisions | scheduled job, canonical prompt, convention, automation, saved instruction, installed skill |
| Present the decision sheet beside the full artefact; fresh-chat review first, human approval last, approval naming object and version | approval on the decision sheet alone is enough; subagent is fresh eyes; subagent verdict closes the gate; summary approval approves the artefact; merge and release are one gate | scheduled job, canonical prompt, convention, automation, saved instruction, installed skill |
| Propose all three declared companions in selective installation, managed symmetrically; installing the execution companion does not choose the execution form, which is chosen at the plan gate with a motivated comparison and the single session always among the alternatives; accepting the document companion vendors its source and enables none of its nine enhancers, each proposed on its own when a route first requires it, one installation path per skill | both companions are proposed; propose the Phase 4 run source only when the chosen execution form requires it; the Phase 4 source is offered only after the plan gate; before that form is chosen it stays never proposed; companions are kept separate by timing; installing plan-run chooses the execution form; an installed companion anchors the form choice; plan-run declares the route; plan-run approves the work; plan-run writes the specification or the plan; plan-run builds the units; plan-run guarantees a token saving; parallel work over shared state; accepting the document companion installs its skills; refusing the document companion refuses its enhancers; the document enhancers are installed twice; document skills are proposed with the skill | scheduled job, canonical prompt, convention, automation, saved instruction, installed skill |
| Declare enhancers and companions with origin, path, licence, pin and fallback or loss; never copy, require or install them silently | install all phase tools; copy the third-party skill into the package; Level Two enhancers are proposed with the skill; never proposed means refused; companion is required; companion is installed silently | canonical prompt, convention, automation, saved instruction, installed skill |
| Keep the workflow fragment consent, refusal, configuration and hash independent; guide-only changes do not reopen refusal | one consent accepts both conventions; declining one declines the other; repropose the declined fragment at every sync; guide change reopens refusal; compress the fragment to fit its budget guard | canonical prompt, convention, saved instruction, installed skill |
| Use register schema version 3; preserve prior state during migration; never read an incomplete register as never proposed | missing companion key means never proposed; unknown means never proposed; migration empties companions; pre_v3_state is reset; incomplete register is read as never proposed | scheduled job, canonical prompt, convention, automation, saved instruction, installed skill |
| Realign the kit in one operation with a drift report, consumer scan and behavioural proof; parity alone does not close | parity closes the sync; installed files match so behaviour is aligned; update the heart automatically from the companion; generate operative prose from the source; unsearched consumers can close; zero discovered consumers closes the scan | scheduled job, canonical prompt, convention, Space, automation, saved instruction, installed skill |
| Front-load foreseeable questions, clarifications and approvals after opening research, in interactive and above all non-interactive work; classify gates hard, route or recording in the route declaration; a waiting hard gate is signalled after its declared wait and silence or timeout never approves; non-blocking mid-execution choices are decided with judgement inside the approved perimeter, recorded, and summarised for correction on return | ask questions as they occur during execution; interrupt whenever a doubt appears; night work stops at the first foreseeable question; all gates block the same way; approval by timeout; silence means yes; recording gate approves merge or release; decisions taken during autonomous work need no record | scheduled job, canonical prompt, convention, automation, saved instruction, installed skill |
| Use the fast path only for trivial diffs with no normative clause | fast path for a small normative clause; skip fresh review because the change is short; bug gates are waived for a short fix; typo route for behaviour change | canonical prompt, convention, saved instruction, installed skill |
| Correct a contradictory local formulation as a declared local override in configuration and the register, reapplied and re-verified at every sync; earn the default in a light pilot on three real cases, exactly one case with a real question round carrying an HTML sheet after its wake limit is re-verified, the HTML axis declared unexercised if none has one | edit the companion source to fit the instance; override applied silently; failed reapplication claimed as applied; pilot on invented cases; HTML sheet assumed to wake the agent; sheet becomes default because it looks better | canonical prompt, convention, automation, saved instruction, installed skill |

## Honest limits

The validator proves structure and generated identity. It proves that declarations are complete in their single source, that generated blocks match that source in live text, that the fragment hash and markers are present, and that enumerated contradictory formulations do not survive in the governed surfaces named in the [validation map](../skills/workflow-orchestration/references/validation-and-residuals.md). Readable surfaces outside that named set, including this guide outside its changed-rule manifest, are not scanned by that tripwire; they are declared residual in the map, with fresh review assigned. It does not prove the meaning of narrative prose, the semantic completeness of a companion source-document set, or that behaviour in real work follows the declaration.

Those limits are assigned, not hidden. Fresh review judges prose and declaration changes. Licence and source-document completeness are reviewed at declaration and at any pin change against the companion tree at that pin. Behaviour of the form is proved by cases and simulated tests; real friction, value and proportionate cost are not proved by simulation and remain for the light pilot on three real cases, which decides whether this orchestration becomes the default. The pilot protocol is prepared, with measures and success criteria declared in advance, and the pilot itself remains pending until those real cases run. Recreation from zero has run on the branch package in parallel with the armed pilot and passed its nine golden cases; the [provenance note](../provenance/workflow-orchestration/README.md) and its recreation record state that outcome with its limits. By maintainer decision, simulated behavioural tests satisfy the merge evidence criterion; merge still waits for the pre-merge review and the maintainer's explicit merge approval, and the real pilot still decides the default.

No deterministic pattern is widened into a natural-language grammar to claim more. A checker warning is an attention signal, not a gate, and never a reason to compress an operative clause. A residual is a declared boundary with review assigned.
