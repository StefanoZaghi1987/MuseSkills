# Workflow orchestration

Workflow orchestration makes the agent declare how non-trivial work will move. It declares this before building or deciding starts. The declaration names the route and the tools or generic fallbacks. It also names the gates, stop conditions and effects allowed. If the real work deviates, work stops before the deviated step. The route is then declared again.

Think of the skill as a conductor. The conductor does not play every instrument. It decides when each tool enters, in which order, and when approval is needed. Installing phase tools alone does not create that order. The shared heart carries the order, the gates, the allowed effects and the fallbacks. Companion sources add deeper meaning for their own areas. Enhancer skills do specialist work inside a phase. If a tool is missing or refused, the heart names the generic fallback instead.

This guide is the canonical end-user explanation of every workflow tool. It explains purpose, proposal, use and non-use in one comparable form. The operative procedure lives in the [workflow-orchestration skill](../skills/workflow-orchestration/SKILL.md). Installation, register fields and synchronisation live in [installation and selective sync](installation.md). Exact declarations, origins, licences and pins live in [external tools and models](external-tools.md) and `catalog.json`.

## Map

- [Words used here](#words-used-here) defines the small vocabulary.
- [How work moves](#how-work-moves) shows the route from declaration to closure.
- [Size and kind](#size-and-kind) explains when the full form shrinks.
- [Questions, research and gates](#questions-research-and-gates) explains decisions before approval.
- [Choices you can refuse](#choices-you-can-refuse) gives one comparable profile for the heart, fragment, both enhancer levels and all three companions.
- [Local overrides and the light pilot](#local-overrides-and-the-light-pilot) explains declared local corrections and how the default is earned on real cases.
- [Two complete examples](#two-complete-examples) walks through development work and document work.
- [Updating and realignment](#updating-and-realignment) explains drift, consumers and proof.
- [Changed-rule manifest](#changed-rule-manifest) is the manifest to copy into the local register for this rule change.
- [Honest limits](#honest-limits) states what checks cannot prove.
- [Questions people ask](#questions-people-ask) answers proposal, use and layering questions.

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

The **heart** is the portable workflow-orchestration skill itself. It is complete alone for the essential route and gate discipline. A **fragment** is a short standing rule in your instance rules. With your consent, it reminds every chat to declare the route. Without it, you invoke the skill on request.

An **item** is one installable skill, Space template or automation recipe. **Selective installation** means choosing items one by one. **Sync** means comparing installed items with the catalog and choosing updates one by one. The **register** is your local record of installed items and choices. A **pin** is the exact approved version of an external source.

**Level One enhancers** are proposed with the skill. **Level Two enhancers** are proposed when a route first needs one. A **signal** is the observable state of the work that makes a tool relevant. A **regime** says how that tool may start. An **automatic regime** lets the route open it when its signal appears. A **manual regime** means a skill runs only when you ask for it, or when the route explicitly calls it. It does not start by itself just because it is installed.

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

The execution form is not guessed at the start. It is chosen at the plan gate. The approved plan then shows which form is justified. Options include one session, separate units, parallel work or another form. The choice uses a motivated comparison. The single session is always among the alternatives. An installed execution companion does not make that choice in advance.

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

Questions and foreseeable requests are front-loaded. The opening analysis deepens doubtful points and missing information. Every foreseeable question, clarification and approval is put to you at the start. Execution then proceeds as far as possible without interrupting you. This holds in interactive sessions. It holds above all in non-interactive work, such as a night run. There, an unasked foreseeable question can cost the whole run. What still surfaces during execution is classified first. A blocking issue stops that unit cleanly. State and the question are ready for your return. A non-blocking issue is decided with judgement inside the approved perimeter. The decision is recorded with its reason. It is listed in the closing summary. You can review it and correct course where needed.

The interface is hybrid where the platform supports it. Chat carries the explanation. A tappable list may carry the recommended combination and the main honest alternatives. Voice and free text remain equal answers. Incoherent combinations receive no forced list. An interactive HTML sheet is only a declared pilot until its platform behaviour and benefit are measured in a real case.

At medium and large gates, the decision sheet and the complete artefact arrive together. Both must be openable where they are cited. The fresh-chat reviewer goes first and checks, among other things, that no normative clause in the artefact exceeds what the sheet declares. The person decides last, and approval names its object and version.

Approving an idea is not approving a specification. Approving a specification is not approving a plan. Neither approval is a merge or a release. Merge and release remain separate gates.

Every expected gate also carries a class, declared with the route, that decides what waiting means. A **hard gate** blocks always until you approve explicitly: merge, release, external effects, spending, messages to third parties, deletions and anything irreversible. If it waits past its declared wait it is signalled with state and options; silence is never a yes and timeout never approves. A **route gate** blocks only on change. While work stays inside declared scope, cost and gates, it records and proceeds. A deviation stops and redeclares. A **recording gate** governs reversible work inside an autonomy perimeter you approved. Work proceeds. Verdicts and decisions are recorded. You review the record at the next gate, instead of at every step. A recording gate never removes a due review or approval; it records inside the perimeter, it does not approve past it. An unclear class takes the harder one.

The gate reviewer works in a fresh chat with pointers to the artefact, specification, state and diff. A subagent inherits the launching context, so it is a useful pre-check inside a unit but never fresh eyes at a gate. Self-review is also only a pre-check. If the required review cannot run, the unit is not done and that limit is declared.

The fast path is narrow. It holds only for a trivial diff with no normative clause. Examples are formatting, a typo or mechanical regeneration with proof. Automatic checks must be green. A human must read the diff. A bug whose cause must be stated carries a normative clause, so its gates remain due however short the fix is.

## Choices you can refuse

The skill works alone. Optional additions are kept separate. One refusal never silently refuses or accepts another.

| Layer | What it does | When you meet it | If it is absent |
| --- | --- | --- | --- |
| Heart | Declares route, gates, effects, stop and fallback | When you install or invoke the skill | No workflow orchestration |
| Fragment | Reminds every chat to declare the route | Proposed once, separately | Invoke the skill on request |
| Enhancer | Does specialist work in one phase or layer | Level One with the skill; Level Two on first need | Named generic fallback governs |
| Companion source | Adds deeper meaning or a specialist source | Proposed in selective installation | Heart stays complete; declared loss applies |

With everything installed, the heart still governs. It chooses the sequence and the gates. ClaudeHarness supplies detailed software meaning and tool choices. Enhancers do the specialist work named in the route. Plan-run prepares and closes an approved plan run. ClaudeSkills enhancers make or consolidate documents. A fallback governs only where its tool is missing, refused, unadapted or blocked by a platform limit.

Proposal and use are different moments. Installation makes a chosen piece available. It does not run that piece on every task. During work, the route declaration names the signal and the tool or fallback. An automatic enhancer may then be opened for that phase. A manual-regime enhancer runs only on your request or an explicit route call. You may also ask for an installed skill by name. If it is not installed, the agent must not pretend to use it. It proposes installation when the route first requires it, or uses the declared fallback.

### How to read the tool profiles

Each profile answers the same questions. What is it for? How is it proposed? When is it used? When is it not used? What governs if it is absent? Which platform limits and open proofs remain?

The profiles are explanation, not a second declaration. Exact signal, non-use, fallback, origin, licence and pin fields stay in `catalog.json`. The generated table in the [enhancer catalogue](../skills/workflow-orchestration/references/enhancer-catalogue.md) repeats those fields for the agent. Proposal and register mechanics stay in [installation and selective sync](installation.md).

### The heart: workflow-orchestration

- **Purpose.** The heart is the conductor. It declares kind, size, route, tools or fallbacks, gates, stop conditions and allowed effects. It stops and redeclares when real work deviates. It keeps approval for specification, plan, merge and release separate.
- **Proposed.** It is one catalog skill. You choose it item by item during selective installation. Its optional fragment, enhancers and companions remain separate choices.
- **Used.** Use it before non-trivial building or decision work. It composes phase tools in sequence. It researches doubtful facts before decision questions. It presents the decision sheet beside the full artefact at gates.
- **Not used.** Pure information does not trigger a building route. Comparative analysis does not trigger an interview. Small clear work uses one line naming intent and exit criterion. A trivial diff with no normative clause may use the narrow fast path.
- **If absent.** There is no workflow orchestration from this package. Installed tools may still be called by name. Nothing declares their sequence, gates, effects or fallbacks for you.
- **Limits and open proof.** The logic is a portable core. Platform differences are only the closed declared-exceptions list. The heart is complete alone for the essential. Its default is still earned in the light pilot on three real cases. Simulation does not prove real friction, value or proportionate cost.

### The always-active fragment

- **Purpose.** The fragment is a short standing rule in your instance rules. It reminds every chat to declare the route before non-trivial work. It closes the gap where the skill exists but nobody invokes it.
- **Proposed.** It is proposed once, separately, with its exact text shown. Consent, refusal, configuration and hash are independent. They are separate from the context-transparency convention.
- **Used.** After consent, every chat sees the reminder. The heart still decides the route for each task. The fragment does not choose tools or approve effects.
- **Not used.** It does not turn pure information into building work. It does not replace the skill, the route declaration or a gate. A guide-only change does not reopen a refused fragment.
- **If absent.** The skill remains invocable on request. The automatic trigger is declared inactive. That limit is stated before you choose.
- **Limits and open proof.** The fragment is behavioural instruction, not a platform hook. It cannot mechanically force a declaration. Fresh review and real use judge whether the reminder works in practice.

### Level One enhancers

- **Purpose.** Level One contains eleven specialist skills. Nine deepen workflow phases. Two deepen explanation. The phase tools are `interview-me`, `idea-refine`, `grilling` and `brainstorming` for intent. They also include `research`, `spec-driven-development`, `writing-plans`, `planning-and-task-breakdown` and `code-review-and-quality`. The explanation sisters are `wait-what` for language and context, and `show-me` for the view.
- **Proposed.** They are proposed with the workflow skill. Each one is refusable on its own. Origin, licence, pin, signal, non-use condition and fallback are shown from the catalog.
- **Used.** The route names one only when its signal appears. Missing intent may call interview or idea refinement. A costly decision may then be grilled. Doubtful facts call research before questions. Confirmed intent calls specification. An approved specification calls planning. A finished change calls wide review. Substantive explanation uses the language and visual layers.
- **Not used.** Clear intent does not need an interview. A chosen direction does not need idea refinement. Missing facts are researched before grilling. Small clear changes do not need a full specification tool. A trivial diff does not need the wide review pass. Overlapping tools are resolved in the declaration, not stacked by habit.
- **If absent.** The named generic fallback governs. It closes the same decision in a simpler declared way. Refusing one enhancer does not refuse the heart or another enhancer.
- **Limits and open proof.** As published, `wait-what` and `show-me` are user-invoked. Direct preventive use needs the confirmed local adaptation. Without it, the internal output core governs. The absent piece is direct preventive use of the sister skills' specialist depth, declared before the choice. Every enhancer needs first-use review. A pin change reopens that review. The declared inventory residual remains assigned to first use, pin change and pilot.

### Level Two enhancers

- **Purpose.** Level Two contains thirty-three specialist skills. They cover narrower states than Level One. Understanding and decision tools include `documentation-and-adrs`, `wayfinder`, `domain-modeling`, `to-spec` and `writing-prds`. They also include `writing-for-agents`, `prototype`, `to-tickets` and `plan-walkthrough`. Execution, review and repair tools include `incremental-implementation`, `executing-plans` and `subagent-driven-development`. They also include `dispatching-parallel-agents`, `doubt-driven-development`, `adversarial-code-review`, `diagnosing-bugs` and `systematic-debugging`. The remaining tools in that group are `security-and-hardening`, `pr-walkthrough`, `code-simplification`, `codebase-design` and `improve-codebase-architecture`. Nine ClaudeSkills tools cover documents and closing consolidation. `retro` and `handoff` cover closing learning and passage to another session.
- **Proposed.** They are declared in the catalog from the start. They are proposed only when a declared route first requires one. Never proposed does not mean refused. The register keeps those states apart.
- **Used.** The route signal decides. A hard bug may call diagnosis. Sensitive code may call security review. A large unknown diff may call a pull-request walkthrough. A meeting transcript may call the meeting-report enhancer. Regime also decides. Automatic tools may be opened by the route. Manual tools need your request or an explicit route call.
- **Not used.** A Level Two tool is not used merely because it is installed. Its declared non-use condition is part of the choice. Examples are shared state for parallel agents, mid-implementation for consolidation, and a short chat answer for a document generator. Two execution forms do not govern the same plan. A dispatcher and its targets are not both called by hand for the same work.
- **If absent.** Its named generic fallback governs. The fallback is declared in the route. It may be simpler or slower. It still closes the same decision or artefact need.
- **Limits and open proof.** Some published regimes are manual. Route use then needs a recorded local adaptation. Tracker publication, downloads and other external effects still need their named approval. First-use review precedes governing real work. Pin changes reopen review. The inventory residual is declared, not hidden.

### Companion mechanics, common to all three

All three companions are proposed in selective installation. They are offered as vendoring at an approved pin, with licence shown. Each is refusable on its own. None is copied into this package. None is required. None is installed silently.

Accepting a companion keeps a pinned local source copy. It does not make the companion govern the route. It does not silently install every tool named by that source. Enhancers remain separate choices. Refusal is recorded per pin. The same pin is proposed again only on material change. Pin, vendoring path, source-document hashes, verification and drift are recorded in the register.

### ClaudeHarness: the software-workflow companion

- **Purpose.** ClaudeHarness carries the detailed software meaning. It contains the software phases, canonical software routes and complete tool catalogue. It also carries future semantic updates of that software workflow. The heart carries the portable route and gate discipline. ClaudeHarness deepens the software content inside that discipline.
- **Proposed.** It is proposed during selective installation as a vendored source. Origin, licence, pin and declared loss are shown before you choose. You may refuse it without refusing plan-run, ClaudeSkills or any enhancer.
- **Used.** Use its meaning when a software route needs detailed phase or tool choice. Examples are choosing between interview, grilling, specification, planning and review tools. The heart still declares the route. Enhancers still do the specialist work. Gates and approvals still belong to the heart and to you.
- **Not used.** It is not the governor of the whole workflow. It does not approve specification, plan, merge or release. It is not needed for pure information. It is not the document companion. Accepting its source does not silently install its whole tool fleet.
- **If absent.** The heart remains complete for the essential. The declared loss is the complete software tool catalogue. The loss also includes detailed canonical software routes. It includes future semantic updates of the software workflow. Generic fallbacks govern refused enhancers.
- **Limits and open proof.** Some ClaudeHarness mechanisms are Claude Code mechanisms. Slash commands, hooks, model aliases and effort levels do not exist in Muse. A manual regime is therefore realised as a rule. That rule is less mechanical than a platform flag. Source-document completeness is reviewed at declaration and at pin change. The validator does not prove semantic completeness. Fresh review remains assigned.

### OrchestrationLab plan-run: the execution companion

- **Purpose.** Plan-run prepares and closes the run of an approved development plan. It aims at quality and at containing token cost. Where size earns it, preparation includes preflight checks and run shape. It keeps state on disk. It supports resume after interruption. Closing includes debrief evidence and measures.
- **Proposed.** It is proposed during selective installation as a vendored source. Origin, licence, pin, platform limits and open proof are shown before you choose. Installing it does not choose the execution form.
- **Used.** Before plan approval, it may be named only as a candidate form. At the plan gate, execution form is chosen with a motivated comparison. The single session is always among the alternatives. Plan-run is used only if that chosen form selects it. It then governs run preparation and closure inside the heart. The run brief names the execution skill and the rule that wins on difference. State on disk records the units and resume point.
- **Not used.** It never declares the route. It never approves the work. It never writes the specification or the plan. It never builds the units. It never bypasses plan or review gates. A plan of one or two units needs no preflight. Such a plan is proposed as a single session.
- **If absent.** The other execution forms govern. Examples are one session, separate units, parallel work where independent, or another declared form. Refusing plan-run does not refuse ClaudeHarness, ClaudeSkills or enhancers.
- **Limits and open proof.** Context hooks and paid-session scripts are Claude Code mechanisms. They do not run as Muse mechanisms. The declared equivalent is context transparency plus state on disk. Paid sessions need an explicit recorded command. Unattended work and parallel writers each need explicit consent. No token saving is guaranteed. The first complete use remains open. A comparative token measurement also remains open.

### ClaudeSkills: the document and consolidation companion

- **Purpose.** ClaudeSkills is the source of nine Level Two enhancers. Seven make finished documents. They are `usecase-extractor`, `meeting-review-generator`, `technical-summary-generator` and `training-manual-generator`. They also include `technical-translation`, `web-site-to-document` and `solution-docs-generator`. Two keep documents truthful at closing. `consolidate-specs` realigns specifications with code. `consolidate-comments` prunes comments that only repeat code.
- **Proposed.** The companion is proposed during selective installation as a vendored source. Accepting it only keeps the pinned source locally. It enables none of the nine by itself. Each enhancer is proposed on its own when a route first needs it. One skill never has two installation paths.
- **Used.** The material and requested document decide. A meeting transcript calls the meeting-report enhancer. A course transcript calls the training-manual enhancer. Requirements call use-case extraction. System material calls operational documentation. End of a feature or epic may call consolidation. After acceptance, the skill is made invocable from the local copy or from its origin. Its alias and adaptation are recorded. Opening it verifies the result.
- **Not used.** No transcript means no meeting report. A short answer in chat does not need a document generator. Open intent must be closed before use-case extraction. Consolidation is not a mid-implementation step. A course manual and operational documentation are different signals. Credentials never enter solution documentation.
- **If absent.** Refusing the companion refuses none of the nine. A skill can still be installed alone from its origin at the same pin. Refusing one enhancer leaves its generic fallback governing. The heart remains complete. Specialist document depth is the declared loss.
- **Limits and open proof.** Consolidation skills need local files and a local git repository. They need Python 3.12 or newer. Their documentation-lifecycle files must sit beside them. Document skills build Word, XLSX, PDF or Markdown. They use platform document tools or local Python libraries. A missing library is asked about before any download. First-use and pin-change review remain. Source-document completeness is reviewed, not proved by the validator.

For each companion, the source documents are enumerated in `catalog.json` as `source_documents`, relative to the companion path. The generated companion blocks in the skill catalogue and the external-tools guide repeat that exact set. An installed companion records `source_hashes` in the register, and the keys of `source_hashes` are exactly that enumerated set. Each value is SHA-256 over the file bytes with line endings normalised to LF, written as `sha256:` plus lowercase hexadecimal. No agent invents a different document set at install time. If a later approved pin changes the enumerated set, the added and removed documents are shown as part of that update choice.

## Local overrides and the light pilot

Sometimes a local text says the opposite of this heart. The worked example is review profiles. A local adaptation may realise reviewers as subagents at gates. Those reviewers cover architecture, specification, plan and code. The gate rule requires a reviewer in a fresh chat. A subagent inherits the launching context.

The correction is a **declared local override**, not an edit to the companion source and not a private fork. The register records what formulation is superseded, what replaces it, why, and when it is reapplied. Every sync reapplies it and re-verifies it, with a simulated gate where gate behaviour changes. If reapplication fails, that failure is recorded, the heart rule governs, and the sync stays open. An override never removes a gate, an approval or a review; a change that would do that is a deviation for decision, not an override.

Before this orchestration becomes the default, it is piloted lightly on three real cases you would do anyway. No work is invented for the pilot. At least one case has a question round and a gate. At least one is small, a bug or a document. Any coverage gap is declared instead of relabelled. Each case records simple measures at closing. Was the route declared before work? Which decisions changed because of questions? How many approximate minutes did you spend? What was the estimated cost against the previous way? Which deviations, stops and sheet-coverage findings occurred? Friction is scored from 1 to 5, with its cause in one line. Success criteria are declared before the first case and can fail on value and cost. If the cases buy nothing measurable, the value criterion is missed. It is also missed if your time or the estimated cost is disproportionate to the decision and gate value exercised. Then the questions or the form are reduced or corrected. The corrected form is piloted again on the next real case of each failing kind before it becomes the default. Exactly one case with a real question round carries an interactive HTML question sheet. That sheet is a declared pilot. First, re-verify whether tapping it sends a message or wakes the agent. If none of the cases has a real question round, the HTML axis is declared unexercised and the verdict claims no HTML comparison. The hybrid chat-plus-list form stays the default unless time, completeness, corrections and friction measures prove the sheet better. The full protocol is in the skill reference on local overrides and the pilot.

## Two complete examples

### Development work, with everything installed

During selective installation, you accepted the heart, the fragment, the Level One enhancers and all three companions, each as its own choice. Accepting a companion only kept its pinned source locally. Accepting plan-run did not choose how any plan will be executed. The Level Two enhancers were declared from the start, but none was proposed until a route first needed one. Later, you ask for a new feature with unclear intent. The fragment reminds the chat to declare the route. The heart declares kind, size, tools or fallbacks, gates, stop conditions and allowed effects. ClaudeHarness gives the detailed software meaning behind the phase choices. Level One enhancers may help interview, refine, grill, research, specify, plan and review. A Level Two enhancer enters only on its narrower signal. Each tool is used only when its signal and regime allow it.

Research comes before decision questions. The specification arrives with a decision sheet. A fresh reviewer checks it first. You approve or send it back. The plan then reaches the plan gate. Only there is the execution form chosen, with a motivated comparison. The single session remains an alternative. This is a branch, not a sequence. If the chosen form uses plan-run, plan-run prepares and closes the run. If another form wins, plan-run stays unused. It does not approve the plan or build the units. If a needed enhancer was refused, its generic fallback governs that phase. Merge and release remain separate approvals.

### Document work, from installation to first use

During selective installation, you accept the ClaudeSkills companion. That choice only keeps its pinned source locally. No document skill becomes active yet. Later, you provide a meeting transcript and ask for a formal report. The route names the document signal. The meeting-report enhancer is proposed on its own, with origin, licence, pin and limits. If you accept, it is made invocable from the local copy and checked by opening it. The heart still governs intent, structure, drafting, review and delivery. If you refuse, the generic document procedure governs instead. Refusing that one skill does not refuse the other eight.

## Updating and realignment

Updating files is not the same as realigning behaviour. Installed-file parity proves that installed items match the catalog. It does not prove that scheduled jobs, prompts, conventions, Spaces, automations, saved instructions or installed skills stopped applying a superseded rule.

When a sync changes a rule, it starts from a changed-rule manifest, not from inference over a diff. The manifest names the rule in plain words, the superseded formulations and close variants to search for, and the consumer kinds expected to carry it. Whoever synchronises copies each manifest row into the local register before searching.

The scan then discovers consumers kind by kind. It searches for the old wording. It also searches for semantic equivalents in other words. It shows each superseded formulation, old beside new. Each consumer is updated or kept as a declared exception only as the user confirms. Silence is not an exception. A kind that cannot be enumerated, or a consumer that cannot be read, is recorded as unsearched with the reason.

Closure requires behaviour proof. One run exercises the changed rule through a consumer that carried the old formulation, with the expected outcome stated before the run. No such consumer may exist. Or every such consumer may be a declared exception. Then the proof uses a registered non-exception consumer or a controlled fixture. It says which. Side effects require a controlled or dry run, or specific consent recorded for a real run.

The scan closes only under all these conditions. Every expected consumer kind is reconciled as searched or none-found. Every discovered consumer is updated or an exception. No consumer is unsearched. The gate outcome is favourable. The proof passed. An incomplete manifest closes nothing. Parity alone never closes a rule change.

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

The validator proves structure and generated identity. It proves declarations are complete in their single source. It proves generated blocks match that source in live text. It proves the fragment hash and markers are present. It also proves enumerated contradictory formulations do not survive in the governed surfaces named in the [validation map](../skills/workflow-orchestration/references/validation-and-residuals.md). Readable surfaces outside that named set, including this guide outside its changed-rule manifest, are not scanned by that tripwire. Such surfaces are declared residual in the map. Fresh review is assigned to them. The validator does not prove the meaning of narrative prose. It does not prove semantic completeness of a companion source-document set. It does not prove real behaviour follows the declaration.

Those limits are assigned, not hidden. Fresh review judges prose and declaration changes. Licence and source-document completeness are reviewed at declaration. They are reviewed again at any pin change, against the companion tree at that pin. Cases and simulated tests prove behaviour of the form. They do not prove real friction, value or proportionate cost. Those remain for the light pilot on three real cases. That pilot decides whether this orchestration becomes the default. The pilot protocol is prepared. Its measures and success criteria are declared in advance. The pilot itself remains pending until those real cases run. Recreation from zero is scoped to the tree it measured. The first record covers the 1.12.0 branch tree. That tree had 37 enhancers and 2 companions. It passed its nine golden cases, in parallel with the armed pilot. A second record covers the current declaration set. This tree declares version 1.13.0, with 44 enhancers and 3 companions. In a clean environment, selective installation accepted everything. It recreated the 15 catalog items, all 44 enhancers and all 3 vendored companions. Proposals, regimes and declared fallbacks were checked. It passed its ten golden cases. That second run used the branch package, not a released package. The [provenance note](../provenance/workflow-orchestration/README.md) and its recreation record state both outcomes with their limits. By maintainer decision, simulated behavioural tests satisfy the merge evidence criterion. Merge and release remain separate maintainer approvals; neither recreation record replaces them. The real pilot still decides the default.

No deterministic pattern is widened into a natural-language grammar to claim more. A checker warning is an attention signal, not a gate. It is never a reason to compress an operative clause. A residual is a declared boundary with review assigned.

## Questions people ask

### How are ClaudeSkills skills proposed and used?

ClaudeSkills is proposed as a companion during selective installation. Accepting it only keeps the pinned source locally. Its nine skills are Level Two enhancers. Each one is proposed when a route first needs it. After acceptance, that skill is made invocable and checked. During later work, the route signal names when it applies. You may also ask for an installed one by name. All nine are automatic-regime enhancers; none of the nine is manual-regime. Asking by name before one is installed does not install it silently. The agent proposes it then, with origin, licence, pin and limits, or uses its declared fallback if you refuse.

### How are ClaudeHarness and plan-run proposed and used?

Both are proposed as companions during selective installation. Accepting either one only vendors its pinned source. ClaudeHarness meaning is then available inside software routes. The heart still governs sequence, gates and approvals. Plan-run is only a candidate before the plan gate. It is used after plan approval, and only if the chosen execution form selects it. A one-unit or two-unit plan is proposed as a single session, without preflight.

### Why not install only the companions and enhancers?

Companions carry source meaning. Enhancers do specialist work. Neither layer declares the whole route. Neither decides sequence, gates, allowed effects, stop conditions or fallbacks. The heart carries those decisions. Without it, the agent must remember when to call each tool.

### Why is there a shared heart? Why not only install skills?

Skills are tools. A tool does not decide when it should enter. It also does not decide the sequence, gates, allowed effects or fallback. The heart carries those decisions in portable form. Companion sources deepen their own areas. Enhancers do specialist work. Without the heart, the agent must remember the workflow from scattered tools.

### With everything installed, who governs?

The heart governs route, sequence, gates, effects and stop. The software companion supplies detailed software meaning. Enhancers perform specialist phases. Plan-run prepares and closes an approved development plan run. Document enhancers produce or consolidate documents. A fallback governs only for a missing, refused, unadapted or platform-blocked tool.

### Does accepting a companion install everything inside it?

No. A companion is a pinned local source copy. It does not enable its enhancers by itself. Each enhancer remains a separate choice. One skill never has two installation paths.

### What happens if I refuse everything optional?

The heart still works. You invoke it on request if you refused the fragment. Generic fallbacks govern refused enhancers. Companion losses are declared before you choose. No optional piece is required for the essential route.
