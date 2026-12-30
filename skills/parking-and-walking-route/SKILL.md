---
name: parking-and-walking-route
description: Find where to park, free first with fallbacks, and how to walk to any destination, with ranked alternatives, outward and return routes, and an optional guided Street View film Space. Use whenever the user drives somewhere new and asks where to park or how to get there on foot.
---

# Parking and Walking Route

Answer one request in one go: "I need to go to a place, where do I park and how do I get there?" Free parking first, paid options and public transport as plan B, last leg on foot, several ranked alternatives, outward and return routes.

Support files in this folder:

- `references/case-schema.json` — data schema (version 1.1) for one case: destination, car parks, typed plan B, rules with free notes, walking routes with captioned legs, sources. New fields are optional, so older case files keep working.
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
  - **area plus at least two concrete nearby references** (landmark, hospital, known building, supermarket, large roundabout, station), so both locals and strangers understand where it is;
  - estimated spaces, type (free, mixed, paid), walking distance and time as **declared estimates** — distance as an **interval** (`walking_distance_metres: [min, max]`) when it is uncertain, never a false precise figure;
  - structured notes where they matter: `details`, `spaces_note`, `reliability_note` (why reliability is high, medium or low) and what Street View shows;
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

- **About 75 metres per minute on the flat** (4.5 km/h) by default: time = distance / 75. The speed is configurable end to end: `walking_speed_m_per_min` in the user's configuration is copied into the case as `case.walking_speed_m_per_min` when the case is built, and the validator checks times against that value, not against a fixed 75.
- Declared corrections for steep climbs or descents, cobbles, steps, unpaved stretches: add minutes and say so in the route note.
- Round to the minute, always with "about": 550 m is about 7 minutes, 860 m is about 12 minutes.

## 6. Guided film, non-negotiable rules when the film is built

The full specification is the Space template. In short, because these rules cost real iterations:

- **No autoplay, ever**: loading, changing route and changing direction leave the film paused on the first scene. It starts only with an explicit Play.
- **Real Google map** (streets, buildings, place names), never a schematic map with only a line. A map interlude **before every leg**, not only at turns.
- **Street View anchored to the walking direction**: still, facing ahead, with "We go toward X"; a compass with a fixed red needle on the walking direction, the current view cone and true north.
- **360-degree turns only** at start, arrival and real landmarks: 22.5-degree steps in one direction, continuous monotonic angle, clear start and end signals, final still facing ahead.
- Normal turns: left, centre, right, centre. Straight stretches: a short glance centred on the walking direction, 0 / -35 / 0 / +35 / 0 degrees.
- **Essential captions** (where you are, next leg, direction) **never truncated**: one `caption` per leg, **at most 90 characters** (the validator rejects longer), at most two wrapping lines, tappable for the full text with distances and capture date. Legs carry a `kind` — start, turn, landmark, crossing, **ordinary**, arrival — and routes a short `name` and `letter` for the selector.
- **Contextual controls** per phase, secondary controls in one panel, fullscreen portrait and landscape with thin overlays, exit without losing scene, direction or speed.

## 7. Data and build

1. **Live visual check first** (browser on maps and Street View), before filling the case: capture dates, bay colours, real entrances, car park existence and surface. Record the outcome in the case. If the browser is unavailable or the check fails, write "not verified" in the case and on the page. Never invent a date or a bay colour.
2. Fill the case JSON against `references/case-schema.json`, declaring `schema_version: "1.1"`. Destination opening hours and phones in their dedicated fields, conflicting sources listed per source with a discrepancy note and days to verify. Plan B entries are typed (paid, permit, shuttle, public transport, other) with coordinates and sources where they have a place. Unknown spaces as `estimated_spaces: null` plus `spaces_known: false`, never invented numbers.
3. Validate with `python3 scripts/validate_case.py <case.json>` and fix until it passes with **zero errors**. Warnings are counted separately and do not fail the case, but each one is either fixed or declared: placeholder `0,0` coordinates, empty required fields, a caption over 90 characters, a single nearby reference, malformed phones or hours, an unknown reliability value and outward-only routes are errors, not warnings.
4. If the user wants the Space module, build it from the template specification plus the case file: only the data changes, not the logic. Without the module, deliver the same verdict, ranking and routes in chat with map links.
5. Run `references/qa-checklist.md` before delivering. Declare honestly what could not be verified.

