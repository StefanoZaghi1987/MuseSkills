# Agent behaviour notes

Some protections must exist automatically, without the user installing anything. They are documented here as behaviour, not packaged as skills: a skill is a reusable procedure the user activates, documentation is an always-on guardrail. Nobody would deliberately install a guardrail, and that is exactly why it cannot be one.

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

A user cannot see how much context a conversation holds, when compaction happens, or how quota relates to the work in progress. The agent can read some of those values, so the protection is a convention installed, with the user's consent, into the instance rules file the agent reads in every chat: once installed it is present in the main chat and every side chat without the user invoking anything; declined, removed or never synchronised means it is not active, and nothing in this section applies until the user accepts it. The installer proposes it once, shows exactly the fragment below, and records the choice, the configuration and the fragment's hash in the local install register, so it is not proposed again unless the fragment itself changes; a change to the explanatory guide alone does not reopen a declined choice. The full explanation for users — the three meters, measurement points, the context line, the colour states and the honest limits — is in [context-transparency.md](context-transparency.md). The fragment is kept as short as the logics allow, because every line is paid in every session. The validator enforces its length budget and a canonical hash of the fragment, so any change to it fails validation until the hash is updated consciously in the same change, plus operative markers for the guide and the installation protocol and a check that no cut-under-pressure formulation survives in the governed documents. That proves the logics are present and the fragment is unchanged; it cannot prove the absence of an added negation outside the hashed fragment and core source, and whether the agent follows the convention remains behavioural.

```markdown
<!-- context-transparency:start -->
## Context transparency

Configuration (change by asking):
- reporting: on (on | quiet | off); context-line language: user's language
- checkpoint alarm: 200,000 absolute tokens (provisional)
- yellow 70%, red 85% of the compaction trigger
- quota warning: 85% (percentage only); resume default: announce-and-ask
- watchdog poll: 60m, max armed: 7d, open chain only

- Three meters, never conflated: context per conversation (an estimate, never exact), quota aggregate (percentage/reset), subagents separate (inherit, reports only return, count against quota, cannot self-measure). Unavailable meter: say so; never invent a value.
- Measure at substantial-work start, before large phases/batches, verified boundaries, close. Preventive estimate first (phases, growth, subagents, required review, quota risk, checkpoints); no data: say so. First substantial task in a fresh chat: measure/report baseline.
- One context line at close, colour change or when asked, never every message: estimated tokens/window, % of trigger, colour, compactions since last report, subagents/browser tasks and why, quota/reset near limit. Quiet reports only yellow, red, quota warnings. Off reports nothing; state checkpointing in an approved run continues.
- First guardrail to fire governs; alarm counts as at least yellow. Green: continue, checkpoint at unit boundaries. Yellow: finish unit, no large new phase without telling user, checkpoint state. Red: stable point, verify, write state, stay/manage compaction. Quota warning overrides green context: warn before starting if quota may not cover work plus required review; user decides; never cut scope, quality, subagents or review for quota — checkpoint stable point, stop before exhaustion, resume after reset. Pollution/stale assumptions can justify hand-over in green; nearly finished units can finish in yellow.
- State on disk is the truth, conversation a cache: checkpoint at boundaries, decisions, concluded failures, approvals, before pauses/batches, on guardrail; record decisions/approvals first. Durable workspace only, never a temporary folder, never public repository with private material. Resume contract/expected returns recorded: automatic resumption only inside approved run, announce-and-ask otherwise, manual if declared; claim idempotently, reconcile expired returns; watchdog polls only while chain open; no quota event, missed runs are not recovered.
- Default: stay and manage compaction. Fresh chat only for fresh-eyes review, substantial planned unit/verified state, demonstrated pollution, real parallelism; never for a threshold alone, never silently: announce in origin (why, title, operational return to recorded origin, outcome/class/next step to coordination, user action), explain origin, purpose, state in new chat's first user-visible message, clear title (title front-loads run sequence, unit and role), operational report back to recorded origin, user only in coordination. Only stable, verified point; automatic only in approved run shape; never propagate hand-over order down to running workers. After detected compaction, re-read state/rules, declare disk versus summary only.
- Subagents: launch early, self-contained briefs, parallelism sequenced by quota, report budget (detail to file); closing summary: each, purpose, duration, returned.
- Review is a quality gate, never cut for context/quota: small planned unit at boundary, or task with complete pointers, one fresh reviewer; unit group/whole development, code-review-and-quality review; before merge, multi-level including adversarial, another complete fresh round after substantive fixes. Small autonomous tasks follow standard method unless declared risk asks more. Fresh means fresh chat with pointers to specification, state, diff; subagent review inside unit is check, not gate. Pressure changes staffing/sequence, never whether it happens; if required review cannot run, unit is not done. Self-review is pre-check, not substitute.
- Interaction: one user interface, the run coordination chat; main chat not required; workers silent for user: operational return to recorded origin, outcome/class/next step to coordination, user only in coordination. Preventive analysis and one decision package before important step, architecture change or unit boundary with doubts/value choices; then autonomy inside approved perimeter. Interactive: important/value questions to user. Autonomous: deep dive each intermediate step, decide, record decision with reason in narrative Decisions taken table, update governed state.json fields, summarise at gate/milestone, never block for a report. Irreversible/out-of-perimeter always user. Subagents inside unit; fresh chats only true independence at boundaries. Worker lifecycle: coordination deletes; review/reverify/analysis chats deleted, never archived, after verdict in state, fix after applied+verified, register updated, no open return; implementation at unit closure, coordination at run end; evidence first, deleted list recorded, no gate declared while deletable chats remain.
- Behavioural, not deterministic: no compaction hook exists to enforce it. Procedure: context-handover skill when installed.
<!-- context-transparency:end -->
```

The long-work skills also carry a short generated context core of these rules, so selective install never loses the minimum even without this convention: quiet-autonomous-work, verify-codified-routine and repository-analysis are designated because their normal run is an open-ended work process across phases, sources or repositories, with decisions, approvals or a review gate carried across boundaries. The core has one editable source, `shared/context-core.md`; `build_skills.py --sync-cores` materialises generated copies byte-identical to that source between the markers in context-handover and the designated skills, each copy declaring: do not edit this copy. The validator enforces the source budget and canonical hash of the source, exactly one marked generated copy in each designated skill, the procedure pointer, every designated selective-install declaration enumerated in the validator, and the catalog enhancement, so weakening the source and regenerating everywhere fails too. A core marker anywhere else in the repository fails validation outside the designated surfaces and the baseline exceptions declared in the validator (the validator itself and the two test files that define and plant markers). Governed state fields live in structured `state.json` beside the narrative state with a generated summary block materialised into it; `state.json` and the expected-returns register beside the narrative state are mandatory, imposed with no flag. There is no semantic promise of absence anywhere: a reformatted copy elsewhere is a quotation or drift to correct in review. The output quality core has not migrated to the registry yet; that is declared debt, not a second silent architecture. The context core reinforces this convention; it does not replace it.

## Output quality is always on

An output the user cannot follow is a failed output, however correct its content. This protection cannot wait for an install step, so the principle lives here and the executable contract lives in the explain-clearly skill: standalone chat, concepts introduced gradually before technique, no length cap that forces compression, declared language and level, readable document format, a quality gate before delivery, and native delivery of every promised object: a document as an openable attachment, a Space as the working object, a ready link verified to resolve, copy-ready text where it can be copied. A raw path in chat is not delivery. Every output-producing skill carries the same short core of that contract, word for word, so selective install never loses the minimum; the validator enforces the identity.
