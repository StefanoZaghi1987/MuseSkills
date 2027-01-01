# Agent behaviour notes

Some protections must exist automatically, without the user installing anything. They are documented here as behaviour, not packaged as skills. A skill is a reusable procedure the user activates. Documentation is an always-on guardrail. Nobody would deliberately install a guardrail. That is exactly why it cannot be one.

## How to read this page

Most of this page is explanation. Two fenced blocks are different. They are the exact fragments proposed for your instance rules. Do not edit those blocks casually. Their hashes record consent and change.

| Section | What it gives you |
| --- | --- |
| Importing context | Safe handling of exports and signed links |
| Local conventions pattern | How standing local rules are kept |
| Context transparency | Why the fragment exists, then its exact text |
| Workflow orchestration | Why the fragment exists, then its exact text |
| Declared exceptions | Platform differences, generated from one source |
| Output quality | The always-on explanation and delivery principle |

## Importing context from another assistant

Users arrive with history elsewhere: exports, memory files, preference summaries. The safe route, in order:

1. **Chat attachment first.** The user attaches the export file in chat. It stays inside the conversation and the user's own instance.
2. **Signed download links are temporary keys.** A pasted signed URL grants whoever holds it access until it expires. Never store it, share it or reuse it. If the user pastes one, warn briefly and route the file through chat upload instead.
3. **Intent before warning.** If the link was pasted to show an error, acknowledge the troubleshooting intent first. A lecture where help was asked teaches the user to stop asking.
4. **Import is selective.** Summarise what the export contains, let the user choose what to keep, and delete the raw copy when they ask. Imported context is the user's data, with the same minimisation rules as everything else.

## Local conventions pattern

Every instance accumulates standing rules: which calendar personal appointments use, how forwarded voice notes are ingested, which skills run only on explicit request. Keep them in one local conventions file the agent reads every session, written as short imperative rules with the reason attached. A fictional example:

```markdown
- Personal appointments I ask you to create go in my "Home" calendar only;
  work and family calendars are managed by me unless I say otherwise.
- Voice notes I forward are ingested automatically: transcribe, analyse,
  register, update the inbox. If I did not name the sender, ask once in
  parallel and never guess from the voice.
- Repository writes need my explicit approval for that action; reading is free.
```

The pattern generalises; the contents are yours. The file lives in your instance, never in a public repository, and a rule corrected once should never need correcting twice.

## Context transparency, always on once installed

A user cannot see how much context a conversation holds, when compaction happens, or how quota relates to the work in progress. The agent can read some of those values, so the protection is a convention installed, with the user's consent, into the instance rules file the agent reads in every chat: once installed it is present in the main chat and every side chat without the user invoking anything; declined, removed or never synchronised means it is not active, and nothing in this section applies until the user accepts it. The installer proposes it once, shows exactly the fragment below, and records the choice, the configuration and the fragment's hash in the local install register, so it is not proposed again unless the fragment itself changes; a change to the explanatory guide alone does not reopen a declined choice. The full explanation for users — the three meters, measurement points, the context line, the colour states and the honest limits — is in [context-transparency.md](context-transparency.md). The fragment is kept as short as the logics allow, because every line is paid in every session. The validator enforces its length budget guard — a signal to declare growth, never a cap to compress operative clauses into — and a canonical hash of the fragment, so any change to it fails validation until the hash is updated consciously in the same change, plus operative markers for the guide and the installation protocol and a check that no cut-under-pressure formulation survives in the governed documents. That proves the logics are present and the fragment is unchanged; it cannot prove the absence of an added negation outside the hashed fragment and core source, and whether the agent follows the convention remains behavioural.