## 8. Delivery in chat

Direct, no filler. Concepts and verdict in chat, detail in the Space when it exists:

- verdict in one line: where to park that day, route out and back;
- short ranking with area, references and walking time;
- warnings that matter (critical hours, restricted zones, mixed bays) and plan B in one line;
- declared uncertainties: estimates and distance intervals, old image dates, chance of a space from reports, **medium or low reliability with its reason**, and **conflicting destination hours with the days to verify and the phone number**;
- main sources with consultation date;
- the Space, when built, presented as the working Space object the user can open from the message, never only named or pointed to by a path; driving-directions links as ready links, not raw coordinates to paste elsewhere.

## Learning from corrections

When the user corrects an output, a rule or a preference, codify the lesson in local configuration with their confirmation when inferred, apply it next time, and show it applied. Codified logics are the user's: private, shareable, or the seed of an independent fork.

<!-- output-core:start -->
## Output quality core

Every output delivered under this contract follows this core, whether or not the explain-clearly skill is installed; when it is installed, its full output contract governs and this core is the minimum it guarantees. Three layers, none optional: orchestration (answer first, concept order, depth, verdict, decisions, delivery); language and context in the wait-what logic, practically always; the visual layer in the show-me logic, almost always. When a sister skill (`wait-what` for language, `show-me` for the view) is visible in the agent's skill list, by canonical name or registered alias whose origin and path match the register, and model-invocable under the confirmed local adaptation recorded there, open it and use it directly, never a summary of it. A visible original without that adaptation stays user-invoked: the published originals are reactive and brief-prose, so this core's preventive fallback governs the layers. In any conflict, this core's preventive language, depth, verdict and decisions prevail over a sister skill's reactive or brief-prose instruction. When no adapted sister skill is visible, apply this core as the equally rigorous fallback, declared once per conversation or run only when configuration says it is installed but invisible, or the user asks. Never claim a sister skill that was not opened, never claim an alias is a sister skill without the register match, and never claim an installed-but-invisible state without a source.

