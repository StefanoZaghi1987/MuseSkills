# Context transparency: what your Muse measures, reports and checkpoints

You cannot see how much context a conversation holds, when automatic compaction happens, or how much plan quota the work in progress is consuming. Your Muse can read some of those values. This guide explains the convention that makes it measure them, report them in one line, checkpoint state on disk before a boundary, record how work resumes and which returns are expected, manage compaction in the same conversation by default, and open a fresh conversation only where that genuinely helps — never silently, and never just because a number crossed a line. The convention itself — the exact fragment installed into your instance rules, with your consent — lives in [agent-behaviour.md](agent-behaviour.md); this page is the explanation behind it.

## The three meters

Everything rests on one distinction. There are three different meters, and no surface may conflate them.

| Meter | What it measures | Form |
| --- | --- | --- |
| Context | How much this one conversation holds, per conversation: estimated tokens, window size, distance to the compaction trigger | Estimated tokens and window, plus percentage of the compaction trigger |
| Plan quota | Aggregate consumption across chats, subagents and background work | Percentage only, with a reset time |
| Subagent contexts | Separate windows that start by inheriting the coordinator conversation; only their returned reports enter it, while their consumption counts against quota | Purpose, duration and what returned; no per-subagent token count unless the harness exposes one |

A capability test verified the context meter and the quota reading in a side chat, and that a subagent's report returns to the coordinator. The same test found that a subagent cannot self-measure: the context-meter tool is not available to it, so its inheritance cannot be compared with the parent's readings and no exact per-subagent token count exists to report. The convention therefore never asks a subagent to measure itself, and never invents a value for a meter that is unavailable: it declares the limit instead. Context readings are estimates, never exact, and are reported as such.

## When it measures, and the context line

Measurement happens at four points only: at the start of substantial work, before a large new phase or a batch of subagents, at each verified unit boundary, and at the close of substantial work. Reporting itself costs context, so the report is one line, given at the close, when the state changes colour, or when you ask — never on every message. An example, with invented numbers:

```text
Context: ~97,000/350,000 estimated tokens (36% of the compaction trigger) — green. Compactions since the last report: none. Subagents/browser tasks: 1 subagent for a capability probe, 0 browser tasks. Quota: 88%, reset in three days.
```

Before substantial work you also get a preventive estimate: planned phases, expected context growth class, number and role of subagents, the required review as a non-optional line, quota risk, and checkpoint points. Estimates from earlier measured runs of the same project are data; without them, Muse says there is no data and gives only the direction, because a guess is not a measure.

A fresh chat does not start from zero: system instructions, tool definitions, the skill catalog, memory and standing files form a baseline. In the capability test, one fresh chat measured a baseline of roughly 81,500 estimated tokens of a 350,000-token window, about 30% of its compaction trigger; your instance will differ, and grows as it accumulates skills and memory. The convention measures and reports the baseline at the first substantial task in a fresh chat, because hand-over pays the baseline plus the state file again: it is worth it only when independence, isolation, demonstrated pollution or real parallelism outweigh that cost and the fragmentation of your conversations. Compaction risk alone is managed where you are, not by moving.

The flow below is context colour only; quota warning follows the same warn-and-decide rule and never cuts review.

```mermaid
flowchart TD
    A[Measure context and report one line] --> B{Colour}
    B -->|Green| C[Continue, checkpoint at boundaries]
    B -->|Yellow| D[Finish unit, checkpoint, warn before large phase]
    B -->|Red| E[Stable point, verify, write state, stay]
    C --> F{Fresh chat test passes}
    D --> F
    E --> F
    F -->|No| H[Stay with the colour behaviour]
    F -->|Yes| G[Announce, open fresh chat, return to origin]
```

## Green, yellow, red — and quota

The alarm level is written in absolute tokens, not as a percentage: half of a small window and half of a million-token window are very different amounts of text re-read at every request, and attention and cost follow the absolute amount. Two percentage guardrails sit beside it. The compaction guardrail expresses distance to the harness trigger, because compaction proximity is a property of the trigger, not of the window. The quota guardrail is a percentage because quota is exposed only as one. Whichever guardrail fires first governs.