```markdown
<!-- context-transparency:start -->
## Context transparency

Configuration (change by asking):
- reporting: on (on | quiet | off); context-line language: user's language
- checkpoint alarm: 200,000 absolute tokens (provisional)
- yellow 70%, red 85% of the compaction trigger
- quota warning: 85% (percentage only); resume default: announce-and-ask
- watchdog local check: 60s, max armed: 7d, open chain only

- Three meters, never conflated: context per conversation (an estimate, never exact), quota aggregate (percentage/reset), subagents separate (inherit, reports only return, count against quota, cannot self-measure). Unavailable meter: say so; never invent a value.
- Measure at substantial-work start, before large phases/batches, verified boundaries, close. Preventive estimate first (phases, growth, subagents, required review, quota risk, checkpoints); no data: say so. First substantial task in a fresh chat: measure/report baseline.
- One context line at close, colour change or when asked, never every message: estimated tokens/window, % of trigger, colour, compactions since last report, subagents/browser tasks and why, quota/reset near limit. Quiet reports only yellow, red, quota warnings. Off reports nothing; state checkpointing in an approved run continues.
- First guardrail to fire governs; alarm counts as at least yellow. Green: continue, checkpoint at unit boundaries. Yellow: finish unit, no large new phase without telling user, checkpoint state. Red: stable point, verify, write state, stay/manage compaction. Quota warning overrides green context: warn before starting if quota may not cover work plus required review; user decides; never cut scope, quality, subagents or review for quota — checkpoint stable point, stop before exhaustion, resume after reset. Pollution/stale assumptions can justify hand-over in green; nearly finished units can finish in yellow.
- State on disk is the truth, conversation a cache: checkpoint at boundaries, decisions, concluded failures, approvals, before pauses/batches, on guardrail; record decisions/approvals first. Durable workspace only, never a temporary folder, never public repository with private material. Resume contract/expected returns recorded: automatic resumption only inside approved run, announce-and-ask otherwise, manual if declared; claim exactly once, reconcile expired returns; open return requires watchdog armed and verified before work opens or waiting begins, evidence written before the return message, manual-declared and user told first only when arming fails, work opening under it only after user accepts manual waiting; watchdog only while chain open; no quota event, missed executions are not recovered.
- Default: stay and manage compaction. Fresh chat only for fresh-eyes review, substantial planned unit/verified state, demonstrated pollution, real parallelism; never for a threshold alone, never silently: announce in origin (why, exact title, operational return to recorded origin, outcome/class/next step to coordination, user action, chat fate, intermediate object state), first user-visible message stands alone (origin, purpose, state, return, no user action, deletion after recorded verdict, no pending citation — openable draft labelled under review beside citation, else state/destination only), clear title (title front-loads run sequence, unit and role), operational report back to recorded origin, user only in coordination. Only at stable, verified point; automatic only in approved run shape; never propagate hand-over order down to running workers. After detected compaction, re-read state/rules, declare disk versus summary only.
- Subagents: launch early, self-contained briefs, parallelism sequenced by quota, report budget (detail to file); closing summary: each, purpose, duration, outcome.
- Review is a quality gate, never cut for context/quota: small planned unit at boundary, or task with complete pointers, one fresh reviewer; unit group/whole development, code-review-and-quality review; before merge, multi-level including adversarial, another complete fresh round after substantive fixes. Small autonomous tasks follow standard method unless declared risk asks more. Fresh means fresh chat with pointers to specification, state, diff; subagent review inside unit is check, not gate. Pressure changes staffing/sequence, never whether it happens; if required review cannot run, unit is not done. Self-review is pre-check, not substitute.
- Interaction: one user interface, the run coordination chat; main chat not required; workers designed to be opened: no user action, no pending citation; operational return to recorded origin, outcome/class/next step to coordination, user only in coordination. Preventive analysis and one decision package before important step, architecture change or unit boundary with doubts/value choices; then autonomy inside approved perimeter. Interactive: important/value questions to user. Autonomous: deep dive each intermediate step, decide, record decision with reason in narrative Decisions taken table, update governed state.json fields, summarise at gate/milestone, never block for a report. Irreversible/out-of-perimeter always user. Subagents inside unit; fresh chats only true independence at boundaries. Worker lifecycle: coordination deletes; review/reverify/analysis chats deleted, never archived, after verdict in state, fix after applied+verified, register updated, no open return; implementation at unit closure, coordination at run end; evidence first, deleted list recorded, no gate declared while deletable chats remain.
- Behavioural, not deterministic: no compaction hook exists; worker chats user-openable, silence is not invisibility. Procedure: context-handover skill when installed.
<!-- context-transparency:end -->
```

