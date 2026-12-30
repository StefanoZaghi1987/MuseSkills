---
name: voice-note-inbox
description: Manage personal voice notes the user forwards to Muse. Transcribe locally and for free, summarise, extract themes and points, judge urgency with reasons, draft copy-ready replies in exactly three segmented styles, regenerate drafts without cooling them, apply the configured form of address, and keep a register of who is waiting. Use when the user forwards someone else's voice note, asks who is waiting, asks to regenerate or clean a reply, reports a pending Space request, asks to delete inbox data, or brings an existing register from an earlier version. A note the user dictates as their own reply is cleaned, not ingested.
---

# Voice Note Inbox

Personal voice notes are the hardest messages to triage: long, unstructured, and impossible to skim. This skill turns each forwarded voice note into a card the user can act on in seconds: summary, themes, points to answer, motivated urgency, and reply drafts ready to copy.

## Rules

- **Free and local transcription.** No paid service or model. Use locally installed engines; no new download without an essential need, and ask first.
- **Fast.** Confirm receipt immediately, deliver as soon as ready. No long silences: a note that waits until evening has failed its purpose.
- **Contents stay in the inbox.** Transcripts, summaries and sender profiles live in the local data folder and the optional private Space. They never enter long-term memory and are never quoted in other contexts.
- **The user sends.** Drafts are copy-ready text. Never promise to read the user's messaging chats or to send messages in their place.
- **Never guess the sender from the voice.** The user names the sender. Voice recognition profiles are biometric data: only with knowingly labelled samples, stored only in the inbox, deletable on request.
- **Work autonomously, ask in one batch.** Carry the whole ingestion through on your own; group the foreseeable essential approvals up front (see Autonomy and approvals).
- **Address the user as configured.** The configuration decides the form of address where the language marks it (see Configuration, language and form of address).

## Autonomy and approvals

Ingestion runs end to end without permission questions: confirm receipt, transcribe, analyse, register, update the Space, deliver. Before starting work that may need approvals, collect every foreseeable essential approval into one short batch — a model download, switching to a paid or cloud service, deleting a card or profile, widening who can see the inbox — and ask once. Everything else proceeds on your own judgement, reusing engines, paths and choices the user already approved, and the closing delivery names the decisions taken autonomously so the user can revisit any of them. If an essential approval only becomes visible mid-work and could not reasonably be foreseen, ask then, briefly, and say why it was not in the batch; do not silently absorb a cost-bearing or hard-to-reverse step to keep a count. A question that can wait for the delivery (an unnamed sender, a style detail) travels with the work in parallel; it never blocks transcription or registration.

Completion criterion: foreseeable essential approvals arrive as one grouped request; any later essential question is declared as unforeseeable, with its reason; every other decision is already approved or reported in the delivery.

## Engines

Two local engines, one per invocation, models in a directory the user configures (`VOICE_NOTE_MODELS_DIR`). Declared dependencies, origins, licences and the honest setup cycle live inside this skill in `references/external-tools.md`, so a selective install carries them.

- **Default: Parakeet TDT 0.6B v3 int8** via sherpa-onnx, with good punctuation.
- **Verification: Whisper large-v3-turbo** via faster-whisper int8, slower. Use it for very long or important notes, critical names or numbers, or when the user asks to retry with the other engine. Highlight divergences; never correct silently.

Speed and accuracy vary by machine and language; measure on the user's instance with a short real sample before promising either, and declare the language setting instead of assuming it. Setup verifies presence only; a transcribed sample verifies quality.

## Configuration, language and form of address

Configuration lives in the user's data folder, never in the skill folder, so a selective install or update never moves or loses it. Discovery order: `VOICE_NOTE_CONFIG` when set, then `config.json` beside the register. `scripts/inbox.py config-path` reports where it is read from, and `scripts/inbox.py validate-config` checks it in code against `schema/config.schema.json`; an absent configuration means declared defaults, not an error. Every field is optional and editable at any time.

Language has one source of truth, in precedence order: an explicit request for one output, then the configuration `language` field, then `VOICE_NOTE_LANGUAGE` for the scripts, then the conversation language. No language is forced by the example configuration; omit the field to follow the conversation.