- **Green** — continue, checkpointing state at unit boundaries.
- **Yellow** (from about 70% of the compaction trigger, or the checkpoint alarm reached) — finish the current unit, start no large new phase without telling you, checkpoint state so compaction can arrive at any moment without losing decisions.
- **Red** (from about 85% of the compaction trigger) — reach a stable point, verify, write state, and stay in this conversation, managing compaction: prepared before it, re-anchored from disk after it. A fresh chat is proposed only when it would genuinely help, as explained below; the threshold alone never opens one.
- **Quota warning** (from about 85%) overrides green context. Quota can be red while context is green; that is exactly why they are separate meters. The response is never to cut scope, quality, subagents or review: Muse warns before starting if quota may not cover the work plus its required review, you decide whether to proceed, and the only lever is time — checkpoint state at a stable point, record the resume contract and expected returns, stop before exhaustion, and resume after the reset with the same scope and quality under that contract. See the review gate below.

Qualitative signals override numbers in both directions: a subject change, stale assumptions resurfacing or a polluted context can justify a fresh chat even in green, while a nearly finished unit justifies finishing it in yellow, and red in ordinary work justifies checkpointing and staying, not moving. Roles differ: a worker ends with its unit and needs no alarm, a reviewer gets only the gate pointers: specification, plan, state and diff, and the coordinator lives longest, so the coordinator alarm is the one that matters.

## Configuration

One local configuration, in plain words you can change by asking, inside the installed fragment. Each level states its form:

| Setting | Default | Form |
| --- | --- | --- |
| Reporting | on (on, quiet or off) | — |
| Checkpoint alarm | 200,000 | absolute tokens, provisional until measured runs set it |
| Yellow / red | 70% / 85% | percentage of the compaction trigger |
| Quota warning | 85% | percentage |
| Context-line language | your language | — |
| Resume default | announce-and-ask | policy: automatic-approved-run, announce-and-ask or manual, recorded per run |
| Watchdog | local check every 60 seconds (`watchdog_max_poll_seconds` ceiling 86400), max armed 7 days | check cadence and maximum armed time, absolute ceilings of 86400 seconds and 168 hours that configuration may only lower; armed and verified before the work opens, only while a chain is open, with a single scheduled wake as reserve and manual-declared waiting when neither arms |

Quiet mode reports only yellow, red and quota warnings. Turning reporting off never turns off state checkpointing during an approved run, because state is work product, not reporting. The resume default is announce-and-ask; automatic resumption is recorded per run only inside an approved run shape, and manual resumption is declared in the state. The defaults are provisional and must be validated on real runs before they are presented as settled; the alarm in particular follows a sibling method's region, with no measured basis yet for another value.

## Installing the convention, once

"Always on" means always on once installed: the convention is proposed once, during installation or synchronisation, and only your confirmation puts the fragment into your instance rules, where every chat then reads it. Declined, removed or never synchronised means it is not active. Muse shows exactly what will be added to your instance rules — the fragment in [agent-behaviour.md](agent-behaviour.md), nothing more — and applies it only if you confirm. Your choice, the configuration and the fragment's content hash are recorded in the local install register described in [installation.md](installation.md), so it is not proposed again unless the fragment itself changes; a change to this guide alone is documentation and does not reopen a declined choice. Declining is recorded too, and respected the same way.

## The context core in the long-work skills

The convention is the always-on layer and the context-handover skill is the full procedure, but selective install never loses the minimum: if you install a long-work skill on its own, without the convention and without context-handover, it still carries a short context core — the three meters, measurement and the one context line, checkpointing state, the resume contract and expected returns, staying by default with the decision test and the visibility protocol, the review gate that meter pressure never cuts, and the honest limits — with a pointer to context-handover for the detail. The designated long-work skills are quiet-autonomous-work, verify-codified-routine, repository-analysis and workflow-orchestration, plus context-handover itself: a skill is designated when its normal run is an open-ended work process across phases, sources or repositories, with decisions, approvals or a review gate the coordinator carries across boundaries, so context, quota, compaction and hand-over can bite mid-run. Bounded single-deliverable skills are not designated; the convention covers them, and every core line is paid on every invocation.