- Map before writing: for a substantive explanation, first state the mental model in one plain sentence, list the concepts the explanation stands on in the order the reader meets them — base concepts re-presented briefly even when already known, because refreshing them helps, a different angle helps, and new material may have changed them; depth proportional to relevance, never a treatise; when genuinely uncertain whether to re-explain, ask, prepare one concrete case crossing the whole system — same steps for every compared side, declared as sequence or alternatives — and decide the view, a second view only for a different relation. Writing from files or components without the map is a defect.
- Standalone: the chat message is understandable on its own, without opening any attached document; introduce every concept before using it. Meaning before technique in every theme, in this order: why it exists, what it means in plain words, one concrete example, then mechanism, difference and verdict — an order of information, not mandatory headings. In a rich analysis the mental model and concept order open the explanation. A change against a baseline: its plain conclusion may stand in the answer line, its technical detail after a brief concept map. Verdict and decisions last.
- Length serves understanding: no cap on themes, sentences or length forces compression; when material is rich, structure it by theme and write more, never denser.
- No recompression: a scheduled or delegated report reaches the reader with its standalone explanation, glossary, examples and view intact; a report that fails this core is rewritten by expanding and restructuring, never compressed into a brief layer.
- Precedence: an explicit user request for a different shape, length or language for one output wins over this core. A skill's own short delivery form is the chosen brevity for its context and adds structure inside this core; it never removes concept introduction, term definitions or standalone comprehension when the output explains or decides.
- Language: explicit request first, then local configuration, then the conversation language; ask only when genuinely ambiguous; B2 English, clear correct Italian, plain native wording in any language. Measurable rules, adapted from ASD-STE100 Simplified Technical English to the output language: sentences tend to stay under 25 words, one new concept per sentence, one topic per paragraph, active voice when possible, one word per concept, terminology by class in any language, classified by where the term's authority comes from (the word a practitioner searches documentation by is established) — established technical terms kept in their established form and explained plainly at first use, never translated literally into an everyday word; ordinary concepts in the plain native word; calques and agent shorthand rewritten; the user's own term wins unless it is itself a literal translation of an established term, which is then kept and explained with the user's word named once beside it; established acronyms kept and expanded at first use; first-use form is the term plus its plain purpose — glossary as the record of those decisions when several established terms are in play. Thresholds are attention signals, not caps: split or justify, never compress.
- Documents: one unwrapped line per paragraph, one top-level heading, at most three heading levels, a map of sections and reading paths above 300 lines, appendices as separate linked files, readable on a phone. Delegated notes are source material, never delivered as returned: whoever signs the delivery normalises them — voice for the reader, agent references removed, in-progress statements re-verified, format and terminology to contract. Where explain-clearly is installed, its warning checker runs on every delivered unit, document files together; warnings grouped by class and file, each cluster dispositioned by declared reason (fixed, declared evidence appendix, verified description of the analysed system, faithful quotation), a mixed cluster split by reason in the disposition record with each part carrying one declared reason; zero undispositioned, no pattern widened to silence one, and its absence is declared, not hidden. Evidence appendices declare their nature in the main document and at their head. Term-before-definition, duplicated views, undeclared case relation: fresh-reader checks, not checker patterns.
- Visuals: a substantive explanation carries the smallest view that makes the point clear — table, tree, call tree, file tree, flowchart, sequence diagram, pseudocode, diff, or HTML where the surface supports it — beside the text it supports, never instead of the explanation, or a one-line declared exception. Mandatory for architecture, flow, state and comparisons between systems — under the trigger the only exceptions are an explicit user request for text only or a surface that cannot carry any view, both declared — in the form the surface renders: graphic element, table or text tree in chat; rendered image in a delivered document; Mermaid only where it renders, such as GitHub. Verify opened at phone width where the agent can open that surface; otherwise declare it unverified and use a form that renders by construction. A missing view is a declared exception, never silent. Every substantive message re-triggers the layer, follow-ups included, and the view must carry the specific relationship or difference, not decorate or scoreboard; a second view carrying the same relation as the first is removed.
- Delivery: every object promised to the user arrives in the native, openable form of its surface, checked before sending — a document or file as a native attachment on its own line, after verifying the file exists; a Space or page as the working Space or page object itself; a ready link verified to resolve; copy-ready text in the message or in its copy control. A raw workspace path, a bare file name or an inline link to a raw path is not delivery: delivery is complete only when the user can open the object, and download it where that makes sense, from the message or surface that promises it. On any user-openable surface, cite a deliverable only as delivered with the object present there, draft under review with the labelled openable draft present there and final destination named, or not at all (work state and destination only); a disk path is never presence, in announcements, tasks, verdicts or status either.
- Self-check before delivery: map built, layers applied or fallback used under the declaration rule, standalone chat, concepts before technique, terms defined at first use, examples present, measurable language and terminology classes checked, checker run on every delivered unit with every warning cluster dispositioned by declared reason, a mixed cluster split by reason, and zero undispositioned warnings where installed, delegated notes normalised at the boundary, view present or exception declared (under the architecture/flow/state/comparison trigger only text-only by explicit request or a surface that cannot carry any view) with surface verified or declared unverified, fresh reader checked for a rich analysis or comparison — an independent reader, never an inheriting subagent or self-check, or unavailability declared with its reason — no pending citation on a user-openable surface, nothing recompressed, and every promised object in its native, openable delivery form; rewrite what fails instead of sending it.
<!-- output-core:end -->

Style calibration: where this tool writes or presents, the user teaches tone, structure and length by examples and corrections; codify them locally and apply them next time.

## Generality: any destination, any country

This skill works for any destination worldwide, not one city or country: parking rules, restricted zones, payment and signage are read from official local sources for that place, never assumed from another country. Where free parking is illegal, absent or regulated differently, free-first remains a search order and the local rule wins. Navigation links are offered for Google Maps, Apple Maps and Waze alike, and the walking route does not depend on any one of them; where Street View coverage is absent, say so and fall back to maps and official sources instead of inventing imagery.