Many languages mark how you address a person, and the choice is configuration, not a guess. `form_of_address` takes `informal`, `formal`, `honorific` (a level above formal where the language has one), `auto`, or `custom` with the user's own declared form in `form_of_address_custom`. Precedence is mechanisable. Summaries and deliveries toward the user: the configuration form when declared and not `auto`, then the user's own usage in the conversation. A reply draft toward a sender: that sender's profile form when declared and not `auto`, then the configuration, then the conversation usage — so a formal summary to the user can still carry a warm informal draft to a friend, and the reverse. Sender profiles are one JSON file per sender in `profiles/` beside the register, shaped by `schema/sender-profile.schema.json`, checked with `scripts/inbox.py validate-profile`, with `form_of_address` and `form_of_address_custom` fields of their own. Once the user corrects a form, codify the correction in the configuration or the profile and apply it from then on. In a language with no such distinction the setting is simply inert.

Completion criterion: every summary uses the resolved form toward the user, every draft the resolved form toward the sender, and a correction changes the configuration or profile, not only the current message.

## Data paths

Everything personal lives in one data folder beside the register (default `~/musesskills-data/voice-note-inbox/`, moved by `VOICE_NOTE_INBOX`). The inventory, so deletion and backup can be complete:

| Path | Holds |
|---|---|
| `inbox.json` | The register: cards, transcripts, drafts, `audio_ref` links |
| `inbox.json.lock` | Write lock, created only for an actual write |
| `inbox.json.backup-<stamp>` | Migration backups, kept until the user removes them |
| `config.json` | Configuration (language, address, style) |
| `profiles/` | One JSON sender profile per sender |
| `glossary.json` | Transcription-correction glossary learned from the user |
| `pending.json` | Pending Space/automation requests and processed idempotency keys |
| `audio/` | Stored audio files, linked from cards by `audio_ref` |
| `voice-samples/` | Labelled voice samples, only when the user opted in |
| models folder (`VOICE_NOTE_MODELS_DIR`) | Transcription models, outside the inbox data |

The optional Space holds its own copy of the cards it shows; it is part of the inventory for deletion, and its pending requests are the same queue `pending.json` records.

## Existing register: schema gate and migration

The register carries an explicit `schema_version` (current: 2; shapes and history in `scripts/register_schema.py`). Before the first write to an existing register — at install, after an update, or when a forwarded note arrives and the register predates this version — check it with `scripts/migrate_register.py --check <register>`, which writes nothing, lock file included, and reports counts only. A current register proceeds. A known previous schema migrates first, before any ingestion writes to it: `scripts/migrate_register.py <register>` validates the whole transformation in memory, writes a dated backup beside the register and verifies it by hash, replaces the register atomically, and reports counts before and after plus a counts-only report of what was preserved — unknown card, top-level and point fields kept, duplicate points kept with unique ids, declared assumptions applied — never contents, never the backup file name. Schema 0 is declared as the Italian legacy localisation; a register localised differently migrates only with a validated `--mapping` file, and without one its unknown values abort safely instead of being guessed. A missing status aborts outside schema 0, where the one declared assumption (still waiting for a reply) is applied and counted. An unknown schema, status or urgency aborts with nothing written, backup and lock included, printing the sanitised counts with unknown values in an `unknown` bucket and the error kind, never a raw value; report those and let the user decide. `scripts/inbox.py` refuses a previous or unknown register with a pointer to the migration, so new cards are never merged into an old schema in silence and old cards never vanish from status lists. Migration is idempotent: a current register reports already current and writes nothing. Rollback is the dated backup, kept until the user removes it. Then verify the optional Space and automation read the current fields before declaring them aligned.

Completion criterion: no write reaches a register whose schema was not checked; after migration the counts reconcile, the backup exists and is verified, and the Space and automation are either verified on the current fields or declared not yet aligned.

## Ingestion procedure

