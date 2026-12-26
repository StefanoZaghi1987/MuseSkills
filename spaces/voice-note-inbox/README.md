# Space template: voice note inbox

```mermaid
stateDiagram-v2
    [*] --> Processing
    Processing --> ToReply: card ready
    Processing --> Failed: error declared
    Failed --> Processing: retry
    ToReply --> Replied: user marks replied
    ToReply --> Archived: user archives
    Replied --> Archived
```
Optional module of the `voice-note-inbox` skill. The empty design of the inbox Space: your Muse rebuilds it from this specification and fills it with your cards. Without it, the same cards and register live in chat.

## Purpose

One glanceable answer to "who is waiting for my reply, about what, and how urgent is it?", with a copy-ready draft one tap away.

## Structure

- **Waiting list first**, ordered by urgency and waiting time. Each card shows sender, forwarding date, number of notes and total duration, summary, urgency badge with its reason.
- **Card detail**: themes in order, points to include as selectable toggles, uncertain passages with timestamps, expandable full transcript.
- **Reply composer**: style switch (warm default, direct, formal), draft built from segments (opening, one per included point, closing) that updates immediately when a point is excluded, copy button that copies exactly what is shown.
- **Dictation box**: dictate or paste a rough reply and get it cleaned, copy-ready, without content changes.
- **Actions**: mark replied, archive, regenerate draft with a note, process now (retry pending work), delete card with its transcript and audio after confirmation.
- **States** are explicit: to reply, replied, archived, sender to confirm, processing, failed with retry.

## Behaviour rules

- Ingestion updates the Space automatically; a card appears without the user asking.
- Regeneration, cleaning and recorded-reply transcription requested from the Space are processed automatically in the background, not left waiting for a chat nudge.
- Nothing in the Space is shared by default. It is a private surface holding third-party personal contents.
- Deletion removes card, transcript and linked audio, and confirms plainly.
- Mobile first, large tappable controls, no horizontal overflow, captions and summaries never truncated without an expand path.

## Delivery

When the built inbox Space is built or updated, it is presented to the user as the working Space object they can open from the message or library surface that promises it, and the builder verifies it opens before reporting it ready. Naming the Space, or pointing at a file path, is not delivery. Anything copy-ready inside it copies exactly what is shown.

## Data levels

| Field | Class | Without it |
| --- | --- | --- |
| Cards from the skill register | Necessary | An empty inbox; the skill still works in chat. |
| Sender profiles | Optional | Standard drafts, no per-person adjustments. |
| Sharing | Never requested | The Space is private by default; sharing is your explicit act. |

Retention: cards, transcripts, audio and profiles stay until you delete them. Senders are third parties: contents never enter long-term memory and are never quoted elsewhere.

## Portability

Portability: **Muse only**. Prerequisites: Muse Spaces and the voice-note-inbox skill.

## Learning from corrections

Corrections about card layout and reply style are codified in local configuration, never in this template: current request first, learned rule second, default last. A one-off correction is not a permanent rule until you confirm it; every learned rule can be reviewed and undone.
