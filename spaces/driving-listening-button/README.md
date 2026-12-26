# Space template: driving listening button

Optional module of the `driving-listening-queue` skill. One large button, designed to be pressed while parked.

## Structure

- **The button**: prepares today's queue according to the configured priorities and shows the ready link to open before departure.
- **Queue summary**: what it contains and why, estimated duration at the configured speed, coverage complete or partial with unknowns declared, per-source outcome including filter counts, failures and fallback provenance.
- **Parked checklist**: derived from the platform and plan that will play — audio connected, open the verified link, set speed or the configured fallback speed before departure, plan constraints such as background playback, let advertisements play. Conditional remote start appears only when configured, only on explicit request, and only with an already active device, prerequisite declared.
- **Report back**: one tap or short text for how far you got, updating the ledger markers.
- **Settings view**: sources and priorities editable, drive minutes, speed and fallback speed, language, reserves, mixing, playlist cap.

## Behaviour rules

- Nothing on the page requires interaction while driving; the design assumes it is read while parked.
- The button never promises platform control it does not have; manual steps are listed as manual.
- A stale queue is labelled with its preparation time; regenerating is one tap.

## Delivery

When the button Space is built or updated, it is presented to the user as the working Space object they can open from the message or library surface that promises it, and the builder verifies it opens before reporting it ready. Naming the Space, or pointing at a file path, is not delivery. Anything copy-ready inside it copies exactly what is shown.

## Data levels

| Field | Class | Without it |
| --- | --- | --- |
| Queue from the skill | Necessary | The button prepares it on first press. |
| Sources and priorities | Optional | Muse asks once and saves only if you want. |
| Location and route | Never requested | Only drive duration shapes the queue. |

The configuration file is the single source of truth; this Space edits that same configuration, never a private copy.

## Portability

Portability: **Muse only**. Prerequisites: Muse Spaces and the driving-listening-queue skill.

## Learning from corrections

Corrections about button layout and checklist order are codified in local configuration, never in this template: current request first, learned rule second, default last. A one-off correction is not a permanent rule until you confirm it; every learned rule can be reviewed and undone.
