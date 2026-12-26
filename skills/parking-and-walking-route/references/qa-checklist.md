# Pre-delivery QA checklist

Run all of it before delivering a case. If a point cannot be verified, declare it to the user instead of passing it as done.

## Data and research

- [ ] Case JSON matches `case-schema.json`; `scripts/validate_case.py` passes.
- [ ] Free parking researched first on official sources, with capacity and rules when available.
- [ ] Every car park classified free / mixed / paid; no paid bay in paid hours presented as free.
- [ ] Coordinates verified on the map: real parking point, entrances and one-way streets coherent.
- [ ] Area plus two to four concrete nearby references per car park.
- [ ] Chance of a space reasoned (capacity, critical hours, schools, events) and presented as an estimate, not live data.
- [ ] Restricted zones, paid-bay hours and tariffs, holidays verified at the request date.
- [ ] Arrival side considered in the ranking.
- [ ] Plan B present: nearby paid parking with tariff, permits, shuttles or transport where they exist.
- [ ] Sources cited with consultation date; discrepancies declared.
- [ ] No municipal list: fallback hierarchy applied and reliability marked per key fact, cross-checked where possible.
- [ ] Spaces: a number only from a source; unknown as null plus spaces_known false.
- [ ] Destination hours and phone in their fields; conflicting sources listed per source.
- [ ] Live visual check done (capture dates, bay colours, entrances, existence), or "not verified" declared in the case and on the page.

## Routes

- [ ] Several ranked alternatives, not only the best; discarded options declared with reasons.
- [ ] Outward and return for every recommended route; sensible variants per car park.
- [ ] Real street geometry, no straight-line interpolation between distant legs.
- [ ] Non-routable crossings and implausible detours caught: manual legs declared as estimated, or route excluded from the film with a warning.
- [ ] Ahead direction of every scene is the bearing along the street, verified on the return too.
- [ ] Distances and times declared as estimates; times from the 75 m/min model, corrections declared.
- [ ] Street View capture dates verified; warning when old or unverifiable.

## Film (Space module)

- [ ] No autoplay anywhere; explicit Play only.
- [ ] Real map before every leg; two zooms at start, real turns, landmarks, arrival.
- [ ] Still facing the walking direction at scene start and after turns; compass red needle fixed on walking direction.
- [ ] 360-degree turns only at start, arrival and landmarks; 22.5-degree steps, one direction, monotonic angle.
- [ ] Straight-stretch glance 0 / -35 / 0 / +35 / 0 centred on walking direction.
- [ ] Captions never truncated, at most two lines, tappable for full text with capture date.
- [ ] Contextual controls per phase; secondary controls in one panel; no duplicate buttons.
- [ ] Progress bar and phase chips on one line.
- [ ] Fullscreen portrait and landscape: scene dominant, thin overlays, exit without losing scene.
- [ ] Total film duration known; over about three minutes, declared with faster alternatives.

## Interface and delivery

- [ ] First screen is the practical verdict plus a paused "Watch the film" button.
- [ ] Routes grouped by starting car park; outward/return clear.
- [ ] Expandable car park cards with badge, warning and three driving-directions links.
- [ ] Mobile width: no horizontal overflow, no overlapped or cut text, tappable buttons.
- [ ] Chat delivery: one-line verdict, short ranking, main warnings, plan B in one line, declared uncertainties, main sources with dates.
- [ ] The Space, when built, is presented as the working Space object and verified to open; naming it or pointing at a path is not delivery. Driving-directions links are ready links.
