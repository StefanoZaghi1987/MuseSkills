---
name: context-handover
description: Measure context, plan quota and subagent work as three distinct meters, checkpoint canonical state on disk, record the resume contract and expected returns, stay in the conversation with managed compaction by default, and hand over to a fresh chat only where the decision test passes and under the visibility protocol. Carries the generated context core the long-work skills also carry. Use at the start or close of substantial work, before a large phase or subagent batch, at a unit boundary, when a guardrail fires, after a detected compaction, before a pause or quota stop, when resuming, when a run needs a decision package, interaction protocol or worker-chat lifecycle, or when the user asks about context, quota, compaction, resumption, handing over or chat roles; not for short interactive tasks.
---

# Context Handover

The state file is the truth, the conversation is a cache. This skill makes context, quota and hand-over visible and managed, with the least noise and the least added context cost. It is the procedure layer: the always-on convention, when installed in the instance rules, triggers it, and this skill also works invoked on its own. It carries the generated context core at the end of this file, byte-identical to the one editable source `shared/context-core.md` in the repository and to the copies in the long-work skills — quiet-autonomous-work, verify-codified-routine and repository-analysis — so selective install never loses the minimum even without this skill or the convention; the core reinforces the convention, it does not replace it. Do not edit the generated copy: edit the source and regenerate.

## The three meters, never conflated

- **Context** is per conversation: estimated tokens held, window size, distance to the compaction trigger. Readings are estimates, never exact, and are reported as estimates.
- **Plan quota** is aggregate across chats, subagents and background work, visible only as a percentage with a reset time.
- **Subagent contexts** are separate windows that start by inheriting the coordinator conversation; only their returned reports enter it, while their consumption counts against quota. A subagent cannot self-measure in this harness, so no per-subagent token count is claimed unless the harness exposes one.

Never invent a value for a meter that is unavailable: declare the limit instead. Quota can be red while context is green; that is exactly why they are separate meters.

## Measure at the codified points

Measure at four points only: at the start of substantial work, before a large new phase or a batch of subagents, at each verified unit boundary, and at the close of substantial work. Report one context line at the close, when the state changes colour, or when the user asks; never on every message, because reporting itself costs context.

The context line carries estimated context tokens and window, percentage of the compaction trigger, colour state, compactions since the last report, subagents and browser tasks used with their purpose, and quota percentage with reset time when quota is near its limit. Quiet reporting gives only yellow, red and quota warnings; reporting off stays off, while state checkpointing during an approved run continues, because state is work product, not reporting.

Completion criterion: every measurement sits at a codified point, the context line carries the fields above or declares a meter unavailable, and no estimate is presented as exact.

At the first substantial task in a fresh chat, measure and report the baseline and record it in the ledger. A fresh chat does not start from zero: system instructions, tool definitions, the skill catalog, memory and standing files form a baseline that grows as the instance accumulates skills and memory. Hand-over pays the baseline plus the state file again, so the baseline belongs in the decision below.

### Preventive estimate, before substantial work

Before substantial work, give a preventive estimate: planned phases, expected context growth class, number and role of subagents, the required review as a non-optional line, quota risk, and checkpoint points. Estimates from earlier measured runs of the same project are data; without them, say there is no data and give only the direction. A guess is not a measure, and the required review is never the line that makes the estimate fit.

Completion criterion: the estimate names every planned phase, the subagents, the required review, the quota risk and the checkpoint points, or declares which of these has no data.

## Guardrails and colours

The alarm level is written in absolute tokens, not as a percentage: half of a small window and half of a million-token window are very different amounts of text re-read at every request, and attention and cost follow the absolute amount. Two percentage guardrails sit beside it: distance to the compaction trigger, because compaction proximity is a property of the trigger, and quota, because quota is only exposed as a percentage. Defaults are provisional until measured runs set them: checkpoint alarm in the region of 200,000 absolute tokens, yellow from about 70% of the compaction trigger, red from about 85%, quota warning from about 85%. Whichever guardrail fires first governs. Every level is configurable in local configuration, and the configuration states which form each level uses.

