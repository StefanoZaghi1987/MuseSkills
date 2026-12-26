# Automation recipe: voice note processor

```mermaid
flowchart TD
    A[Scheduled check] --> B{Pending items?}
    B -- No --> C[Silence]
    B -- Yes --> D[Transcribe, analyse, register]
    D --> E{Completed?}
    E -- Yes --> F[Update Space and deliver card]
    E -- No --> G[Stay pending with error and retry]
```

Optional module of the `voice-note-inbox` skill. A scheduled check that processes forwarded voice notes and Space requests in the background, without waiting for a chat nudge. Background processing exists only while this automation is installed; without it, the same queue is worked by hand through the skill's manual recovery.

## Recipe

- **Cadence**: every 10 minutes by default; the user chooses the interval at setup.
- **Work**: look for pending items (forwarded notes not yet ingested, regeneration or cleaning requests from the Space, recorded replies to transcribe). Each request carries an id, an idempotency key, a type, a card id and a payload (`schema/pending-request.schema.json` in the skill), queued in `pending.json` beside the register with the processed keys. Process each with the skill procedure: transcribe locally, analyse, register, update the Space, then close the request so its key is recorded as processed and a replay changes nothing.
- **Silence rule**: when nothing is pending, send nothing. When work completes, the card itself is the report; chat delivery follows the skill procedure, with the card and copy-ready drafts in the message and the Space presented as the working object the user can open, never only named: naming the Space is not delivery.
- **Failure rule**: a failed item stays visibly pending with its error kind, counted attempts and a retry action; after three attempts it waits for the user. Never mark processed what did not complete, and never drop an item silently. An unknown request type or a corrupt payload is escalated to the user in counts, never executed. The skill's manual pending-recovery procedure is the fallback when this automation is absent or an item stays stuck: same queue, same classification, same close-only-after-delivery rule.
- **Register schema**: the job checks the register schema before writing and stops on a previous or unknown schema with the migration pointer, exactly as the skill does; it never migrates or merges schemas on its own. A job still configured for an older schema escalates instead of writing: it notifies the user once with the sanitised counts and the migration pointer, leaves every item pending, and stays silent on later runs until the register is current, so an old job never spams and never corrupts.
- **Privacy**: contents stay in the inbox data folder and private Space. The job reads no messaging chats and sends no messages in the user's place.

## Setup choices

Interval, whether completion also posts a short chat summary, and whether an evening waiting-list summary runs. All optional, all changeable later; removing the automation leaves the skill and Space fully working on forwarding and on request, with pending requests recovered by hand.

## Data levels

| Field | Class | Retention | Without it |
| --- | --- | --- | --- |
| Pending items in the inbox | Necessary | Until processed and closed, or deleted with their card | Nothing to process; the job stays silent |
| Cadence and summary choices | Optional | In local configuration until removed | Defaults apply: every 10 minutes, no evening summary |
| Messaging chats, contacts, location | Never requested | Not collected | The job reads forwarded notes only, never your chats |

At zero stored data there is no pending queue to process across sessions; this automation has nothing to run on and the skill works in chat only.

## Portability

Portability: **Muse only**. Prerequisites: scheduled jobs; voice-note-inbox skill; local transcription models.

Idempotency: each pending item carries a key from sender, forwarding time and audio hash, recorded in the processed registry when it closes; a second run seeing the same key does nothing. Runs never overlap: the register write lock serialises processor and manual action. Retries stop after three attempts with growing delay and stay visible as failed.

## Learning from corrections

Corrections about processing cadence and urgency thresholds are codified in local configuration, never in this template: current request first, learned rule second, default last. A one-off correction is not a permanent rule until you confirm it; every learned rule can be reviewed and undone.
