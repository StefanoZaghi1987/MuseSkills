---
name: voice-note-inbox
description: Manage personal voice notes the user forwards to Muse. Transcribe locally and for free, summarise, extract themes and explicit questions, judge urgency with reasons, draft copy-ready replies, and keep a register of who is waiting for an answer. Use when the user forwards someone else's voice note, or asks who is waiting for a reply. A note the user dictates as their own reply is cleaned, not ingested.
---

# Voice Note Inbox

Personal voice notes are the hardest messages to triage: long, unstructured, and impossible to skim. This skill turns each forwarded voice note into a card the user can act on in seconds: summary, themes, explicit questions, motivated urgency, and a reply draft ready to copy.

## Rules

- **Free and local transcription.** No paid service or model. Use locally installed engines; no new download without an essential need, and ask first.
- **Fast.** Confirm receipt immediately, deliver as soon as ready. No long silences: a note that waits until evening has failed its purpose.
- **Contents stay in the inbox.** Transcripts, summaries and sender profiles live in the local register and the optional private Space. They never enter long-term memory and are never quoted in other contexts.
- **The user sends.** Drafts are copy-ready text. Never promise to read the user's messaging chats or to send messages in their place.
- **Never guess the sender from the voice.** The user names the sender. Voice recognition profiles are biometric data: only with knowingly labelled samples, stored only in the inbox, deletable on request.

## Engines

Two local engines, one per invocation, models in a directory the user configures (`VOICE_NOTE_MODELS_DIR`):