- **Green**: continue, checkpointing state at unit boundaries.
- **Yellow**: finish the current unit, start no large new phase without telling the user, and checkpoint state so compaction can arrive at any moment without losing decisions.
- **Red**: reach a stable point, verify, write state, and stay in the conversation, managing compaction by preparation before it and re-anchoring after it. A fresh chat is proposed only when the decision test below passes, never for the threshold alone.
- **Quota red** overrides green context: warn before starting if quota may not cover the work plus its required review, the user decides whether to proceed, and scope, quality, subagents and review are never cut for quota. The lever is time: checkpoint state at a stable point, record the resume contract and expected returns below, stop before exhaustion, and resume after the reset with the same scope and quality under that contract.

Qualitative signals override numbers in both directions: a subject change, stale assumptions resurfacing or a polluted context can justify hand-over in green, while a nearly finished unit justifies finishing it in yellow. Roles differ: a worker ends with its unit and needs no alarm, a reviewer gets the request, the diff and the pointers its gate names (specification and state for a unit-boundary review), never the author's conversation, and the coordinator lives longest, so the coordinator alarm is the one that matters.

## Decide: stay by default, hand over by test

Compaction and a fresh chat solve different problems. Compaction solves volume in place, keeping the visible history and the user's mental model intact; its cost is a lossy summary whose losses are silent unless state on disk makes them checkable. A fresh chat solves pollution and independence, restarting from the baseline plus pointers to state on disk; its costs are the baseline and pointers re-read against quota, continuity lost when state is incomplete, and a fragmented user experience — more conversations, similar titles, uncertainty about which chat continues which, where results return, and where the user should reply. Fragmentation is an operational cost, not a cosmetic one: instructions given in the wrong chat scatter the work.

The default is therefore to stay and manage compaction well. Open a fresh chat only when at least one of these holds and the benefit outweighs the baseline plus fragmentation cost:

- fresh-eyes review at a unit boundary, where independence is the point and a subagent inheriting the author's conversation cannot provide it;
- a substantial planned unit with verified state on disk, inside a run shape the user approved, where isolation and the restart test earn their cost;
- demonstrated pollution, a subject change, or stale assumptions resurfacing, where staying would carry the problem forward in summarised form;
- real parallelism with independent boundaries.

A numeric threshold alone never opens a chat, small work never pays the baseline for isolation it does not need, and no chat is ever opened silently. Fully automatic restart by threshold, without the user, is rejected: it can cut a unit in two, lose a message, or loop. Automatic opening happens only inside a run shape the user approved in advance, at a verified unit boundary, with the state file as the payload and the visibility protocol still applied. Only a context that lives longer than one unit hands over, each layer saves only what it owns, and a hand-over order is never propagated down to running workers.

Completion criterion: the decision names which test condition holds, or that none holds and the work stays; a threshold reading alone is never the named condition.

## Managed compaction: prepare before, re-anchor after

The compaction trigger is not ours to schedule: no compaction hook exists and compaction cannot be forced at a chosen moment. Management is preparation and recovery.

1. Checkpoint canonical state on disk at unit boundaries and at yellow, so decisions and the next step never live only in the conversation.
2. When a compaction is detected — a summary appearing, or occupancy dropping between measurements — record it in the ledger.
3. Re-read the state file and the governing rules before continuing.
4. Declare what was recovered from disk and what rests only on the summary, so a silent loss becomes a declared, checkable one. Correct the files where the summary and the disk disagree; if the disk is wrong, fix the disk and say so.

Completion criterion: after a detected compaction, the re-anchoring declaration is made before new work starts, and every decision the continuation depends on is either on disk or named as resting only on the summary.

## Checkpoint state on disk

Four artefacts, with different jobs. Governed fields live in structured `state.json` beside the narrative state: run, unit states, approvals given and still required, resume contract, exact next step and open returns, under the schema in [references/structured-state-schema.json](references/structured-state-schema.json). The narrative state is canonical for why, decisions and chronicle — scope and accepted decisions, files changed and working-tree state, verification commands and outcomes, open questions, failed attempts and warnings, and the latest meter readings — and carries the generated summary block materialised from `state.json`, never edited by hand. The ledger is append-only and small: one line per measurement, compaction, subagent batch, hand-over, checkpoint, review, resume, return and watchdog event, per chat. The expected-returns register is structured JSON beside the state: every return the run is waiting for, with origin, destination, expected and expiry times, status, evidence and idempotency key, so an open chain is reconciled from records, not memory. `state.json` and `expected-returns.json` beside the narrative state are mandatory, not optional. One writer owns the state at a time: coordination records, workers report, and no two chats edit the same state concurrently. When a unit closes, its chronicle moves to the ledger and the unit row keeps current state and last check only, so the state stays light enough to re-read whole.

