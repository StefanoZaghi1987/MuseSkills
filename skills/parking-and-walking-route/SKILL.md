---
name: parking-and-walking-route
description: Find where to park, free first with fallbacks, and how to walk to any destination, with ranked alternatives, outward and return routes, and an optional guided Street View film Space. Use whenever the user drives somewhere new and asks where to park or how to get there on foot.
---

# Parking and Walking Route

Answer one request in one go: "I need to go to a place, where do I park and how do I get there?" Free parking first, paid options and public transport as plan B, last leg on foot, several ranked alternatives, outward and return routes.

Support files in this folder:

- `references/case-schema.json` — data schema for one case: destination, car parks, plan B, rules, walking routes with legs, sources.
- `references/qa-checklist.md` — pre-delivery checklist, always run it.
- `examples/example-case.json` — a filled fictional example that matches the schema.
- `scripts/validate_case.py` — lightweight validator for a case file.
- The optional Space player is specified in `../../spaces/parking-route-player/README.md` in this repository. Only the data changes between cases, never the logic.

## Scope

- **Free parking first.** Paid parking, permits, shuttles and public transport are plan B.
- Last leg **on foot**, with route variants outward and return.
- Do not promise real-time space availability. It is a reasoned probability, not live data, unless a verified live source says otherwise.

## 1. Minimum input

You need: destination (address or point of interest), day and arrival time, direction or origin of arrival by car, maximum acceptable walk, constraints (tall or long car, EV, disability, heavy luggage, children).

- Reuse what memory and context already hold (home, work, car, preferences, saved destinations) without making the user repeat it. This is the complete-data level; the skill also works with zero data, asking on the spot.
- Ask only what is missing **and changes the result**, for example arrival time when free spaces fill early. If a missing detail is not decisive, declare the assumption and move on.
- A recurring destination can reuse and update its case instead of starting again. Always re-verify data at the date of the request: tariffs, zones and roadworks change.

## 2. Research, in this order

1. **Free parking from official sources**: municipality, operator, owning body, university, hospital, venue. Capacity, rules, hours, time limits.
2. **Map and Street View check**: does the car park really exist there? White, blue or mixed bays? Real entrances, one-way streets, barriers, height limits? Coordinates of the parking point, not only of the street.
3. **Chance of finding a space**: reviews, local reports, critical hours. Separate verified facts from reports.
4. **Plan B**: nearby paid parking with tariff, resident or employee permits (daily cost versus subscription: for a few days a month, daily almost always wins), shuttles, useful public transport stops for the last leg.

Honesty rules on cost:

- Never present paid bays that are free out of hours as "free" when the stay is in paid hours.
- Classify every car park as **free**, **mixed** or **paid**, and say so in the badge. For mixed, say where the free bays are.
- When a secondary source contradicts the official one, the official one wins and the discrepancy is declared.

Fallback hierarchy when the municipality publishes **no parking list**. Use this order and declare where each key fact comes from:

1. **Municipal acts** (tariff and restricted-zone resolutions, ordinances): they prove payment, zones and rules even without a list.
2. **Tourist office**: visitor lists and guidance.
3. **Car park operator**: structure tariffs and hours.
4. **Map listings**: existence, coordinates, entrances; bay colour must be checked visually.
5. **Updated local guides**: reasoned lists, to cross-check.
6. **Reviews**: only chance of a space, conditions and indicative capacity.

Every key fact from a secondary source carries a **reliability level** (high, medium, low) in the case file and, where possible, a second independent source. A "free" claim from a single review is low reliability and is presented as such.

## 3. Mandatory checks

Before ranking, for every case:

- **Restricted traffic zones**: hours, days, exemptions, camera gates on the driving route to the car park, not only around the destination.
- **Paid bays**: paid hours and days, public holidays and local patron day, hourly tariff.
- **Exceptional demand**: schools open or closed, events, market day, matches, fairs, roadworks that remove spaces or close streets.
- **Arrival side**: a car park on the side you arrive from beats an equivalent one across the centre, because it avoids circling and crossing restricted zones.
- **Walking route**: pavements, crossings, evening lighting, isolated stretches, climbs, accessibility when relevant.
- **Street View capture dates** per stretch: verified and declared. If old (over about four years) or unverifiable, warn that the street may have changed. If Street View is missing, say so and use maps and photos.

Outside the country whose rules you know, adapt sources and rules to the place: congestion charges, resident permits, park-and-ride, seasonal bans. Never assume one country's model.

## 4. Ranking and verdict

- Present **several ranked alternatives**, typically four to six, never only the best.
- Ranking criteria, in practical order: chance of a space at arrival time, walking time, driving convenience from the arrival side, cost, route safety and lighting, ease of orientation.
- **Practical verdict for the specific day**: which car park to try first that day at that hour, which route out and which back, and what to do if it is full, plan B in one line.
- Every car park carries:
  - **area plus concrete nearby references** (landmark, hospital, known building, supermarket, large roundabout, station), so both locals and strangers understand where it is;
  - estimated spaces, type (free, mixed, paid), walking distance and time as **declared estimates**;
  - the **main warning** in one line, for example "free bays fill early" or "entrance from the side street";
  - **driving directions links** to the car park coordinates:
    - Google Maps: `https://www.google.com/maps/dir/?api=1&destination=LAT,LON&travelmode=driving`
    - Apple Maps: `https://maps.apple.com/?daddr=LAT,LON&dirflg=d`
    - Waze: `https://waze.com/ul?ll=LAT,LON&navigate=yes`