The core has one editable source, `shared/context-core.md`. In authoring, `build_skills.py --sync-cores` materialises generated copies byte-identical to that source between the markers in each designated skill, with a comment declaring the source and: do not edit this copy. Generation happens before packaging, so the minimum travels in a hand-copied folder, a single skill zip and another harness. The validator enforces only the enumerated provable properties: the source present once in the registry, inside its single source budget guard and matching its canonical hash, updated only consciously with a core change; exactly one marked generated copy in each designated skill, byte-identical to that source; a core marker anywhere else in the repository fails validation outside the designated surfaces and the baseline exceptions declared in the validator (the validator itself and the two test files that define and plant markers), so a marked block added to docs, a README, WORKFLOW.md, provenance, a Space template or an automation refuses; the procedure pointer present; every designated selective-install declaration enumerated in the validator present, with removal of any one refusing; and the catalog proposing context-handover alongside each designated skill other than context-handover itself as an enhancement, never a hard dependency. Weakening the source and regenerating everywhere fails on the hash. There is no semantic promise of absence anywhere: a reformatted copy elsewhere is a quotation or drift to correct in review. The core registry is generic, but the output quality core has not migrated to the registry yet; that is declared debt, not a second silent architecture: its own later change, migrated earlier if a second core appears first. The context core deliberately omits the detail that lives in the full procedure and the convention — baseline measurement in a fresh chat, reporting configuration, subagent launch and report discipline — and carries the review staffing only in short form; that is a declared boundary of the minimum, not a silent loss, and no clause is shortened to fit a budget guard. The core reinforces the convention; it does not replace it.

## State on disk, compaction, and when a fresh chat earns its place

The state file is the truth, the conversation is a cache. During planned work Muse checkpoints canonical state in a durable workspace location — never a temporary folder, and never a public repository when the state contains private material — at unit boundaries, decisions, concluded failed attempts and approvals, before pauses and subagent batches, and when a guardrail fires. Decisions and approvals are recorded before the work that depends on them starts, so a crash cannot leave an acted-on decision unrecorded.

Governed fields — run, unit states, approvals, resume contract, exact next step and open returns — live in structured `state.json` beside the narrative state, under a declared schema; the narrative carries why, decisions and chronicle, plus the generated summary block materialised from `state.json`, and divergence between block, narrative and structured state refuses validation. `state.json` and the `expected-returns.json` register beside the narrative state are mandatory, imposed by the validator with no flag; neither is optional. Before a pause or quota stop, Muse records the resume contract in the state: policy, approval scope, trigger, expected-returns register, watchdog state and claim. Automatic resumption only inside an approved run is the narrow exception; announce-and-ask is the general default, and manual resumption is declared in the state when no timer or prompt should restart work. Taking charge is an idempotent claim recorded before resumed work starts, so two wakes for the same checkpoint do not start the same work twice. The structured expected-returns register beside the state lists every chat report, subagent report, review verdict, scheduled run, external reply or approval still owed, with origin, destination, expected and expiry times, status, evidence and idempotency key. An expired return is reconciled, not assumed failed: Muse checks the origin, records what is known, and follows the recorded next action. One watchdog per run is armed and verified, in both its silent and wake branches, before the work chat opens or coordination waits; it wakes coordination on the worker's evidence file, written before the return message, at the recorded check time from the coded timing formula, or at expiry when a claimed return is still unreconciled, and taking charge is an exactly-once claim. A single scheduled wake is the declared reserve when the local check cannot arm, and manual-declared waiting, told to you first, is the honest fallback when neither arms: a declaration, not a protection, and the work opens under it only after you explicitly accept it. The watchdog disarms when the chain closes. There is no quota event, and missed executions are not recovered automatically: the next contact reconciles from state and register and declares the gap.

The default when context fills is to stay in this conversation and manage compaction well. Compaction solves volume: the harness summarises the long conversation and work continues in the same place, where you know where you are and where to reply. Its weakness is that a summary can drop a decision or keep the wrong emphasis, silently. The convention answers that weakness directly: state is checkpointed on disk before compaction can arrive, and after a compaction is detected — a summary appearing, or occupancy dropping between measurements — Muse records it, re-reads the state file and the governing rules before continuing, and declares what was recovered from disk and what rests only on the summary. The loss, if any, becomes declared and checkable instead of silent. The trigger itself is not Muse's to schedule: there is no compaction hook and compaction cannot be forced at a chosen moment, so preparation and recovery are the honest mechanism.

A fresh chat solves a different problem: pollution and independence. It restarts from the baseline plus pointers to state on disk, without stale assumptions or another topic's context. It also costs: the baseline and pointers are re-read against quota, continuity depends on the state file being complete, and your conversations fragment — more chats, similar titles, doubt about which continues which and where to reply. So a fresh chat opens only when at least one of these holds and the benefit outweighs those costs: fresh-eyes review at a unit boundary, where independence is the point; a substantial planned unit with verified state, inside a run shape you approved; demonstrated pollution, a subject change, or stale assumptions resurfacing; or real parallelism with independent boundaries. A numeric threshold alone never opens a chat, and small work never pays the baseline for isolation it does not need.

