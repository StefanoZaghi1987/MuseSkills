---
name: verify-codified-routine
description: Audit a codified routine, automation or implementation against the rules the user stated, across every source and stage. Analyse widely, propose before changing, always get the user's confirmation, then verify the real output end to end. Use when a rule-based system breaks or drifts, or before changing one whose rules the user stated.
---

# Verify Codified Routine

This method applies to automations, implementations and any system that follows rules the user codified: a queue ordering, a synchronisation, a selection logic, a build pipeline, a scheduled job.

## The rules are the contract

- Write down the rules exactly as the user set them before reading the implementation. Keep the order of the keys, such as source priority first and date second, because swapping them changes the result.
- Treat a status field such as in progress, pending or queued as bookkeeping, not as an ordering key, unless a rule says so. An unfinished item the user may not want to finish must not keep resurfacing first by default.
- Flag any precedence the implementation or a fix proposal adds beyond the rules as a decision for the user. Do not preserve a bug's implicit precedence inside the proposed fix.

## Analyse widely before proposing

- Measure context and quota before a wide audit and checkpoint the rules, findings and decisions on disk as they settle, under the context core at the end of this skill; a long audit must survive compaction without losing which rules were the contract.
- Check the whole logic across all sources, item types and stages when one part is reported broken, not only the reported one. A source that never reaches the output and a type that crowds out another type are findings of the same audit.
- Trace the pipeline stage by stage: fetching, classification, registration, ordering, cutting, presentation. Look for a cut or candidate limit applied before registration or ordering, which makes new items invisible instead of merely later.
- Check the quiet defaults. Unclassified items, missing dates, duplicates and stale backlog items each need an explicit outcome, and an expired or duplicate marking should stay reversible.
- Check declared totals against what is actually held. Reserves and overrun count in the total the user plans around, and each reserve needs a cap.
- Make partial failures visible per source in the result. A synchronisation that silently skips a failed source reads as success and hides the next missing item.
- Separate what is broken, what is latent and what already holds. The user needs all three to judge the proposal.

## Propose, then wait for confirmation

- Change nothing before the explanation and the proposals. Inspect read-only first.
- Present the analysis under the output quality core at the end of this skill, and under the full explain-clearly contract when that skill is installed.
- Separate the minimal fix from the robustness package, recommend one, and leave the choice to the user. Name any rule the proposal would bend.
- Ask questions when there are doubts only the user can settle. When the user cannot evaluate, investigate autonomously and indicate the cleanest, most correct and most general solution, with the evidence for it.
- Always get the user's confirmation before applying any change, even a small one. A general "keep going" does not approve a specific fix the user has not seen.

## Verify the fix end to end

- After an approved fix, regenerate the real output and check it against the rules with concrete items: the newest items are present, the ordering sample follows the stated keys, registries and history survive.
- Report the per-source outcome and what remains untested. Leave the result unconfirmed until the user confirms it in real use.
- Re-run the audit after the next real synchronisation rather than only on the regenerated output. Ordering faults often appear only when a genuinely new item arrives.
- Keep a small dated sample of expected behaviour beside the rules. Comparing one real output against it catches silent drift faster than rereading the code.

## Consent hierarchy

Confirmation before change is the default. Work the user pre-authorised in a quiet-autonomous-work block, including urgent reversible rollback, proceeds inside that authorisation and is reported in the closing summary. Anything outside it waits for confirmation.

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
