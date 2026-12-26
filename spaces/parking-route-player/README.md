# Space template: parking route player

```mermaid
flowchart TD
    A[Verdict first screen] --> B[Map interlude]
    B --> C[Street View leg, anchored to walking direction]
    C --> D{More legs?}
    D -- Yes --> B
    D -- No --> E[Arrival, plan B, rules, sources]
```
Optional module of the `parking-and-walking-route` skill. This is the empty design of the Space: page structure, film player behaviour and controls. Your Muse rebuilds it from this specification plus one case file (`skills/parking-and-walking-route/references/case-schema.json`). Only the data changes between cases, never the logic.

Honest note: this is a specification for the builder, not extracted player code. The QA checklist in the skill verifies that a rebuild respects these rules.

## Page structure, decision order

Mobile first, contained width on desktop, no horizontal overflow, large tappable buttons.

1. **First screen: practical verdict.** Where to park on the specific day, recommended route out and back, walking time and distance, main warning, plan B in one line. When destination opening hours conflict between sources, the verdict carries a visible warning naming the days to verify and the destination phone number; uncertainty is shown where the decision is made, not buried in a sources section. A clear "Watch the film" button selects the recommended route, scrolls to the player and **stays paused**.
2. **Sticky navigation bar**: Verdict / Film / Car parks / Plan B. Labels never cut; it must not cover the player in fullscreen.
3. **Film.** Route selector grouped by starting car park, not a flat list, each route labelled with its `letter` and short `name` when the case provides them. Outward/Return switch. Player with contextual controls below.
4. **Car parks: expandable cards in ranking order.** Closed: name, area, at least two nearby references, spaces (or "spaces not known", never an invented number), walking distance (as an interval when the case gives one) and time, free/mixed/paid badge, main warning. Open: details, entrances, chance of a space, Street View date and what it shows, and — when reliability is **medium or low** — a visible provenance note (`reliability_note`) saying where the key fact comes from and why it is not certain, three driving-directions buttons (Google Maps, Apple Maps, Waze), "Watch route" button that selects the film and scrolls to the player **without autoplay**. First card open by default, the rest closed. Estimated geometry carries a visible "estimated geometry, verify on site" note; routes excluded from the film have no film button.
5. **Final expandable sections**: "If it is full / plan B" (typed entries — paid, permit, shuttle, public transport — with cost, coordinates and sources where present), "Rules: restricted zones and paid bays" plus the free rule notes, "Sources and image dates". Closed by default; critical warnings already sit in the verdict.
6. **Accordions**: short title plus subtitle on the left, chevron in a fixed right column, never under the text. Every fact in one place; internal links instead of repetition.

## Film player

### Scenes

- Scenes derive from the selected route legs and direction; outward and return reverse legs and bearings.
- Real street geometry from the case file. Street View points sit on the street, never interpolated in a straight line between distant legs.
- The ahead direction of each scene is the bearing along the street toward the next leg.
- Sequence at every leg: **map, ahead, glance or turn, forward**.

### No autoplay

On load, route change, direction change and "Watch" buttons: paused on the first scene, Play evident. It starts only with explicit Play. Changing speed, orientation mode or map style never restarts or starts playback by itself.

### Map interludes

- Real Google map (streets, buildings, place names), never schematic with only a line.
- **Before every leg**, not only at turns: upcoming leg highlighted, "You are here / next leg / direction".
- Ordinary legs: one close zoom, about 3.5 seconds (about 2 in brief orientation mode).
- Start, real turns, landmarks, arrival: two zooms in sequence, wide view about 5 seconds, then close zoom about 8 seconds.
- Long legs: map reminder about every 300 metres.
- Street/satellite toggle in the secondary panel; "Open in Google Maps" available outside fullscreen.
- Real mini-map during Street View, tappable to enlarge; hidden when the map is already fullscreen.

### Street View anchored to walking direction

