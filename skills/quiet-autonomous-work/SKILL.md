---
name: quiet-autonomous-work
description: Run background or download-heavy work with the fewest interruptions. Analyse first what the work needs, then ask every question and approval up front in one block, do the essential work first, and close with a summary of what was done and decided autonomously. Use for long or background work that may need approvals, downloads or user decisions; not for short interactive tasks.
---

# Quiet Autonomous Work

The goal is simple: the user answers once, at the start, and then the work runs without interrupting them again.

## Analyse first, ask once

- Measure context and quota and give the preventive estimate the context core at the end of this skill requires, required review included, before the work starts; checkpoint state at boundaries and close with the context line. Quiet means few interruptions, not invisible meters.
- Before the first command runs, inventory everything the work is likely to need: downloads, installs, new hosts, approvals, and every question only the user can answer. Do the initial analysis first, because at the start you may not yet know what to ask.
- Then ask all questions and request all approvals up front, in one block, grouped so one answer covers as much as possible. After that, work independently from the user. A question that appears mid-work is possible, but it is the exception, and it means the initial analysis missed something.
- Separate what the result requires from optional candidates that only widen a comparison. Treat each optional candidate that adds a new host, a new install or a new decision as droppable, and decide that before starting rather than mid-run.
- Reuse models, tools and hosts that are already installed or already approved before reaching for a new one. Group the remaining downloads by host so one approval covers as much as possible.
- Warn the user once, in the opening acknowledgement, when essential steps will still raise approval prompts. Say how many to expect and what each is for, so none arrives as a surprise.
- Put the constraint in the brief when delegating to a subagent or background task. Name the installed tools, the already-approved hosts and the essential new ones, forbid any others, and require skipped optional items to be reported back.

## Essential first

- Run the essential set first, in an order that leaves a usable result if nothing else is approved. Optional work comes after, and only inside the approvals already given.
- Prefer an installed tool that is slightly weaker over a new download when the difference does not change the decision the work supports.
- Shrink the candidate set at planning time when the user is choosing the work anyway. A choice made once in the plan costs no prompt later.

## When the user says to work autonomously

- Act before explaining. Instruct any running work to stop generating new approval prompts and to finish with what is already downloaded and approved, skipping optional steps that would need a fresh approval.
- Reply once, briefly, with what you stopped and what will happen next. Do not explain the approval interface again, do not ask the user to hunt for an always-allow button, and do not answer an autonomy request with a generic refusal.
- State the one real limit plainly and only once when it applies. Approval given in chat is not a system approval, so you cannot press the card for the user, and work that needs a genuinely new approval either waits or is skipped.
- Leave a prompt that is already pending alone unless the step behind it is essential. Tell the user they can ignore it when the work no longer needs it.

## Close with a summary

- End every autonomous run with a short summary: what was done, what result it produced, and what remains open.
- Name every decision taken autonomously that the user might want to revisit, and every optional model, tool or candidate skipped to stay quiet, with what that narrows. A benchmark that dropped candidates is a smaller benchmark, not the one that was planned.
- Report which approvals were actually needed and whether any are still pending. Claim zero further prompts only when the running work has confirmed it will generate none.

## Learning from corrections

When the user corrects an output, a rule or a preference, codify the lesson in local configuration with their confirmation when inferred, apply it next time, and show it applied. Codified logics are the user's: private, shareable, or the seed of an independent fork.

<!-- context-core:start -->
<!-- Generated from shared/context-core.md by build_skills.py --sync-cores. Do not edit this copy; edit the source and regenerate. -->
## Context core

Minimum alone or with context-handover/convention; installed context-handover governs in full.