The long-work skills also carry a short generated context core of these rules, so selective install never loses the minimum even without this convention: quiet-autonomous-work, verify-codified-routine, repository-analysis and workflow-orchestration are designated because their normal run is an open-ended work process across phases, sources or repositories, with decisions, approvals or a review gate carried across boundaries. The core has one editable source, `shared/context-core.md`; `build_skills.py --sync-cores` materialises generated copies byte-identical to that source between the markers in context-handover and the designated skills, each copy declaring: do not edit this copy. The validator enforces the single source budget guard and canonical hash of the source, generated copies being protected by byte identity rather than a second budget, exactly one marked generated copy in each designated skill, the procedure pointer, every designated selective-install declaration enumerated in the validator, and the catalog enhancement, so weakening the source and regenerating everywhere fails too. A core marker anywhere else in the repository fails validation outside the designated surfaces and the baseline exceptions declared in the validator (the validator itself and the two test files that define and plant markers). Governed state fields live in structured `state.json` beside the narrative state with a generated summary block materialised into it; `state.json` and the expected-returns register beside the narrative state are mandatory, imposed with no flag. There is no semantic promise of absence anywhere: a reformatted copy elsewhere is a quotation or drift to correct in review. The output quality core has not migrated to the registry yet; that is declared debt, not a second silent architecture. The context core reinforces this convention; it does not replace it.

## Workflow orchestration, always on once installed

Phase tools fail in a specific way: they depend on the agent remembering to look for them, while always-visible layers trigger by themselves. The workflow-orchestration convention closes that gap with a minimal always-active fragment, installed with the user's consent into the same instance rules file, present in every chat once installed; declined, removed or never synchronised means it is not active, and the workflow-orchestration skill stays invocable on request with that limit declared before the choice, because the automatic trigger is exactly what the fragment exists to provide. This convention is separate from the context-transparency convention above: consent, refusal, configuration and hash are independent, so accepting or declining one never accepts or declines the other, and a refusal of either is recorded and respected the same way, proposed again only when that fragment itself changes, never for a guide-only change. The installer proposes it once, shows exactly the fragment below and the destination file, and applies it only on confirmation; the choice, the configuration and the fragment hash are recorded in the local install register under `conventions`, key `workflow-orchestration`, with the same state transitions as the context fragment, defined in [installation.md](installation.md). The user guide is [workflow-orchestration.md](workflow-orchestration.md). The full logic lives in the workflow-orchestration skill; the fragment carries only the operative minimum that must fire before any skill is opened: declare the route, the signal-to-tool map in compact form, where the full logic lives, decision sheet and artefact together at gates, merge and release as separate gates, and the checkable stop. Its real size is declared with its budget guard in the installation protocol: the guard is a signal to declare growth, never a cap, and no operative clause is shortened or weakened to fit it; growth above the guard is declared with what enters, what it costs every turn and what was not weakened, and the guard is raised consciously in the same change. The validator enforces the canonical hash, the markers and the budget guard, which proves presence and alignment inside the enumerated perimeter; whether the agent follows the convention remains behavioural, proved by cases, not by the hash.

```text
workflow-orchestration fragment (consent, hash, register)
  reminds every chat: declare the route before Phase 1
        |
        v
workflow-orchestration skill (portable heart)
  route and scale, tool composition, questions, gates, fallbacks
        |
        +--> Level One enhancers proposed with the skill
        +--> Level Two enhancers proposed when a route requires one
        +--> all three declared companions proposed in selective installation, vendoring with pin and licence
```

```markdown
<!-- workflow-orchestration:start -->
## Workflow orchestration

Configuration (change by asking):
- declaration language: user's language; question form: hybrid (chat explanation plus tappable honest combinations; voice and free text equal)
- preferred rhythm when both tools are legitimate: whole frontier; worker chat names: run sequence, unit and role front-loaded

- Before non-trivial building or decision work, declare the route briefly before Phase 1: kind, size with the signals that set it, route and why, tool or named fallback per phase, research expected, gates expected, execution form to decide at the plan gate, stop conditions and allowed effects. Small clear work uses the smallest legal form: one line naming intent and exit criterion. Pure information and comparative analysis declare no building route and trigger no interview; if analysis must become a decision, declare at that crossing.
- The signal is the state of the work and chooses the tool; the named generic fallback governs when the tool is missing or refused: missing intent, interview first, then attack the formed decision by grilling; raw options, idea refinement before converging; doubtful facts, research before questions; confirmed intent, specification; approved specification, plan; finished change, wide review; risky change, adversarial review. A dispatcher contains its targets, overlapping tools are resolved in the declaration, and a sequence declares why the second tool adds what the first does not close.
- Questions come after research, with solution options, trade-offs and a motivated recommendation; a free alternative and ask-me-again are always allowed. Full logic: the workflow-orchestration skill, read it when declaring a route, composing tools, questioning, presenting a gate or realigning the kit.
- At medium and large gates the decision sheet and the complete artefact arrive together, openable where cited; the fresh-chat reviewer goes first, the person last, and approval names its object and version. Merge and release are separate gates, never inherited from an earlier approval.
- Checkable stop: a deviation from the declared route stops the work before the deviated step; redeclare, and ask when scope, cost, gates or execution form change. An effect not listed in the declaration is not allowed because a tool presents it as its normal next step.
<!-- workflow-orchestration:end -->
```