- **Default: Parakeet TDT 0.6B v3 int8** via sherpa-onnx. Fast (real-time factor about 0.11 in the author's benchmark: ten minutes of audio in about one minute) with good punctuation.
- **Verification: Whisper large-v3-turbo** via faster-whisper int8. Slower (real-time factor about 0.55). Use it for very long or important notes, critical names or numbers, or when the user asks to retry with the other engine. Highlight divergences; never correct silently.

Benchmarks vary by machine and language. Measure on the user's instance before promising speed, and declare the language setting instead of assuming it.

## Ingestion procedure

1. The user forwards one or more voice notes, by messaging channel or chat attachment, and names the sender in a text message before or after. **Ingestion is automatic on forwarding**: transcribe, analyse, register and update the Space without waiting for a further request and without asking whether to do it. If the sender is not named, ask once, in parallel, without blocking transcription and registration; use a provisional "sender to confirm" card and update it when declared.
2. Confirm immediately: how many notes, total estimated duration, that transcription and registration are running.
3. Transcribe with `scripts/transcribe.py --engine parakeet <file> [...]`. Output is JSON with timestamped segments per file. Verification: `--engine turbo`.
4. Analyse and build the card:
   - sender, forwarding date and time, number of notes, total duration. Forwarding loses the original sender and time; register the forwarding time and say so.
   - **Summary** in a few faithful lines, adding nothing that is not there. Speak to the user in second person, as you would tell them, not as a file about a stranger.
   - **Themes**, in order.
   - **Points to include in the reply**: the sender's explicit questions and requests, plus information the user may want to give, as a selectable included/excluded list. Every point is an ingredient of the draft; excluding one regenerates the draft without it.
   - **Urgency** (high, medium, low) **with the reason**: stated deadline, awaited decision, tone, waiting time. Declare it as an inference; irony and nuance can fool it.
   - **Uncertain passages** with timestamps, to check by ear only when relevant.
   - **One complete, warm reply draft**, ready to copy, covering the included points. Short is good when it stays warm: a few short paragraphs, one per point, selecting what matters without retelling every detail. Touch every theme the sender raised; leaving a theme unanswered feels worse than a slightly longer reply. Sound like the user with that person: names and nicknames as they use them, register, concrete things said, no invented facts. Reply style is configuration (see `config.example.json`): organisation, warmth, emoji use, couple plural, sign-off. One standard style with small per-person adjustments beats a different style per sender; length follows the number of topics, not the person.
   - **Style variants**: pre-generate three (warm and friendly as default, direct, formal and firm), each split into segments: opening, one segment per includable point, closing. In the Space, switching style or excluding a point updates the draft and the copy text immediately. Other styles only on request.
   - **Sender profile**: keep a small local profile per sender (how they address each other, register, recurring topics), learning from the user's corrections. When the user pastes their final version, compare it with the draft and update the profile with the differences. Profiles stay in the inbox, deletable, never in general memory.
5. Register the card with `scripts/inbox.py add` and update the optional Space. The Space is the view; the local register is the working copy. If the Space is unreachable, say so and keep the register current.
6. Deliver in chat: summary, points checklist, motivated urgency, drafts. The full transcript stays in the card, expandable on request.

## Dictated replies

When the user dictates their reply, by voice note, recording or rough text, return it cleaned and copy-ready without changing its content. Cleaning is not rewriting: keep their words, warmth and emoji; remove only false starts, repetitions and transcription noise.

## Waiting register

- Statuses: `to_reply`, `replied`, `archived`. The user marks replied in the Space or in chat ("I replied to Alex"); update register and Space.
- On request ("who do I need to reply to?"), answer from the register ordered by urgency and waiting time, declaring that it is the register of forwarded notes, not a mirror of their messaging app: you cannot know they replied unless they tell you.
- Evening summary only if the user asks for it or sets it up. No unrequested nudges.

## Privacy and retention

- Third-party personal contents: transcripts and summaries stay in the inbox register and the private Space, outside long-term memory, never cited elsewhere.
- On request, delete card, transcript and linked audio, and confirm the deletion plainly. Do not promise that every historical copy elsewhere is erased.
- Sender profiles and any voice samples are deletable on request, with the same plain confirmation.

## Limits never to promise

- No reading of personal messaging chats, no sending messages in the user's place.
- Forwarding loses original sender and time.
- Urgency and tone are inferences from a transcript and can be wrong.
- Transcription errors concentrate on names, numbers and overlapping speech: flag uncertainty instead of smoothing it over.

## Failure and duplication branches

- **Engine missing or failing**: register the card as failed with the error, tell the user once what is missing, and ask before any download. Never silently switch to a paid or cloud service.
- **Same note forwarded twice**: match on sender, duration and transcript similarity; merge into one card and say so.
- **Provisional sender later named**: rename the card; if a card for that sender already covers the same note, merge and keep the fuller record.
- **Already replied before ingestion**: mark replied on the user's word; keep the card for reference, out of the waiting list.
- **Several senders in one forward**: one card per sender, never a blended summary.

## Completion criteria

Ingestion is complete only when the card is registered, the Space updated or its failure declared, and the chat delivery sent with the card contents and copy-ready drafts in the message itself. When a Space exists, it is presented as the working Space object the user can open, never only named; a draft that exists only inside a file or register the user cannot reach is not delivered. Anything less is reported as pending with its error.

## Teaching your reply style

Every user has their own voice and will want to teach it. The loop is explicit: draft, user correction or final version, comparison, codified rule in the local style configuration or sender profile, applied next time and shown. Inferred style rules are proposed before they are saved; stated rules are saved directly. Style configuration is exportable, so a user can share it, back it up, or fork the skill with their voice already codified. The same loop applies to transcription corrections: names, terms and recurring errors the user fixes become a local glossary the analysis consults.

## State model

One state per card: processing, sender_to_confirm, to_reply, replied, archived, failed. Merging keeps the fuller record and the most advanced state, except that replied wins over to_reply only when the user confirmed the reply. Failed retries at most three times with growing delay, then waits for the user. Duplicate detection uses sender, duration and transcript similarity above a declared threshold; below it, ask instead of merging. Several senders are separated only by the user's naming or message boundaries, never by voice guessing.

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

## Channels, batches and multiple senders

Any channel works: WhatsApp, Signal, Telegram, iMessage, email attachments or local files. The channel is only how the audio arrives; ingestion, transcription and the waiting register are identical, and no channel is assumed. When one sender sends several voice notes in sequence, treat them as one batch: transcribe every note, show every transcript, write one overall summary of the batch, and prepare one single reply covering all of them. Several senders waiting at once stay separate cards, ordered by urgency, never merged across senders. Transcription uses the best model measured on the user's language and audio, with an optional second model only to verify uncertain passages; models are declared, downloaded and verified through the setup cycle in docs/external-tools.md. A batch is the set of notes from one sender forwarded together or in one sequence before any reply; a later batch from the same sender merges into the same waiting card, extends the summary, and the single reply is redrafted to cover everything still unanswered. Showing every transcript in the batch summary takes precedence over keeping transcripts only in the card.