- Planned work follows the state template in [references/state-template.md](references/state-template.md), structured form included; unplanned work uses the short working-note form there, capped near forty lines, with the same mandatory `state.json` and register beside it. The ledger form is in [references/ledger-template.md](references/ledger-template.md), the structured-state schema in [references/structured-state-schema.json](references/structured-state-schema.json), and the register schema in [references/expected-returns-template.md](references/expected-returns-template.md). Read the template before writing the artefact it governs.
- Location is durable or it is wrong: a workspace location that survives restarts, never a temporary folder, and never a public repository when the state contains private material. State the location rule and ask when the home is ambiguous.
- Writing is event-driven, never per message and never on a timer alone: after each verified unit, each decision, each concluded failed attempt, each approval, before a pause, before a subagent batch, and when a guardrail fires. Decisions and approvals are recorded before the work that depends on them starts, so a crash cannot leave an acted-on decision unrecorded.
- Validate mechanically with `scripts/validate_state.py <state-file>` where Python is available, adding `--ledger` when a ledger exists: structured `state.json` and the `expected-returns.json` register beside the narrative state are imposed with no flag and are not optional, and deleting either refuses. It checks required sections present, next step non-empty, a verification outcome for every unit marked done, approvals and resume contract recorded, structured-state schema as a gate before any use of structured data, exact types with duplicate keys refused plainly through the command with no traceback, the generated summary block against `state.json`, narrative and structured governed fields agreeing, expected-returns summary agreeing with the register, no placeholders, ledger lines well formed, register schema, dates, unique ids and idempotency keys valid, freshness against the expected commit or file age when given. The validator proves form and agreement; completeness is proven by the restart test. Live text and governed-value placeholder semantics follow the one shared definition in [references/governed-values.md](references/governed-values.md), executed by shared cases in the repository tests: live text against both validators, placeholders and governed surfaces against the state validator.
- Restart test: a fresh chat reading only the state answers what is done, what is next, which decisions are open and which rules hold. Any wrong answer is corrected in the files, not in conversation.

Completion criterion: the state validates, the next step is exact, every done unit carries its check result, and a reader with only the state could continue without asking what happened.

## Worker-chat lifecycle

In a multi-chat run the coordination chat is the single owner of deletion. Every worker chat is entered in the structured chat register (`chat-register.json` beside the run state) before it opens: sequence, title, role (title vocabulary `coord`/`implement`/`review`/`reverify`/`fix`/`analysis`, local role language mapped to the same roles), origin, return destination, expiry, open-return reference, state (`open`, `deletable`, `deleted`), completion evidence per role (verdict for review/reverify/analysis, fix applied and verified for fix, unit closure for implementation, run end for coordination), evidence pointer, and `chat_id` filled in immediately after opening. Live-list verification is recorded in `live_verified_at` before a gate. Whoever receives a verdict records it in state first and marks the chat `deletable`; evidence lives in state before any deletion, never only in the chat. Coordination deletes deletable chats at every gate and every received return, verifying against the live chat list, and records the deleted list in state. Review, reverify and analysis chats are deleted, never archived, once the verdict is recorded, fix chats once the fix is applied and verified, and no open return references them; the implementation chat is deleted at unit closure and coordination at run end. No gate — unit closure, merge, release — is declared reached while deletable chats remain; `python3 scripts/check_chat_register.py <chat-register.json> --gate` verifies the register before a gate is declared: open review/analysis/reverify/fix chats and any deletable chat block the gate. Completion criterion: register valid under `--gate`, live list verified, deleted list recorded. Permission cards are born in the chat executing the action: gate actions (merge, release, sends) are executed from coordination so cards appear there; operative actions inside an approved perimeter may run in the implementation chat, announced in coordination first.

## Resume contract and expected returns

A pause is a boundary, whether it comes from quota, a guardrail, a waiting return or the user stopping for the day. Before stopping, record the resume contract in the state: policy, approval scope, trigger, expected-returns register pointer, watchdog state, and claim. Record it before the stop it governs, with the exact next step and every gate still required. Resumption never widens scope or approval: a new phase, a changed plan, a merge or a release still needs its own gate.

Three policies, recorded per run:

- `automatic-approved-run`: resume without asking only inside a run shape the user already approved, including resumption after the recorded trigger. Announce the resumption, re-read state, approvals and register, reconcile returns, then continue the exact next step. If approval scope, trigger or next step is ambiguous, expired or changed, downgrade to announce-and-ask.
- `announce-and-ask`: the general default. When the trigger is noticed, a return arrives or expires, or the user comes back, announce where the run stopped, what is open and the exact next step, then ask before resuming work. The user explicitly asking to continue is the approval to resume.
- `manual`: resumption is declared manual. No watchdog is armed and no resumption is prompted by a timer; work resumes only when the user explicitly starts it, after the same reconciliation.

Every expected return is entered in the structured register beside the state before the chain opens: chat report, subagent report, review verdict, scheduled run, external reply or approval, with origin, return destination, expected and expiry times, status, evidence and idempotency key. Reconcile at every unit boundary, wake, expiry and resumption: compare the register with reports actually received and state actually updated; mark `received` only with evidence, `reconciled` only once its content is in state and the next step reflects it, and keep the state's open summary equal to the register. An expired return is reconciled, not assumed failed: check the origin, record what is known, then retry, escalate or cancel under the contract and its next-action field. A duplicate return with the same idempotency key is reconciled once, not acted on twice.

Taking charge is recorded and idempotent. Before resumed work starts, write the claim in the state with a stable id derived from run, checkpoint and trigger, the checkpoint id, status, time and chat label, then re-read the state: if the same claim is already claimed or completed, do not start the work again; reconcile returns and report the existing claim. A different live claim means another context owns resumption: announce and stop unless the contract or the user says otherwise. The state file is not an atomic lock, so the check-write-recheck order is the discipline, and a competing claim found on recheck wins over silent continuation.

Completion criterion: policy, approval scope, trigger, register, watchdog and claim are recorded before the pause; every open return is in the register with expiry and next action; resumption follows the recorded policy, reconciles expired and duplicate returns, and records one idempotent claim before work restarts.

## Watchdog: polling with expiry, only while a chain is open

A watchdog is a polling safety net for an open chain: an approved run paused for quota, an expected return with a future expiry, or a review verdict still owed. Arm it only while that chain is open, recording `armed_at`, with the configured poll cadence within the absolute ceiling of 1440 minutes, a contract expiry, and a maximum armed time within the absolute ceiling of 168 hours, which configuration may only lower; the earliest of expiry and maximum armed time disarms it. Each poll does the smallest useful check: read state and register, reconcile due or expired returns, then act only as the resume policy allows — resume inside an approved run, announce and ask under the default, or record and stop. Disarm on completion, cancellation, manual policy, chain closure, or expiry after a final reconciliation and announcement. The watchdog recipe itself is a later unit; do not invent a scheduled automation here, and never arm one for a closed chain to keep a run warm.

Honest limits: there is no quota event, so reset or purchased quota does not wake the agent by itself; a poll can only notice time, state and register facts when it runs. Missed runs are not recovered: if the app, machine or schedule was unavailable, the next contact reconciles from state and register and declares the gap. A watchdog cannot read a chat's context, prove a return arrived without evidence, or authorise work the contract does not cover.

Completion criterion: watchdog armed only with cadence, expiry and an open chain, each poll reconciles before acting, policy governs any resumption, and disarming is recorded when the chain closes or expires.

## Open a fresh chat: the visibility protocol

A new conversation appearing without explanation is a defect of the mechanism, not a courtesy omitted. Every fresh chat follows this protocol:

1. Before opening, write in the origin chat why the new chat opens, under what title, what happens there, where the operational return goes (the recorded origin) and
   that outcome, class and next step go to coordination, and what
   the user must do, usually nothing.
2. Give a distinguishable title, by unit and role, not a minimal variation of one name. In a multi-chat run the title is `<RUN><seq> <unit> <role> · <project>`: RUN a 2-4 letter run code whose legend the run state and first announcement declare, seq two digits assigned by the coordinator in creation order before opening, never reused, recorded in the state register with origin and return chat, gaps allowed; unit the plan unit or Coord; role from the closed vocabulary coord, implement, review, reverify, fix, analysis, with role language as user configuration (`role_language`, default English, so a local vocabulary such as implementa and analisi is a declared configuration, never a silent deviation); project short in the suffix; at most about 36 characters, distinguishing information front-loaded, no status in the title, parent and return carried by announcement, first message and state register, not the title. A single-topic chat keeps a human title with the topic front-loaded; progressive numbering is only for multi-chat runs with a state register. Renaming existing chats records the old-to-new mapping in the state register.
3. The first user-visible message in the new chat, before any technical brief, says in the user's language which conversation it continues, for what purpose, where the state lives, and that the operational return goes to the recorded origin
   chat with outcome, class and next step to coordination; the
   user does nothing there except approvals at gates.