Chat titles carry the run structure at a glance: the title front-loads run sequence, unit and role, in the form <RUN><seq> <unit> <role> with the project in the suffix. In a multi-chat run the title is `<RUN><seq> <unit> <role> · <project>`: RUN a 2-4 letter run code whose legend the run state and first announcement declare, seq two digits assigned by the coordinator in creation order before opening, never reused, recorded in the state register with origin and return chat, gaps allowed; unit the plan unit or Coord; role from the closed vocabulary coord, implement, review, reverify, fix, analysis, with role language as user configuration (`role_language`, default English, so a local vocabulary such as implementa and analisi is a declared configuration, never a silent deviation); project short in the suffix; at most about 36 characters, distinguishing information front-loaded, no status in the title, parent and return carried by announcement, first message and state register, not the title. A single-topic chat keeps a human title with the topic front-loaded; progressive numbering is only for multi-chat runs with a state register. Renaming existing chats records the old-to-new mapping in the state register. The validator proves the exact naming paragraph is present; an added negation elsewhere is a declared residual for review, not a validator absence claim.

And never silently. Before a fresh chat opens, Muse writes in this chat why it opens, under what exact title, what happens there, where the operational return goes (the recorded origin), that outcome, class and next step come to coordination, what you must do — usually nothing — what happens to the chat afterwards, and what you will see if you open it mid-work, including the intermediate state of anything it cites. The first message you see in the new chat stands alone in your language, before any technical brief: which conversation it continues, for what purpose, where the state lives, that the result returns here, that you need do nothing there, and that the chat is deleted after the verdict is recorded. It never cites a document you cannot open there: either the labelled openable draft under review is present on that surface, or only the work state and where final delivery arrives are declared. Titles are distinguishable by unit and role. At the close, the report returns to this chat and the state is updated: an excursion with a return, not a relocation. If those messages cannot be written, the chat is not opened. Opening automatically happens only inside a run shape you approved in advance, at a verified unit boundary; otherwise Muse proposes and you approve. A hand-over order is never propagated down to running workers: only a context that lives longer than one unit hands over.

## One interface, decision package first

You talk to one chat for a run: its coordination chat. You do not
need the main chat for it. Worker chats are designed to be opened:
you can open one at any moment, so silent means only that no action is
needed from you there and nothing is cited there that you cannot open
there. Their operational return goes to the recorded origin chat,
and outcome, class and next step come to coordination; you are
only in coordination, which brings you the explanation,
the question or the decision in the one place.

Before an important step, an architecture change, or a unit
boundary with doubts or value choices, you get one preventive
decision package first: the analysis already done, options with
trade-offs, a recommendation, what each choice costs, and what it
forecloses.
After that, work proceeds autonomously inside the perimeter you
approved, without re-asking what the package settled.

In an interactive session, important questions and value choices
come to you. In an autonomous or non-interactive session, each
intermediate step gets its own deep dive, the decision is taken
and recorded with its reason in the narrative Decisions taken
table, with the governed fields in state.json updated, and you see
the summary at the gate or milestone; work never blocks waiting
for a report. Irreversible actions and anything outside the
approved perimeter always come to you, in both modes.

Background subagents work inside a unit; fresh chats exist only
where true independence at a boundary earns them. Review, reverify and analysis chats are deleted once the verdict is recorded, fix chats once the fix is applied and verified, state and register are updated and no open return references them;
the implementation chat goes at unit closure and coordination at run end. The essential evidence is in the state before any deletion, the list of deleted chats is recorded, and coordination deletes deletable chats at every gate and received return, before any gate is declared.

## Subagents

Subagents are launched early rather than late, because they inherit the coordinator context and a late launch re-reads a large context. Inheritance is how the harness declares the mechanism, and the launch offers no clean or reduced-context option: a brief can say to ignore the rest, but the context is still loaded and paid against quota. The capability test could not measure inheritance directly, because a subagent cannot self-measure; what it verified is report return and the missing meter. A clean context is a different mechanism: a fresh chat, which starts from the baseline alone plus the pointers it is given. Briefs are self-contained, parallelism is sequenced by quota state, and each returning report has a size budget, with detail written to a file and only conclusions returned, because the report enters the coordinator context. The closing summary names each subagent and browser task, its purpose, its duration and what returned. Where a fresh context is the point, pointers in a brief do not remove the inherited conversation: that takes a fresh chat, which starts from the baseline alone plus the pointers it is given.

## Review is a quality gate, never the cut

Context and quota pressure change how review is staffed and sequenced, never whether it happens. Cutting review to save context trades implementation quality for meter comfort, and the loss surfaces later, at merge or in use, where it costs more.