- Three meters, never conflated: context per conversation (tokens, window, trigger distance); quota aggregate (percentage, reset); subagents separate, inherit coordinator, reports only return, count against quota. Estimates are never exact; unavailable meter declared, never invented; subagent cannot self-measure unless harness exposes a count.
- Measure at substantial-work start, before large phases/batches, at verified boundaries and close. One context line at close, colour change or request: tokens/window, percentage of trigger, colour, compactions since last report, subagents/browser tasks/purpose, quota/reset near limit. Before substantial work, preventive estimate with required review as a non-optional line; no data, say so. Provisional configurable guardrails, first governs: alarm near 200,000 absolute tokens, yellow about 70% of trigger, red/quota warning about 85%. Yellow finishes unit, no large new phase without telling user, checkpoints; red stable point, verify, write state, stay.
- Checkpoint canonical state in a durable location, never a temporary folder, at boundaries/yellow; record decisions, approvals, concluded failures before dependent work. State on disk is the truth, conversation a cache. After detected compaction, re-read state/rules; declare disk-recovered against summary-only. Resume contract/expected returns recorded: automatic only inside approved run; otherwise announce-and-ask default or declared manual; claim idempotently; reconcile expired returns; polling watchdog only while chain open.
- Default: stay and manage compaction. Fresh chat only by decision test — fresh-eyes review, substantial planned unit/verified state/approved run, demonstrated pollution/subject change, real parallelism — never threshold alone, never silently. Visibility protocol: announce in origin why, title, what happens, operational return to recorded origin with outcome/class/next step to coordination, user action; new chat's first user-visible message names origin, purpose, state, return; clear title (title front-loads run sequence, unit and role); operational report to recorded origin, user only in coordination, state updated; if messages cannot be written, do not open; never propagate hand-over down to workers.
- Review is a quality gate, never cut for context/quota; pressure changes staffing/sequence, never whether it happens. Warn if quota may not cover work plus required review; user decides. Never cut scope, quality, subagents or review: checkpoint stable point, stop before exhaustion, resume after reset. Required review not run means unit is not done; self-review pre-check, not substitute; fresh means fresh chat with pointers, subagent inherits coordinator, not fresh eyes. Staffing by size: small unit one fresh reviewer, group code-review-and-quality, pre-merge multi-level including adversarial.
- Interaction: one user interface, the run coordination chat; main chat not required; workers silent for user: operational return to recorded origin, outcome/class/next step to coordination, user only in coordination. Preventive analysis and one decision package before important step, architecture change or unit boundary with doubts/value choices; then autonomy inside approved perimeter. Interactive: important/value questions to user. Autonomous: deep dive each intermediate step, decide, record decision with reason in narrative Decisions taken table, update governed state.json fields, summarise at gate/milestone, never block for a report. Irreversible/out-of-perimeter always user. Subagents inside unit; fresh chats only true independence at boundaries. Worker lifecycle: review/analysis chats deleted after verdict recorded, state/register updated, no open return referencing them; implementation/coordination at unit closure; evidence in state first, deleted list recorded, cleanup only after gate closed.
- Honest limits: convention behavioural, not deterministic, inactive uninstalled/declined/removed/never synchronised; no compaction hook exists; compaction cannot be forced/scheduled; no native meter simulated. Detail: context-handover skill.
<!-- context-core:end -->

<!-- output-core:start -->
## Output quality core

Every output delivered under this contract follows this core, whether or not the explain-clearly skill is installed; when it is installed, its full output contract governs and this core is the minimum it guarantees.

- Standalone: the chat message is understandable on its own, without opening any attached document; introduce every concept before using it, logics and ideas before technique, one concrete example per abstract idea, verdict and decisions last.
- Length serves understanding: no cap on themes, sentences or length forces compression; when material is rich, structure it by theme and write more, never denser.
- Precedence: an explicit user request for a different shape, length or language for one output wins over this core. A skill's own short delivery form is the chosen brevity for its context and adds structure inside this core; it never removes concept introduction, term definitions or standalone comprehension when the output explains or decides.
- Language: explicit request first, then local configuration, then the conversation language; ask only when genuinely ambiguous; B2 English, clear correct Italian, plain native wording in any language, with a final pass against calques, distorted terms and inconsistent terminology.
- Documents: one unwrapped line per paragraph, one top-level heading, at most three heading levels, a map of sections and reading paths above 300 lines, appendices as separate linked files, readable on a phone.
- Visuals: the smallest representation that makes the point evident — table, tree, flowchart, Mermaid diagram, pseudocode, or HTML where the surface supports it — beside the text it supports, never instead of the explanation.
- Delivery: every object promised to the user arrives in the native, openable form of its surface, checked before sending — a document or file as a native attachment on its own line, after verifying the file exists; a Space or page as the working Space or page object itself; a ready link verified to resolve; copy-ready text in the message or in its copy control. A raw workspace path, a bare file name or an inline link to a raw path is not delivery: delivery is complete only when the user can open the object, and download it where that makes sense, from the message or surface that promises it.
- Self-check before delivery: standalone chat, concepts before technique, terms defined at first use, examples present, language and format as above, and every promised object in its native delivery form; rewrite what fails instead of sending it.
<!-- output-core:end -->

Style calibration: where this tool writes or presents, the user teaches tone, structure and length by examples and corrections; codify them locally and apply them next time.