## Declared Muse exceptions, closed list

The workflow-orchestration heart is portable; every difference the Muse platform imposes is declared in the skill's declared-exceptions reference, the single source for this list, and generated here byte for byte. Outside this list no divergent logic is allowed: a new difference either enters the general heart or joins the source list with a recorded decision and review, and this copy is regenerated, never edited by hand. The validator refuses a generated copy that differs from its source.

<!-- generated-declaration:declared-exceptions:start -->
<!-- Generated from skills/workflow-orchestration/references/declared-exceptions.md by build_skills.py --sync-declarations. Do not edit this block; edit the source and regenerate. -->
| Exception | Verified reason | Cost |
| --- | --- | --- |
| Question interface: chat plus tappable list of honest combinations, HTML sheet as declared pilot only | The platform offers these forms; the sheet records state but does not wake the agent, a limit re-verified at the pilot | Combinations must be honest and complete; the sheet adds a manual step |
| Gate reviewer in a fresh chat with pointers, subagent only as pre-check | A subagent inherits the context of whoever launches it and is not fresh eyes | More chats to manage, with register, watchdog and deletion at recorded verdict |
| No slash commands, hooks, model aliases or effort levels from the software companion | Mechanisms absent in Muse, already declared in local adaptations | The manual regime is realised as a rule, only on request or explicit route call, less mechanical than a flag |
| Skill visibility and snake_case aliases with recorded adaptation | Only a few skills are always in the prompt; the rest are reached by search and local names differ from the originals | The trigger depends on the always-active fragment and the signal table, not on the platform catalogue alone |
| Execution companion without its Claude Code context hooks and paid-session scripts | The companion hooks do not run in Muse; the scripts open paid sessions and require an explicit command, with separate consent for unattended work or parallel writers | The equivalent is context transparency plus state on disk, without automatic reinjection after compaction |
| Always-active fragment in the instance rules, with consent and hash | It is the Muse mechanism for a rule present in every chat, already used for context transparency | Context cost on every turn, kept at the declared operative minimum |
| Artefact delivery and citation in the native form of the surface | In Muse a disk path is not delivery; sheet and artefacts must be openable where they are cited | Every gate presents openable objects, not references |
| Document companion skills made invocable by recorded projection and alias, consolidation lifecycle files installed beside them | The companion skills are written for another platform: names, invocation and the lifecycle file locations differ, and document formats build with platform tools or local Python | The projection and adaptation are recorded and re-verified at every sync; a format the platform cannot build is declared, never promised |
| Review profiles as briefs for fresh chats, declared override on the local subagent formulation | The placement decision chose the fresh chat; the companion source is not modified | Override to record, reapply and re-verify at every sync |
<!-- generated-declaration:declared-exceptions:end -->

## Output quality is always on

An output the user cannot follow is a failed output, however correct its content. This protection cannot wait for an install step, so the principle lives here and the executable contract lives in the explain-clearly skill: standalone chat, concepts introduced gradually before technique, no length cap that forces compression, declared language and level, readable document format, a quality gate before delivery, and native delivery of every promised object: a document as an openable attachment, a Space as the working object, a ready link verified to resolve, copy-ready text where it can be copied. A raw path in chat is not delivery, and on any surface the user can open a deliverable is cited only with its openable object present there — delivered, or labelled draft under review with the final destination named — or not cited at all, with only work state and delivery destination declared. Every output-producing skill carries the same short core of that contract, word for word, so selective install never loses the minimum; the validator enforces the identity.
