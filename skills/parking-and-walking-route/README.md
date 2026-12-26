# parking-and-walking-route

Where to park, free first, and how to walk to any destination: ranked alternatives, outward and return routes, honest warnings, and an optional guided Street View film you can watch before leaving.

## How it works

```mermaid
flowchart TD
    A[Destination, day, arrival time, direction] --> B[Research: official sources first]
    B --> C[Live visual check: bays, entrances, image dates]
    C --> D[Ranked car parks: free, mixed, paid]
    D --> E[Verdict for the specific day plus plan B]
    E --> F[Walking routes, outward and return]
    F --> G[Optional Space with guided film]
```

Free parking is researched first from official sources, then checked on the map and Street View: real entrances, bay colours, capture dates. Every car park is classified free, mixed or paid, with area, nearby references, estimated spaces, walking time and one main warning. When a municipality publishes no parking list, a declared fallback hierarchy applies and every key fact carries a reliability level. Walking times use a realistic model, about 75 metres per minute by default and adjustable in configuration for mobility, pushchairs or steep ground — the configured speed is copied into the case file and the validator checks against it — never routing-engine times. Estimated geometry is declared, never presented as verified. The case validator is strict where it matters: placeholder coordinates, empty required fields, captions over 90 characters, a single nearby reference, malformed phones or hours and outward-only routes are errors; uncertainty stays visible, with a provenance note on medium or low reliability and a verdict warning when destination hours conflict between sources.


Output follows the shared output quality core: understandable on its own, concepts before technique, declared language, readable documents; the full contract lives in explain-clearly when installed.

## Data levels

| Field | Class | Without it |
| --- | --- | --- |
| Destination, day, arrival direction | Necessary | Asked on the spot; the skill works with zero stored data. |
| Arrival time, maximum walk, constraints | Optional | Sensible assumptions are declared and the ranking notes them. |
| Home area, saved destinations, preferences | Optional | Nothing is reused between cases; each case starts fresh. |

Configuration lives in your instance, never in this repository. See `config.example.json` for the shape; every field is optional and editable at any time.

## Portability

Portability: **Muse only** for the Space template player module; **portable core** for the research, ranking and route logic. Prerequisites for the full experience: web research, maps and Street View access in the browser. Without the Space module, the same verdict, ranking and routes arrive in chat with driving-directions links for Google Maps, Apple Maps and Waze.

## Example

"I drive to the library on Monday at 09:00 from the north. Where do I park?" You get the verdict in one line, four to six ranked car parks with area and walking time, the warnings that matter that day, plan B in one line, and, if you installed the module, a Space where you watch the walk before leaving: map before every leg, Street View facing your walking direction, no autoplay.
