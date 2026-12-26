# voice-note-inbox

Turns personal voice notes into cards you can act on in seconds: local free transcription, faithful summary, themes, explicit questions, motivated urgency, copy-ready reply drafts, and a register of who is waiting for your answer.

## How it works

```mermaid
flowchart TD
    A[You forward a voice note and name the sender] --> B[Immediate receipt confirmation]
    B --> C[Local transcription, free]
    C --> D[Card: summary, themes, points, urgency with reason]
    D --> E[Reply drafts in three styles, points selectable]
    E --> F[Register: who is waiting for a reply]
    F -.-> G[Optional Space inbox]
    F -.-> H[Optional processor automation]
```

Ingestion is automatic on forwarding: no further request, no "shall I process this?". If you do not name the sender, Muse asks once in parallel and never guesses from the voice. Drafts are warm, complete and copy-ready, in your style; excluding a point regenerates the draft without it. Contents stay in your inbox register and private Space, never in long-term memory.


Output follows the shared output quality core: understandable on its own, concepts before technique, declared language, readable documents; the full contract lives in explain-clearly when installed.

## Data levels

| Field | Class | Without it |
| --- | --- | --- |
| The voice note itself | Necessary | Nothing to transcribe; the skill waits for a note. |
| Sender name | Optional | A provisional "sender to confirm" card; no register history per person. |
| Reply style, sender profiles, language, evening summary | Optional | A warm standard draft in the note language; no per-person adjustments, no evening summary. |

Configuration lives in your instance, never in this repository. See `config.example.json`; every field is optional and editable at any time. With zero stored data the skill still transcribes, summarises and drafts.

## Portability

Portability: **Muse only** for ingestion from messaging channels such as WhatsApp, the Space template inbox and the processor automation; **portable core** for transcription, analysis and drafting. Prerequisites: local transcription models (Parakeet via sherpa-onnx by default, Whisper large-v3-turbo via faster-whisper for verification) and ffmpeg. No paid service is used and no audio leaves your instance.

## Example

You forward three voice notes from a friend and write their name. Seconds later you get the receipt confirmation; shortly after, the card: what they ask, the themes in order, why it is medium urgency, the points to include, and a warm draft ready to copy. They stay in the waiting register until you mark them replied.

Channels: WhatsApp, Signal, Telegram, iMessage, email attachments and local files are all supported arrival channels; none is required.
