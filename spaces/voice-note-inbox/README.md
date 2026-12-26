# Space template: voice note inbox

```mermaid
stateDiagram-v2
    [*] --> Processing
    Processing --> SenderToConfirm: sender not named yet
    SenderToConfirm --> ToReply: sender declared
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
- **Reply composer**: style switch over exactly the three declared styles (warm default, direct, formal), draft built from the skill's segmented variant schema (opening, one segment per included point, closing) that updates immediately when a point is excluded, copy button that copies exactly what is shown. Regeneration keeps the warmth and configured emoji of the draft it replaces, each concept once. A migrated card whose drafts are still flat (`drafts_state: flat_legacy`) shows the flat draft as copy-ready text with point toggles waiting; the next generation writes the three segmented variants and the toggles go live. It is never shown as broken and its draft is never hidden.
- **Dictation box**: dictate or paste a rough reply and get it cleaned, copy-ready, without content changes.
- **Actions**: mark replied, archive, regenerate draft with a note, process now (retry pending work), delete card with its transcript and linked audio after confirmation.
- **States** are explicit and the same six as the register: processing, sender to confirm, to reply, replied, archived, failed with retry.

## Behaviour rules

- Ingestion updates the Space automatically; a card appears without the user asking.
- Regeneration, cleaning and recorded-reply transcription requested from the Space are queued as pending requests with an idempotency key (`schema/pending-request.schema.json` in the skill). They are processed in the background only when the processor automation is installed; without it, they run when the user forwards, asks, or reports them, and the skill's manual recovery works the same queue by hand. The Space closes a request only after its result is delivered, and replaying a closed key changes nothing. An unknown request type or corrupt payload stays visibly pending with its error kind and is escalated, never executed or dropped.
- Nothing in the Space is shared by default. It is a private surface holding third-party personal contents.
- Deletion removes the card from the Space and, through the skill's deletion procedure, its register card, transcript, linked audio, pending requests, and profile, glossary, samples and backups when the request covers them; it confirms plainly in counts.
- Mobile first, large tappable controls, no horizontal overflow, captions and summaries never truncated without an expand path.

## Delivery

When the inbox Space is built or updated, it is presented to the user as the working Space object they can open from the message or library surface that promises it, and the builder verifies it opens before reporting it ready. Naming the Space, or pointing at a file path, is not delivery. Anything copy-ready inside it copies exactly what is shown.

## Data levels

| Field | Class | Retention | Without it |
| --- | --- | --- | --- |
| Cards from the skill register | Necessary | Until you delete them, Space copy included | An empty inbox; the skill still works in chat |
| Sender profiles | Optional | Until you delete them | Standard drafts, no per-person adjustments |
| Sharing, messaging chats, contacts | Never requested | Not collected | The Space is private by default; sharing is your explicit act |

Senders are third parties: contents never enter long-term memory and are never quoted elsewhere. At zero stored data there is no Space content to show and no pending recovery across sessions; the skill works in chat only.

## Portability

Portability: **Muse only**. Prerequisites: Muse Spaces; voice-note-inbox skill and its register.

## Learning from corrections

Corrections about card layout and reply style are codified in local configuration, never in this template: current request first, learned rule second, default last. A one-off correction is not a permanent rule until you confirm it; every learned rule can be reviewed and undone.