- Scene opening: still about 3.5 to 4 seconds facing the walking direction, caption "We go toward X".
- Compass always present in Street View: fixed red needle on the walking direction, current view cone, Ahead/Left/Behind/Right labels, true north.
- **360-degree turn only** at start, arrival and real landmarks: 22.5-degree steps, same direction for the whole turn, continuous monotonic angle (0, -22.5, ..., -360; never jumps that reverse the cone). Clear start signal ("Look around") and end signal ("Turn finished: back toward X"), final still facing ahead about 3.5 seconds.
- Normal turns: left, centre, right, centre, still facing ahead before and after.
- Straight stretches and ordinary legs: short glance centred on walking direction, **0 / -35 / 0 / +35 / 0 degrees**, still facing ahead at start and end.
- Full/brief orientation mode: brief shortens interludes and turns, but never removes the map before legs or the ahead anchor.

### Captions

- Essential captions (where you are, next leg, direction) **never truncated with ellipsis**, in any layout: the leg `caption` from the case file, at most 90 characters enforced by the validator, at most two wrapping lines.
- Tappable caption: compact panel with full text (leg, direction, estimated distance, note, Street View capture date), closable with one tap, also in fullscreen, without covering the whole scene.
- In fullscreen, captions are as readable as outside or more, never more cut.

### Contextual controls

- Map phase: only Play/Pause, Stay (on the map), Forward, Screen, More. "Resume" appears only after Stay and replaces Play; no duplicates.
- Street View phase: Back, Play/Pause, Forward, Around (hidden during a turn already running), Map now, Screen, More.
- **More panel**: speed, full/brief orientation, street/satellite, restart. Compact, closable, respects safe areas.
- Control bar height stable between phases; short labels with icons.
- Progress bar plus phase chips **Map, Ahead, Turn, Forward** on one line, never wrapping.
- Route selector and Outward/Return sit above the player: they are choices, not playback controls.

### Fullscreen

- Evident fullscreen button; Fullscreen API on the player container when available, expanded-viewport fallback for iOS Safari, with a visible exit.
- Portrait **and** landscape: map or scene fills the viewport, no inner framed box with margins.
- Minimal translucent overlays: thin top bar with "You are here / next leg", one compact row of contextual controls at the bottom, small compass in a corner in Street View only, safe areas respected.
- Exit returns to the page position without restarting or losing scene, direction or speed.
- Do not force orientation lock; if attempted, handle failure silently.

### Reference rhythms, normal speed

- Opening still facing ahead about 3.5 to 4 seconds; final still after turn or glance about 3.5 seconds.
- Ordinary map about 3.5 seconds; important map 5 plus 8 seconds; brief mode about 2 seconds for ordinary maps.
- Rotations in calm, constant 22.5-degree steps.
- Declare the total duration to the user when it exceeds about three minutes, offering 1.25x speed or brief mode.

## Mandatory content outside the player

- Free/mixed/paid badge coherent with the data; for mixed, where the free bays are.
- Area plus nearby references on every card, even closed.
- Restricted-zone and paid-bay rules with hours and holidays; plan B with costs.
- Sources with consultation date; Street View capture dates for car parks and main stretches, with a warning when old.
- Distance and time estimates declared as estimates, uncertain distances shown as intervals.
- Medium or low reliability shows its provenance note; conflicting destination hours show the verdict warning with days to verify and phone.

## Delivery

When the player Space is built or updated, it is presented to the user as the working Space object they can open from the message or library surface that promises it, and the builder verifies it opens before reporting it ready. Naming the Space, or pointing at a file path, is not delivery. Anything copy-ready inside it copies exactly what is shown.

## Data levels

| Field | Class | Without it |
| --- | --- | --- |
| Case data from the skill | Necessary | Nothing to render; the skill delivers in chat. |
| Saved destinations | Optional | Every case starts from the destination you name. |
| Your location | Never requested | The film starts at the car park, not at you. |

## Portability

Portability: **Muse only**. Prerequisites: Muse Spaces, map and Street View coverage for the area; where coverage is absent the skill declares it and falls back to text routes.

## Learning from corrections

Corrections about player presentation preferences are codified in local configuration, never in this template: current request first, learned rule second, default last. A one-off correction is not a permanent rule until you confirm it; every learned rule can be reviewed and undone.
