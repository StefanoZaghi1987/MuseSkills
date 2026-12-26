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
Optional module of the `voice-note-inbox` skill. A scheduled check that processes forwarded voice notes and Space requests without waiting for a chat nudge.

## Recipe

- **Cadence**: every 10 minutes by default; the user chooses the interval at setup.
- **Work**: look for pending items (forwarded notes not yet ingested, regeneration or cleaning requests from the Space, recorded replies to transcribe). Process each with the skill procedure: transcribe locally, analyse, register, update the Space.
- **Silence rule**: when nothing is pending, send nothing. When work completes, the card itself is the report; chat delivery follows the skill procedure, with the card and copy-ready drafts in the message and the Space presented as the working object the user can open, never only named: naming the Space is not delivery.
- **Failure rule**: a failed item stays visibly pending with its error and a retry action. Never mark processed what did not complete, and never drop an item silently.
- **Privacy**: contents stay in the inbox register and private Space. The job reads no messaging chats and sends no messages in the user's place.

## Setup choices

Interval, whether completion also posts a short chat summary, and whether an evening waiting-list summary runs. All optional, all changeable later; removing the automation leaves the skill and Space fully working on forwarding and on request.

## Data levels

| Field | Class | Without it |
| --- | --- | --- |
| Pending items in the inbox | Necessary | Nothing to process; the job stays silent. |
| Cadence and summary choices | Optional | Defaults apply: every 10 minutes, no evening summary. |
| Messaging chats | Never requested | The job reads forwarded notes only, never your chats. |

## Portability

Portability: **Muse only**. Prerequisites: scheduled jobs and the voice-note-inbox skill with local transcription models.

Idempotency: each pending item carries a key from sender, forwarding time and audio hash; a second run seeing the same key does nothing. Runs never overlap: a lock serialises processor and manual action. Retries stop after three attempts with growing delay and stay visible as failed.

## Learning from corrections

Corrections about processing cadence and urgency thresholds are codified in local configuration, never in this template: current request first, learned rule second, default last. A one-off correction is not a permanent rule until you confirm it; every learned rule can be reviewed and undone.