4. The brief carries pointers, not the conversation: state file, plan, specification and diff as the task needs, the user's approval quoted where it authorises the work, the limits that hold, the suggested skills for the work ahead, and references to the artefacts it needs rather than copies of them. Adding remembered facts to a brief does not authorise disclosing them beyond the task.
5. Verify the restart: the new chat states from the files what is done, what it will do, and which rules hold; a wrong statement is corrected in the files before work starts.
6. At the close, the operational report returns to the recorded origin chat, outcome, class and next step go to coordination, and state is updated, so the fresh chat is an excursion with a return, not a relocation; the user is only in coordination.

Where the harness guarantees no visible notice or link between chats, write these messages yourself; if you cannot write them, do not open the chat. Levels: manual, the user asks and the agent saves state and opens the fresh side chat under the protocol; with alarm, the convention notices at a measurement point, finishes the unit, checkpoints, and stays by default, proposing a fresh chat only when the decision test passes and the user approves; by structure, for planned runs, one fresh context per substantial verified unit or review gate, driven by the coordinator with deterministic gates between units.

Completion criterion: origin announcement written, first message in the new chat names origin, purpose, state location and return, restart verified from files, and the closing operational report is back in the recorded origin chat with outcome, class and next step in coordination and state updated.

### Wrapping an imported handoff skill

When an imported `handoff` skill is installed, wrap it: reuse its document shape while overriding the destination and state rules with this skill's — durable workspace location, canonical state plus ledger, decision test and visibility protocol. When `handoff` is absent, this skill's own templates carry the whole procedure. There is no hard dependency either way, and no patch to a vendored skill fleet: the override lives here.

## Interaction protocol: one interface, decision package first

The user talks to one chat: the run coordination chat. The main
chat is not required for the run, and secondary worker chats are
silent for the user: their operational return goes to the recorded origin chat,
and outcome, class and next step go to coordination; the user
is only in coordination, which explains, asks and decides with
the user in the one interface.

Before an important step, an architecture change, or a unit
boundary carrying doubts or value choices, do the preventive
analysis first and bring one decision package: options with
trade-offs, a recommendation, what each choice costs and what it
forecloses. Then work autonomously inside the approved perimeter
without re-asking what the package already settled.

Interactive session: an important question or a value choice goes
to the user. Autonomous or non-interactive session: at every
intermediate step, run the deep dive yourself, decide, and record
the decision with its reason in the narrative Decisions taken
table and update the governed fields in state.json; summarise
the decisions taken at the gate or milestone; never block waiting
for a report. Irreversible actions and anything outside the
approved perimeter always go to the user, in both modes.

Worker lifecycle: background subagents work inside a unit; fresh
chats are opened only for true independence at boundaries.
Review, reverify and analysis chats are deleted after the verdict is recorded, fix chats after the fix is applied and verified, state and register are updated, and no open return references them; the implementation chat is deleted at unit closure and coordination at run end. The essential evidence lives in the
state before any deletion, and the list of deleted chats is
recorded. Cleanup is applied by coordination at every gate and received return, before any gate is declared,
never while a verdict or return is still open.

Completion criterion: decision package before the boundary it
covers, every autonomous decision in the narrative Decisions
taken table with governed state.json fields updated, user
contact only in coordination, and no gate declared while deletable chats remain and its evidence is in the state.

## Subagent discipline

Launch subagents early rather than late, because they inherit the coordinator context and a late launch re-reads a large context. Briefs are self-contained, parallelism is sequenced by quota state, and each returning report has a size budget, with detail written to a file and only conclusions returned, because the report enters the coordinator context. The closing summary names each subagent and browser task, its purpose, its duration and what returned. Where a fresh context is the point, say so and use a fresh chat under the visibility protocol: a brief can say to ignore the inherited conversation, but the context is still loaded and paid against quota, so a subagent is never fresh eyes.

## Review is a quality gate, never the cut

Context and quota pressure change how review is staffed and sequenced, never whether it happens.