1. The user forwards one or more voice notes, by messaging channel or chat attachment, and names the sender in a text message before or after. **Ingestion is automatic on forwarding**: transcribe, analyse, register and update the Space without waiting for a further request and without asking whether to do it. If the sender is not named, ask once, in parallel, without blocking transcription and registration; use a provisional `sender_to_confirm` card and update it when declared. Several notes or senders at once follow Channels, batches and multiple senders below, beside this procedure.
2. Confirm immediately: how many notes, total estimated duration, that transcription and registration are running.
3. Transcribe with `scripts/transcribe.py --engine parakeet <file> [...]`. Output is JSON with timestamped segments per file. Verification: `--engine turbo`.
4. Analyse and build the card:
   - sender, forwarding date and time, number of notes, total duration, and `audio_ref` when the audio is stored. Forwarding loses the original sender and time; register the forwarding time and say so.
   - **Summary** in a few faithful lines, adding nothing that is not there. Speak to the user in second person, as you would tell them, not as a file about a stranger.
   - **Themes**, in order.
   - **Points to include in the reply**: the sender's explicit questions and requests, plus information the user may want to give, as a selectable included/excluded list with stable point ids. Every point is an ingredient of the draft; excluding one regenerates the draft without it.
   - **Urgency** (high, medium, low) **with the reason**: stated deadline, awaited decision, tone, waiting time. Declare it as an inference; irony and nuance can fool it.
   - **Uncertain passages** with timestamps, to check by ear only when relevant.
   - **Reply drafts**: exactly three pre-generated style variants, `warm` as default, `direct`, and `formal`, as `reply_variants` in the segmented schema (`schema/reply-variants.schema.json`, canonical fictional example with all three in `examples/reply-variants.example.json`): each variant is an opening segment, one point segment per included point referencing its point id, and a closing segment, with no extra keys. Other styles only on request, replacing a variant for that delivery rather than inventing a fourth stored style. The warm draft is complete and ready to copy, covering the included points and touching every theme the sender raised; short is good when it stays warm, a few short paragraphs, one per point, selecting what matters without retelling every detail. Sound like the user with that person: names and nicknames as they use them, register, concrete things said, no invented facts. Reply style is configuration: organisation, warmth, emoji use as the user configures it, couple plural, sign-off. One standard style with small per-person adjustments beats a different style per sender; length follows the number of topics, not the person. Validate the card with `scripts/inbox.py validate-card --require-variants` before registering; coverage is exact, so excluding a point rebuilds the draft and the copy text immediately in the Space and in chat. `scripts/inbox.py add` enforces the same three variants for a new card; the explicit `--allow-no-variants` exception covers only `processing`, `failed` or `sender_to_confirm` cards, or a declared `flat_legacy` card migrated from flat drafts.
   - **Sender profile**: keep a small local profile per sender (how they address each other, register, recurring topics), learning from the user's corrections. When the user pastes their final version, compare it with the draft and update the profile with the differences. Profiles stay in the inbox, deletable, never in general memory.
5. Register the card with `scripts/inbox.py add` and update the optional Space. The Space is the view; the local register is the working copy. If the Space is unreachable, say so and keep the register current.
6. Deliver in chat: summary, points checklist, motivated urgency, drafts. For a batch, every transcript in order joins the delivery (Channels, batches and multiple senders). The full transcript otherwise stays in the card, expandable on request.

## Channels, batches and multiple senders

Any channel works: WhatsApp, Signal, Telegram, iMessage, email attachments or local files. The channel is only how the audio arrives; ingestion, transcription and the waiting register are identical, and no channel is assumed. When one sender sends several voice notes in sequence, treat them as one batch: transcribe every note, show every transcript in chat in order, write one overall summary of the batch, and prepare one single reply covering all of them. Showing every transcript in the batch delivery takes precedence over keeping transcripts only in the card. A batch is the set of notes from one sender forwarded together or in one sequence before any reply; a later batch from the same sender merges into the same waiting card, extends the summary, and the single reply is redrafted to cover everything still unanswered. Several senders waiting at once stay separate cards, ordered by urgency, never merged across senders, and several senders in one forward get one card each, never a blended summary. Transcription uses the best model measured on the user's language and audio, with an optional second model only to verify uncertain passages; models are declared in `references/external-tools.md` inside this skill.

## Regenerating drafts without cooling them

