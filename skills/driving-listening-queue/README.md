# driving-listening-queue

A hands-free listening queue for your drive, built from sources and priorities you configure: one tap while parked, zero interaction while driving.

## How it works

```mermaid
flowchart TD
    A[Your configured sources and priorities] --> B[Fetch candidates, per-source report]
    B --> C[Filter: language, topics, confirmed listened]
    C --> D[Order: priority first, newest first inside]
    D --> E[Size to the drive, capped reserves]
    E --> F[One ready link and a parked checklist]
    F -.-> G[Optional Space button]
    F -.-> H[Optional sync automation]
```

The ordering rule that matters: **priority first, newest first inside each priority, and no precedence for unfinished items**. An episode you abandoned does not keep resurfacing first; it keeps only its place by priority and date. Reserves are capped, and every source reports what it contributed or why it failed, so a missing new item is caught by the system rather than by you on the road.


Output follows the shared output quality core: understandable on its own, concepts before technique, declared language, readable documents; the full contract lives in explain-clearly when installed.

## Data levels

| Field | Class | Without it |
| --- | --- | --- |
| Sources and priorities | Necessary, storage optional | Without sources there is no queue; Muse asks what you follow and saves it only if you want. |
| Drive minutes, speed, language, advertising margin, reserve count | Optional | Example defaults (45 minutes, 1.5x) to confirm at setup, adjustable per request. |
| Listening ledger | Optional | No memory of what you finished; possible repeats, declared. |
| Location, route, calendar | Never requested | The queue needs a duration, not where you are going. |

Sources are editable configuration: add, remove and reorder channels, shows, kinds and filters at any time. See `config.example.json` with fictional sources.

## Portability

Portability: **Muse only** for the Space template button and the sync automation; **portable core** for ordering, sizing and candidate fetching. Prerequisites depend on your sources: a podcast or video platform account, free plans included with their limits declared. No remote speed control and no app control are promised; the checklist names the manual steps honestly.

## Example

You say "driving listening" before leaving. Muse fetches your sources, finds a new episode from your first priority, and delivers its link sized to your 45-minute drive at 1.5x, with the parked checklist. At destination you report how far you got, and the ledger moves.