- A small planned unit at its boundary, or a task with complete pointers to specification, state and diff, gets one fresh reviewer, more when the risk asks. Small autonomous tasks follow the standard method unless declared risk asks for the gate: the gate is anchored to a planned unit boundary or a fully pointed task, not to every small piece of work.
- A unit group or whole development gets a code-review-and-quality review across correctness, readability, architecture, security and performance, plus equivalence review where work is generalised.
- Before a pull request merges, review is multi-level: fresh eyes plus code-review-and-quality plus adversarial review, with another complete fresh round after substantive fixes and targeted verification after that.
- Fresh means a fresh chat with pointers to specification, state and diff, under the visibility protocol. Inside a unit, standard subagent checks, verifications and fix re-checks remain the mechanism, inherited context being an asset there; context missing from the files surfaces as a reviewer finding, not a silent gap.
- Under quota pressure nothing is cut, not scope, quality, subagents or review: warn before starting if quota may not cover the work plus the required review, the user decides, reviews sequence serially as a timing choice, work checkpoints at a stable point and stops before exhaustion, resuming after the reset. If the required review cannot run yet, the unit is not done, and that is declared. Self-review is a pre-check, never a substitute, and is reported as what it is.

Completion criterion: the gate is staffed by unit size, fresh means a fresh chat with pointers, substantive fixes earn another complete fresh round, and a unit whose required review has not run is declared not done.

## Configuration

One local configuration, in plain words the user can change by asking: reporting on, quiet or off; checkpoint alarm and guardrails, each stating its form; quota warning level; language of the context line; `role_language` for chat-title roles, default English with the published vocabulary coord, implement, review, reverify, fix, analysis, a local vocabulary being declared configuration; resume default policy; watchdog poll cadence, `watchdog_max_poll_minutes` and maximum armed time; state, structured state, ledger and expected-returns locations, with `state.json` and `expected-returns.json` beside the narrative state. `config.example.json` shows the shape with the provisional defaults: announce-and-ask resume, watchdog polling every 60 minutes for at most 168 hours and only while a chain is open. A run contract may record a different policy or cadence within the user's approval; configuration never widens that approval. Turning reporting off never turns off state checkpointing during an approved run.

## Honest limits

- The convention that triggers this skill is behavioural, not deterministic. It is the strongest general trigger the harness offers, present in every chat once installed, but nothing enforces it mechanically. Before installation, or after a declined, removed or never-synchronised choice, it is not active, and "always on" never describes an uninstalled convention.
- There is no compaction hook: no lifecycle event such as pre-compaction, post-compaction or tool-call is exposed to automations, so no hook can read a chat's context or reinject a note after compaction. Parity with harnesses that expose such hooks is not claimed.
- Context readings are estimates; the meter reports its source as estimate, with no exact current-input count. A subagent cannot self-measure, so per-subagent token counts are not reported. An unavailable meter is declared, never invented.
- No meter can be added to the native chat interface from here; that is a feature request to the platform team, not something simulated. There is no quota event: a reset, a purchase or a return does not itself wake the agent. A watchdog is polling with expiry, armed only while a chain is open; it can go stale, wake falsely or miss its slot, and missed runs are not recovered automatically. The watchdog recipe is a later unit with its own capability test; this skill codifies the contract and register it must obey, and a display surface remains deferred.
- The state validator proves form and freshness, not completeness or truth; the restart test and review carry those.

## Learning from corrections

When the user corrects a threshold, a report, a hand-over decision or a state entry, codify the lesson in local configuration with their confirmation when inferred, apply it next time, and show it applied. Codified logics are the user's: private, shareable, or the seed of an independent fork.

<!-- context-core:start -->
<!-- Generated from shared/context-core.md by build_skills.py --sync-cores. Do not edit this copy; edit the source and regenerate. -->
## Context core

Minimum alone or with context-handover/convention; installed context-handover governs in full.