- Explicitly discard free car parks that are too far or impractical, saying why, instead of ignoring them silently.

## 5. Walking routes

- Several variants per car park when it makes sense, for example a known main street versus a quiet street, and a different return route to learn two directions.
- Always **outward and return**.
- **Real street geometry** from pedestrian routing. Never straight-line interpolated points between distant legs: the panorama snaps to a side street and the glance looks sideways. This is the bug not to repeat.
- Legs at real turns and landmarks, with coordinates. The "ahead" direction of each scene is the bearing toward the next leg along the street.
- Distances and times as estimates, with the method declared when approximate.

**Non-routable pedestrian crossings.** When routing does not connect a real pedestrian crossing, or produces an implausible detour (over about twice the direct distance), do not use it. Two options, in order:

1. Build the route from **manual legs verified on the map** (entry, crossing, exit, real turns), declaring estimated geometry in the case file and what must be confirmed on site.
2. If manual legs are not reliable either, **exclude the route from the film** while keeping it in the ranking with an explicit warning.

Never present estimated geometry as verified, on the page or in chat.

**Walking time model.** Do not use routing-engine walking times; they assume near-cycling speed. Distance comes from routing or manual legs, time from this model:

- **About 75 metres per minute on the flat** (4.5 km/h): time = distance / 75.
- Declared corrections for steep climbs or descents, cobbles, steps, unpaved stretches: add minutes and say so in the route note.
- Round to the minute, always with "about": 550 m is about 7 minutes, 860 m is about 12 minutes.

## 6. Guided film, non-negotiable rules

The full specification is the Space template. In short, because these rules cost real iterations:

- **No autoplay, ever**: loading, changing route and changing direction leave the film paused on the first scene. It starts only with an explicit Play.
- **Real Google map** (streets, buildings, place names), never a schematic map with only a line. A map interlude **before every leg**, not only at turns.
- **Street View anchored to the walking direction**: still, facing ahead, with "We go toward X"; a compass with a fixed red needle on the walking direction, the current view cone and true north.
- **360-degree turns only** at start, arrival and real landmarks: 22.5-degree steps in one direction, continuous monotonic angle, clear start and end signals, final still facing ahead.
- Normal turns: left, centre, right, centre. Straight stretches: a short glance centred on the walking direction, 0 / -35 / 0 / +35 / 0 degrees.
- **Essential captions** (where you are, next leg, direction) **never truncated**: short text at the source, at most two wrapping lines, tappable for the full text with distances and capture date.
- **Contextual controls** per phase, secondary controls in one panel, fullscreen portrait and landscape with thin overlays, exit without losing scene, direction or speed.

## 7. Data and build

1. **Live visual check first** (browser on maps and Street View), before filling the case: capture dates, bay colours, real entrances, car park existence and surface. Record the outcome in the case. If the browser is unavailable or the check fails, write "not verified" in the case and on the page. Never invent a date or a bay colour.
2. Fill the case JSON against `references/case-schema.json`. Destination opening hours and phone in their dedicated fields, conflicting sources listed per source. Unknown spaces as `estimated_spaces: null` plus `spaces_known: false`, never invented numbers.
3. Validate with `python3 scripts/validate_case.py <case.json>` and fix until it passes.
4. If the user wants the Space module, build it from the template specification plus the case file: only the data changes, not the logic. Without the module, deliver the same verdict, ranking and routes in chat with map links.
5. Run `references/qa-checklist.md` before delivering. Declare honestly what could not be verified.

## 8. Delivery in chat

Direct, no filler. Concepts and verdict in chat, detail in the Space when it exists:

- verdict in one line: where to park that day, route out and back;
- short ranking with area, references and walking time;
- warnings that matter (critical hours, restricted zones, mixed bays) and plan B in one line;
- declared uncertainties: estimates, old image dates, chance of a space from reports;
- main sources with consultation date;
- the Space, when built, presented as the working Space object the user can open from the message, never only named or pointed to by a path; driving-directions links as ready links, not raw coordinates to paste elsewhere.

## Learning from corrections

When the user corrects an output, a rule or a preference, codify the lesson in local configuration with their confirmation when inferred, apply it next time, and show it applied. Codified logics are the user's: private, shareable, or the seed of an independent fork.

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

## Generality: any destination, any country

This skill works for any destination worldwide, not one city or country: parking rules, restricted zones, payment and signage are read from official local sources for that place, never assumed from another country. Where free parking is illegal, absent or regulated differently, free-first remains a search order and the local rule wins. Navigation links are offered for Google Maps, Apple Maps and Waze alike, and the walking route does not depend on any one of them; where Street View coverage is absent, say so and fall back to maps and official sources instead of inventing imagery.