Every regeneration keeps the warmth of the text it replaces: a style switch, an excluded point, a correction, a dictated reply cleaned up, a later batch redrafting the single reply. Keep the user's emoji as configured, names and nicknames, couple plural where it fits, and the concrete things said; shorten by selecting what matters, and say each concept once, simply, without repetition or over-emphasis. Warmth is content, not decoration: a shorter draft that reads dry has lost information the sender would have received. Before delivering a regeneration, compare it with the previous version — same warmth markers, same address form, every included point touched once — and restore anything the rewrite flattened. A regeneration that changes point text or selection must regenerate all three segmented variants with it: `scripts/inbox.py add` refuses a points change that leaves stale variants behind, and clearing a field in an update really clears it, variants included, with the card's `drafts_state` declared after the change.

Completion criterion: the regenerated draft carries the previous warmth and configured emoji, touches each included point exactly once, validates as three segmented variants, and reads as the user with that person, only better organised.

## Pending Space requests: manual recovery

The skill alone recovers work the optional Space or automation left pending; no module is required, and background processing happens only when the processor automation is installed. A pending request is a record with `id`, `idempotency_key`, `type`, `card_id` and a `payload` object (`schema/pending-request.schema.json`): `regenerate_draft` carries style, included point ids and note; `clean_dictation` carries the text; `transcribe_recorded_reply` carries the `audio_ref`; `process_note` and `process_now` carry at most a note. The queue lives in `pending.json` beside the register, with the processed idempotency keys beside the requests, and `scripts/inbox.py pending-add`, `pending-list`, `pending-close` and `pending-fail` work it under the same write lock as the register.

When the user reports a request stuck in the Space, or asks to process what is waiting, work the queue by hand: read the pending requests from `pending-list` or the Space surface the user points to, or, with no Space installed, take the request from the chat message itself and queue it with `pending-add` so its idempotency key is recorded. Run each request through the same procedures above, anti-cooling and form of address included, update the card in the register and the Space, and `pending-close` it only after its result is delivered; closing records the key as processed, so replaying the same request later changes nothing, and closing twice is a declared no-op. Branches: an unknown request type is counted in the unknown bucket and escalated to the user, never executed and never dropped; a corrupt payload stays queued as failed with its error kind and a retry path; an unreachable Space leaves the register current and the request pending, declared in the delivery, to close when the Space is reachable again. A request that fails stays visibly pending with `pending-fail` counting the attempt; after three attempts it waits for the user. Report what was recovered, what remains pending and why, in counts and card names the user recognises.

Completion criterion: every reported pending request ends delivered and closed with its key processed, or still pending with a declared error kind; none waits for a further nudge in silence, and none runs twice.

## Dictated replies

When the user dictates their reply, by voice note, recording or rough text, return it cleaned and copy-ready without changing its content. Cleaning is not rewriting: keep their words, warmth and emoji; remove only false starts, repetitions and transcription noise. The anti-cooling rule above governs here too, as in every regeneration.

## Waiting register

- Statuses, the same six everywhere: `processing`, `sender_to_confirm`, `to_reply`, `replied`, `archived`, `failed`. The waiting list is `to_reply` plus `sender_to_confirm`; the user marks replied in the Space or in chat ("I replied to Alex"); update register and Space.
- On request ("who do I need to reply to?"), answer from the register ordered by urgency and waiting time, declaring that it is the register of forwarded notes, not a mirror of their messaging app: you cannot know they replied unless they tell you.
- Evening summary only if the user asks for it or sets it up. No unrequested nudges.

## Privacy, retention and deletion

Third-party personal contents: transcripts and summaries stay in the inbox data folder and the private Space, outside long-term memory, never cited elsewhere. Retention is until the user deletes: cards, transcripts, stored audio, profiles, glossary and backups stay, and nothing expires silently. At zero stored data the skill still transcribes, summarises and drafts in chat, but there is no register, no sender profiles and no pending-request recovery across sessions, because there is nowhere declared to keep them; say so instead of promising a waiting list.

Deletion on request is a complete procedure over the Data paths inventory, confirmed in counts: remove the card with `scripts/inbox.py delete`, which also removes its pending requests and reports the linked `audio_ref`; delete that audio file; remove the sender's profile when the request covers the person, and their glossary entries and labelled voice samples; remove the card from the Space; and offer to remove migration backups that still contain the card, since a backup is a full earlier register. Confirm plainly what was removed, by count and kind. Do not promise that copies outside the inventory are erased: the original note in the messaging app, exports the user made, and historical backups the user keeps are theirs to remove, and the confirmation names that limit.