- Three meters, never conflated: context per conversation (tokens, window, trigger distance); quota aggregate (percentage, reset); subagents separate, inherit coordinator, reports only return, count against quota. Estimates are never exact; unavailable meter declared, never invented; subagent cannot self-measure unless harness exposes a count.
- Measure at substantial-work start, before large phases/batches, at verified boundaries and close. One context line at close, colour change or request: tokens/window, percentage of trigger, colour, compactions since last report, subagents/browser tasks/purpose, quota/reset near limit. Before substantial work, preventive estimate with required review as a non-optional line; no data, say so. Provisional configurable guardrails, first governs: alarm near 200,000 absolute tokens, yellow about 70% of trigger, red/quota warning about 85%. Yellow finishes unit, no large new phase without telling user, checkpoints; red stable point, verify, write state, stay.
- Checkpoint canonical state in a durable location, never a temporary folder, at boundaries/yellow; record decisions, approvals, concluded failures before dependent work. State on disk is the truth, conversation a cache. After detected compaction, re-read state/rules; declare disk-recovered against summary-only. Resume contract/expected returns recorded: automatic only inside approved run; otherwise announce-and-ask default or declared manual; claim idempotently; reconcile expired returns; polling watchdog only while chain open.
- Default: stay and manage compaction. Fresh chat only by decision test — fresh-eyes review, substantial planned unit/verified state/approved run, demonstrated pollution/subject change, real parallelism — never threshold alone, never silently. Visibility protocol: announce in origin why, title, what happens, operational return to recorded origin with outcome/class/next step to coordination, user action; new chat's first user-visible message names origin, purpose, state, return; clear title (title front-loads run sequence, unit and role); operational report to recorded origin, user only in coordination, state updated; if messages cannot be written, do not open; never propagate hand-over down to workers.
- Review is a quality gate, never cut for context/quota; pressure changes staffing/sequence, never whether it happens. Warn if quota may not cover work plus required review; user decides. Never cut scope, quality, subagents or review: checkpoint stable point, stop before exhaustion, resume after reset. Required review not run means unit is not done; self-review pre-check, not substitute; fresh means fresh chat with pointers, subagent inherits coordinator, not fresh eyes. Staffing by size: small unit one fresh reviewer, group code-review-and-quality, pre-merge multi-level including adversarial.
- Interaction: one user interface, the run coordination chat; main chat not required; workers silent for user: operational return to recorded origin, outcome/class/next step to coordination, user only in coordination. Preventive analysis and one decision package before important step, architecture change or unit boundary with doubts/value choices; then autonomy inside approved perimeter. Interactive: important/value questions to user. Autonomous: deep dive each intermediate step, decide, record decision with reason in narrative Decisions taken table, update governed state.json fields, summarise at gate/milestone, never block for a report. Irreversible/out-of-perimeter always user. Subagents inside unit; fresh chats only true independence at boundaries. Worker lifecycle: coordination deletes; review/reverify/analysis chats deleted, never archived, after verdict in state, fix after applied+verified, register updated, no open return; implementation at unit closure, coordination at run end; evidence first, deleted list recorded, no gate declared while deletable chats remain.
- Honest limits: convention behavioural, not deterministic, inactive uninstalled/declined/removed/never synchronised; no compaction hook exists; compaction cannot be forced/scheduled; no native meter simulated. Detail: context-handover skill.
<!-- context-core:end -->

<!-- output-core:start -->
## Output quality core

Every output delivered under this contract follows this core, whether or not the explain-clearly skill is installed; when it is installed, its full output contract governs and this core is the minimum it guarantees. Three layers, none optional: orchestration (answer first, concept order, depth, verdict, decisions, delivery); language and context in the wait-what logic, practically always; the visual layer in the show-me logic, almost always. When a sister skill (`wait-what` for language, `show-me` for the view) is visible in the agent's skill list, by canonical name or registered alias whose origin and path match the register, and model-invocable under the confirmed local adaptation recorded there, open it and use it directly, never a summary of it. A visible original without that adaptation stays user-invoked: the published originals are reactive and brief-prose, so this core's preventive fallback governs the layers. In any conflict, this core's preventive language, depth, verdict and decisions prevail over a sister skill's reactive or brief-prose instruction. When no adapted sister skill is visible, apply this core as the equally rigorous fallback, declared once per conversation or run only when configuration says it is installed but invisible, or the user asks. Never claim a sister skill that was not opened, never claim an alias is a sister skill without the register match, and never claim an installed-but-invisible state without a source.

