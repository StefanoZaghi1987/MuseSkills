# voice-note-inbox

Turns personal voice notes into cards you can act on in seconds: local free transcription, faithful summary, themes, points to answer, motivated urgency, copy-ready reply drafts in exactly three styles, and a register of who is waiting for your answer.

## How it works

```mermaid
flowchart TD
    A[You forward a voice note and name the sender] --> B[Immediate receipt confirmation]
    B --> C[Local transcription, free]
    C --> D[Card: summary, themes, points, urgency with reason]
    D --> E[Reply drafts: warm, direct, formal, points selectable]
    E --> F[Register: who is waiting for a reply]
    F -.-> G[Optional Space inbox]
    F -.-> H[Optional processor automation]
```

Ingestion is automatic on forwarding: no further request, no "shall I process this?". Foreseeable essential approvals are grouped into one batch, so the work runs autonomously and the delivery reports the decisions taken. If you do not name the sender, Muse asks once in parallel and never guesses from the voice. Drafts are warm, complete and copy-ready, in your style, as segmented variants in a checked schema; excluding a point regenerates the draft without it, and every regeneration keeps the warmth and your configured emoji. Muse addresses you, and each sender in drafts, in the form you configure — informal, formal, honorific, auto, or your own declared custom form. A request left pending in the optional Space is recovered by the skill alone, by hand and idempotently, without waiting for a nudge; background processing exists only when the optional processor automation is installed. Contents stay in your inbox data folder and private Space, never in long-term memory.

Bringing a register from an earlier version? It carries an explicit schema version, and the skill checks it before the first write, writing nothing while checking: a known previous schema migrates with a verified backup, counts-only reporting and atomic replacement, while an unknown schema stops with nothing written and sanitised counts. The oldest schema is declared as one legacy localisation; a register localised differently migrates with a validated mapping file. Schemas are never mixed in silence.

Output follows the shared output quality core: understandable on its own, concepts before technique, declared language, readable documents; the full contract lives in explain-clearly when installed.

## Data levels

| Field | Class | Retention | Without it |
| --- | --- | --- | --- |
| The voice note itself | Necessary | Stored audio kept only when linked by `audio_ref`, until you delete it | Nothing to transcribe; the skill waits for a note |
| Sender name | Optional | In the card and profile until you delete them | A provisional sender-to-confirm card; no per-person history |
| Reply style, sender profiles, glossary, language, form of address, evening summary | Optional | In your data folder until you delete them | A warm standard draft in the conversation language; address follows your own usage; no per-person adjustments, no evening summary |
| Register, pending queue, migration backups | Optional | Until you delete them; backups are full earlier registers | Zero stored data: transcribe, summarise and draft in chat only, with no waiting register, no profiles and no pending-request recovery across sessions |
| Your messaging chats, contacts, location, voiceprint | Never requested | Not collected | The skill reads only notes you forward; voice samples exist only if you knowingly label and store them |

Configuration lives in your data folder beside the register, never in this repository or the skill folder, so selective install and updates never move it. See `config.example.json`; every field is optional, no language is forced, and `scripts/inbox.py validate-config` checks it. Deletion covers the whole data inventory — card, transcript, linked audio, profile, glossary entries, voice samples, pending requests, Space copy, and migration backups on request — confirmed in counts, with copies outside the inventory named as yours to remove.

## Portability

Portability: **Muse only** for ingestion from messaging channels such as WhatsApp, the Space template inbox and the processor automation; **portable core** for transcription, analysis and drafting. Prerequisites: Python 3; ffmpeg; local transcription models (Parakeet via sherpa-onnx; optional Whisper via faster-whisper); a messaging channel or chat attachments for ingestion; POSIX file locking, or the built-in lock-file fallback. No paid service is used and no audio leaves your instance. Declared dependencies and the setup cycle live in `references/external-tools.md` inside this skill.

## Example

You forward three voice notes from a friend and write their name. Seconds later you get the receipt confirmation; shortly after, the card: what they ask, the themes in order, why it is medium urgency, the points to include, and warm, direct and formal drafts ready to copy. They stay in the waiting register until you mark them replied.

Channels: WhatsApp, Signal, Telegram, iMessage, email attachments and local files are all supported arrival channels; none is required.