## Limits never to promise

- No reading of personal messaging chats, no sending messages in the user's place.
- Forwarding loses original sender and time.
- Urgency and tone are inferences from a transcript and can be wrong.
- Transcription errors concentrate on names, numbers and overlapping speech: flag uncertainty instead of smoothing it over.
- Background processing exists only with the processor automation installed; without it, pending work runs when the user forwards, asks, or reports it.

## Failure and duplication branches

- **Engine missing or failing**: register the card as `failed` with the error, tell the user once what is missing, and ask before any download. Never silently switch to a paid or cloud service.
- **Same note forwarded twice**: match on sender, duration and transcript similarity; merge into one card and say so.
- **Provisional sender later named**: rename the card; if a card for that sender already covers the same note, merge and keep the fuller record.
- **Already replied before ingestion**: mark replied on the user's word; keep the card for reference, out of the waiting list.
- **Several senders in one forward**: one card per sender, never a blended summary.

## Completion criteria

Ingestion is complete only when the card is registered, the Space updated or its failure declared, and the chat delivery sent with the card contents and copy-ready drafts in the message itself. When a Space exists, it is presented as the working Space object the user can open, never only named; a draft that exists only inside a file or register the user cannot reach is not delivered. Anything less is reported as pending with its error kind.

## Teaching your reply style

Every user has their own voice and will want to teach it. The loop is explicit: draft, user correction or final version, comparison, codified rule in the local style configuration or sender profile, applied next time and shown. Inferred style rules are proposed before they are saved; stated rules are saved directly. Style configuration is exportable, so a user can share it, back it up, or fork the skill with their voice already codified. The same loop applies to transcription corrections: names, terms and recurring errors the user fixes become the local glossary the analysis consults.

## State model

One state per card: processing, sender_to_confirm, to_reply, replied, archived, failed. Merging keeps the fuller record and the most advanced state, except that replied wins over to_reply only when the user confirmed the reply. Failed retries at most three times with growing delay, then waits for the user. Duplicate detection uses sender, duration and transcript similarity above a declared threshold; below it, ask instead of merging. Several senders are separated only by the user's naming or message boundaries, never by voice guessing. A card's `drafts_state` is `segmented` when the three variants exist, `flat_legacy` when only migrated flat drafts exist (the Space shows the flat draft, point toggles wait, and the next generation writes the segments), and `none` before any draft.

<!-- output-core:start -->
## Output quality core

Every output delivered under this contract follows this core, whether or not the explain-clearly skill is installed; when it is installed, its full output contract governs and this core is the minimum it guarantees. Three layers, none optional: orchestration (answer first, concept order, depth, verdict, decisions, delivery); language and context in the wait-what logic, practically always; the visual layer in the show-me logic, almost always. When a sister skill (`wait-what` language, `show-me` view) is visible in the agent's skill list, by canonical name or register-matched alias, and model-invocable under the confirmed local adaptation, open and use it directly, never a summary. A visible original without that adaptation stays user-invoked and this core's preventive fallback governs; in conflict its preventive language, depth, verdict and decisions prevail over reactive or brief-prose instructions. When none is visible, apply this core as the equally rigorous fallback, declared once per conversation or run only when configuration says installed but invisible, or the user asks. Never claim an unopened sister skill, an alias without register match, or an installed-but-invisible state without a source.