- A small planned unit at its boundary, or a task with complete pointers to specification, state and diff, gets one fresh reviewer; more when the risk asks for them. Small autonomous tasks follow the standard method unless declared risk asks for the gate: the fresh-review gate is anchored to a planned unit boundary or a fully pointed task, not to every small piece of work.
- A unit group or a whole development gets a code-review-and-quality review across correctness, readability, architecture, security and performance, plus an equivalence review against the source whenever work is generalised.
- Before a pull request merges, review is multi-level: fresh eyes, code-review-and-quality and adversarial review, whose findings count when reproduced. Substantive fixes earn another complete fresh round, then targeted verification.
- Fresh means a fresh chat with pointers to the specification, the state file and the diff, not a subagent inheriting the coordinator conversation. This does not replace the standard subagent mechanism: inside a unit, subagent checks, verifications and fix re-checks stay standard, because inherited context helps there and the report returns to the coordinator. The fresh chat implements the fresh-eyes definition — a reviewer without the author's context — at the unit boundary, where independence is the point. What the reviewer cannot see in the files is itself a finding: a decision living only in conversation gets flagged and recorded, not silently absorbed. With a long coordinator it is also the economical form: baseline plus pointers, not the whole conversation re-read.
- Under quota pressure, nothing is cut: not scope, not quality, not subagents, not review. Muse warns before starting if quota may not cover the work plus the required review — whose cost belongs in the preventive estimate as a non-optional line — and the decision to proceed is yours. If you proceed, work checkpoints state at a stable point and stops before exhaustion, resuming after the reset; reviews may sequence serially, which changes timing, not coverage. If the required review cannot run yet, the unit is not done, and that is declared plainly instead of closing on self-review.
- Self-review by the implementing chat is a pre-check that catches the obvious; it never substitutes for the fresh reviewer, and it is reported as what it is.

## Honest limits

- The convention is behavioural, not deterministic. It is the strongest general trigger the harness offers today — present in every chat without you invoking anything — but nothing enforces it mechanically.
- There is no compaction hook: no lifecycle event such as pre-compaction, post-compaction or tool-call is exposed to automations, so no hook can read a chat's context or reinject a note after compaction. The post-compaction defence above is what is available; parity with harnesses that expose such hooks is not claimed.
- Context readings are estimates. The meter reports its source as estimate, with no exact current-input count.
- A subagent cannot self-measure, as the capability test found, so per-subagent token counts are not reported.
- Fully automatic restart by threshold, without you, is deliberately not offered: it can cut a unit in two, lose a message, or loop, and it saves little when state is already on disk.
- The repository validator proves the enumerated closed perimeter: the fragment and the context-core source are unchanged (canonical hashes, updated only consciously with the text they protect), generated core copies are byte-identical to the one editable source, core markers appear nowhere else in the repository outside the designated surfaces and declared baseline exceptions, the designated selective-install declarations enumerated in the validator are present, any development run state present in the repository matches its schema, its generated summary block and its register, while a user's own run state is proved by the skill's state validator wherever it lives, one archive-safety perimeter decides at check and build including strict JSON, and no known cut-under-pressure formulation survives in the governed documents. Enumerated-surface presence is provable; there is no presence inventory claiming more, and absence of an added negation outside the hashed fragment and core source is not provable in general, which is why both are hashed rather than merely sampled for keywords. Surfaces outside the enumerated perimeter are declared normative residuals, covered by review and behavioural cases, not mechanically proved.
- There is no semantic promise of absence anywhere for the context core. A reformatted copy elsewhere is a quotation or drift to correct in review. The provable claim is one editable source, generated identical copies in the designated skills, one marker pair per designated skill, no core marker anywhere else in the repository outside the designated surfaces and declared baseline exceptions, pointer, enumerated selective-install declarations and catalog enhancement present.
- No meter can be added to the native chat interface from here; that is a feature request to the Muse team, not something simulated.
- There is no quota event: reset or purchased quota does not wake the agent by itself. A watchdog is armed and verified before anyone waits, only while a chain is open; it can go stale, wake falsely or miss its slot, missed executions are not recovered, and exhausted quota can keep a wake from becoming a useful turn beyond the coded repeat budget. The validator proves the watchdog grammar and register coherence — open returns with a disarmed watchdog refuse — never that the platform hook exists; arming verification and live behaviour are the evidence for that. Manual-declared waiting is a declaration, not a protection. A display surface remains deferred, and a hook can only watch what the agent writes, never a chat's context.