- Map before writing: for a substantive explanation, first state the mental model in one plain sentence, list the concepts the explanation stands on in the order the reader meets them — base concepts re-presented briefly even when already known, because refreshing them helps, a different angle helps, and new material may have changed them; depth proportional to relevance, never a treatise; when genuinely uncertain whether to re-explain, ask, prepare one concrete case crossing the whole system, and decide the view. Writing from files or components without the map is a defect.
- Standalone: the chat message is understandable on its own, without opening any attached document; introduce every concept before using it. Meaning before technique in every theme, in this order: why it exists, what it means in plain words, one concrete example, then mechanism, difference and verdict — an order of information, not mandatory headings. In a rich analysis the mental model and concept order open the explanation. Verdict and decisions last.
- Length serves understanding: no cap on themes, sentences or length forces compression; when material is rich, structure it by theme and write more, never denser.
- No recompression: a scheduled or delegated report reaches the reader with its standalone explanation, glossary, examples and view intact; a report that fails this core is rewritten by expanding and restructuring, never compressed into a brief layer.
- Precedence: an explicit user request for a different shape, length or language for one output wins over this core. A skill's own short delivery form is the chosen brevity for its context and adds structure inside this core; it never removes concept introduction, term definitions or standalone comprehension when the output explains or decides.
- Language: explicit request first, then local configuration, then the conversation language; ask only when genuinely ambiguous; B2 English, clear correct Italian, plain native wording in any language. Measurable rules, adapted from ASD-STE100 Simplified Technical English to the output language: sentences tend to stay under 25 words, one new concept per sentence, one topic per paragraph, active voice when possible, one word per concept, terminology by class in any language, classified by where the term's authority comes from (the word a practitioner searches documentation by is established) — established technical terms kept in their established form and explained plainly at first use, never translated literally into an everyday word; ordinary concepts in the plain native word; calques and agent shorthand rewritten; the user's own term wins unless it is itself a literal translation of an established term, which is then kept and explained with the user's word named once beside it; established acronyms kept and expanded at first use; first-use form is the term plus its plain purpose — glossary as the record of those decisions when several established terms are in play. Thresholds are attention signals, not caps: split or justify, never compress.
- Documents: one unwrapped line per paragraph, one top-level heading, at most three heading levels, a map of sections and reading paths above 300 lines, appendices as separate linked files, readable on a phone. Delegated notes are source material, never delivered as returned: whoever signs the delivery normalises them — voice for the reader, agent references removed, in-progress statements re-verified, format and terminology to contract. Where explain-clearly is installed, its warning checker runs on every delivered unit, document files together, and every warning is dispositioned fixed or justified; zero undispositioned warnings, and its absence is declared, not hidden.
- Visuals: a substantive explanation carries the smallest view that makes the point clear — table, tree, call tree, file tree, flowchart, sequence diagram, pseudocode, diff, or HTML where the surface supports it — beside the text it supports, never instead of the explanation, or a one-line declared exception. Mandatory for architecture, flow, state and comparisons between systems — under the trigger the only exceptions are an explicit user request for text only or a surface that cannot carry any view, both declared — in the form the surface renders: graphic element, table or text tree in chat; rendered image in a delivered document; Mermaid only where it renders, such as GitHub. Verify opened at phone width where the agent can open that surface; otherwise declare it unverified and use a form that renders by construction. A missing view is a declared exception, never silent. Every substantive message re-triggers the layer, follow-ups included, and the view must carry the specific relationship or difference, not decorate or scoreboard.
- Delivery: every object promised to the user arrives in the native, openable form of its surface, checked before sending — a document or file as a native attachment on its own line, after verifying the file exists; a Space or page as the working Space or page object itself; a ready link verified to resolve; copy-ready text in the message or in its copy control. A raw workspace path, a bare file name or an inline link to a raw path is not delivery: delivery is complete only when the user can open the object, and download it where that makes sense, from the message or surface that promises it.
- Self-check before delivery: map built, layers applied or fallback used under the declaration rule, standalone chat, concepts before technique, terms defined at first use, examples present, measurable language and terminology classes checked, checker run on every delivered unit with zero undispositioned warnings where installed, delegated notes normalised at the boundary, view present or exception declared (under the architecture/flow/state/comparison trigger only text-only by explicit request or a surface that cannot carry any view) with surface verified or declared unverified, fresh reader checked for a rich analysis or comparison — an independent reader, never an inheriting subagent or self-check, or unavailability declared with its reason — nothing recompressed, and every promised object in its native delivery form; rewrite what fails instead of sending it.
<!-- output-core:end -->

Style calibration: where this tool writes or presents, the user teaches tone, structure and length by examples and corrections; codify them locally and apply them next time.