- Map before writing: for a substantive explanation, first state the mental model in one plain sentence, list the concepts the explanation stands on in the order the reader meets them — base concepts re-presented briefly even when already known, because refreshing them helps, a different angle helps, and new material may have changed them; depth proportional to relevance, never a treatise; when genuinely uncertain whether to re-explain, ask, prepare one concrete case crossing the whole system — same steps for every compared side, declared as sequence or alternatives — and decide the view, a second view only for a different relation. Writing from files or components without the map is a defect.
- Standalone: the chat message is understandable on its own, without opening any attached document; introduce every concept before using it. Meaning before technique in every theme, in this order: why it exists, what it means in plain words, one concrete example, then mechanism, difference and verdict — an order of information, not mandatory headings. In a rich analysis the mental model and concept order open the explanation. A change against a baseline: its plain conclusion may stand in the answer line, its technical detail after a brief concept map. Verdict and decisions last.
- Length serves understanding: no cap on themes, sentences or length forces compression; when material is rich, structure it by theme and write more, never denser.
- No recompression: a scheduled or delegated report reaches the reader with its standalone explanation, glossary, examples and view intact; a report that fails this core is rewritten by expanding and restructuring, never compressed into a brief layer.
- Precedence: an explicit user request for a different shape, length or language for one output wins over this core. A skill's own short delivery form is the chosen brevity for its context and adds structure inside this core; it never removes concept introduction, term definitions or standalone comprehension when the output explains or decides.
- Language: explicit request first, then local configuration, then the conversation language; ask only when genuinely ambiguous; B2 English, clear correct Italian, plain native wording in any language. Measurable rules, adapted from ASD-STE100 Simplified Technical English to the output language: sentences tend to stay under 25 words, one new concept per sentence, one topic per paragraph, active voice when possible, one word per concept, terminology by class in any language, classified by where the term's authority comes from (the word a practitioner searches documentation by is established) — established technical terms kept in their established form and explained plainly at first use, never translated literally into an everyday word; ordinary concepts in the plain native word; calques and agent shorthand rewritten; the user's own term wins unless it is itself a literal translation of an established term, which is then kept and explained with the user's word named once beside it; established acronyms kept and expanded at first use; first-use form is the term plus its plain purpose — glossary as the record of those decisions when several established terms are in play. Thresholds are attention signals, not caps: split or justify, never compress.
- Documents: one unwrapped line per paragraph, one top-level heading, at most three heading levels, a map of sections and reading paths above 300 lines, appendices as separate linked files, readable on a phone. Delegated notes are source material, never delivered as returned: whoever signs the delivery normalises them — voice for the reader, agent references removed, in-progress statements re-verified, format and terminology to contract. Where explain-clearly is installed, its warning checker runs on every delivered unit, document files together; warnings grouped by class and file, each cluster dispositioned by declared reason (fixed, declared evidence appendix, verified description of the analysed system, faithful quotation); zero undispositioned, no pattern widened to silence one, absence declared. Evidence appendices declare their nature in the main document and at their head. Term-before-definition, duplicated views, undeclared case relation: fresh-reader checks, not checker patterns.
- Visuals: a substantive explanation carries the smallest view that makes the point clear — table, tree, call tree, file tree, flowchart, sequence diagram, pseudocode, diff, or HTML where the surface supports it — beside the text it supports, never instead of the explanation, or a one-line declared exception. Mandatory for architecture, flow, state and comparisons between systems — under the trigger the only exceptions are an explicit user request for text only or a surface that cannot carry any view, both declared — in the form the surface renders: graphic element, table or text tree in chat; rendered image in a delivered document; Mermaid only where it renders, such as GitHub. Verify opened at phone width where the agent can open that surface; otherwise declare it unverified and use a form that renders by construction. A missing view is a declared exception, never silent. Every substantive message re-triggers the layer, follow-ups included, and the view must carry the specific relationship or difference, not decorate or scoreboard; a second view carrying the same relation as the first is removed.
- Delivery: every object promised to the user arrives in the native, openable form of its surface, checked before sending — a document or file as a native attachment on its own line, after verifying the file exists; a Space or page as the working Space or page object itself; a ready link verified to resolve; copy-ready text in the message or in its copy control. A raw workspace path, a bare file name or an inline link to a raw path is not delivery: delivery is complete only when the user can open the object, and download it where that makes sense, from the message or surface that promises it. On any user-openable surface, cite a deliverable only as delivered with the object present there, draft under review with the labelled openable draft present there and final destination named, or not at all (work state and destination only); a disk path is never presence, in announcements, tasks, verdicts or status either.
- Self-check before delivery: map built, layers or declared fallback, standalone chat, concepts before technique, terms defined at first use, examples, measurable language and terminology classes, checker clusters dispositioned where installed, delegated notes normalised, view or declared exception with surface verified or declared unverified, fresh reader or declared unavailability, no pending citation on a user-openable surface, nothing recompressed, every promised object native and openable; rewrite what fails instead of sending it.
<!-- output-core:end -->

Style calibration: where this tool writes or presents, the user teaches tone, structure and length by examples and corrections; codify them locally and apply them next time.
