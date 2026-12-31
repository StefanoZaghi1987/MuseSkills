# Validation: what is proved, what stays semantic

Read this reference when changing this skill, its declarations or its validator, and when a review asks what the checks actually prove. Validation is a narrow tripwire over enumerated surfaces, never a natural-language grammar: it proves presence, identity and cross-surface agreement inside the perimeter below, and it declares the rest as semantic residual with a review assigned, instead of claiming a proof it does not have.

```text
catalog.json declarations
  enhancers: level, phase, regime, fallback, licence, pin
  companions: role, origin, path, licence, pin, vendoring
        |  cross-checked, row by row
        v
enhancer catalogue reference (signal table, companions)
external-tools guide (counts, origins, licences, pins)
installation protocol (register, migration, refusals)
agent-behaviour guide (fragment, declared exceptions)
        |
        v
behavioural cases in evals/cases.json
semantic residual: fresh review, first use, pilot
```

## Executable checks

| Acceptance family | Executable check |
| --- | --- |
| Catalog declares the skill completely, hash current | Validator catalog check: fields, portability, dependencies, content hash against the real files |
| Enhancer declarations complete | Every enhancer on this skill carries level, phase, regime, a meaningful generic fallback, licence verified at origin and a full approved pin; a half declaration, a boolean level or a one-word fallback refuses |
| Level counts agree everywhere | Level One and Level Two counts in the catalogue headings and the external-tools guide equal the catalog counts; a level flip or a removed enhancer refuses |
| Signal table agrees with the catalog | Every table row matches its catalog entry on level, phase, regime, fallback, origin, path, licence and pin prefix; an enhancer present on one surface and absent on the other refuses |
| Companions declared, never silent | Both companions are present with role, origin, path, licence, full pin and vendoring installation, and the same licence and pin appear in the catalogue reference and the external-tools guide; removal, a changed pin or a changed licence refuses |
| Fragment protected | Canonical hash, budget guard and operative markers for the fragment, its guide section and the installation protocol; consent independent from the context convention |
| Register and migration clauses present | Installation markers for schema version 3, preserved prior state, oldest provenance, absent-key semantics and the corrupt-register stop |
| Declared exceptions closed and identical | The exception table in the guide and in this skill is row-identical, every row with a verified reason and a cost |
| No third-party content copied | No folder or file inside this skill is named for a declared enhancer or companion, and no declaration is a copied skill |
| Behavioural cases declared | The eval cases exist with unique ids, a prompt and expected behaviour, including the negative cases: specification exceeding its sheet, route deviation, dishonest combinations, planted drift, corrupt register |

## Semantic residual, with review assigned

| Residual | Why no executable check proves it | Review assigned |
| --- | --- | --- |
| Description triggers: one trigger per branch, no duplicated synonyms | Trigger quality is judgement over wording, not a pattern | Fresh review of any description change |
| Completion criteria are checkable without interpreting intentions | A marker proves presence, not clarity | Fresh review at each unit gate |
| Decision sheet covers every normative clause of a specification | Coverage is semantic; mechanical aids only prepare the map | Fresh gate reviewer, blocking finding |
| A contradiction added in prose beside intact markers | Only the enumerated contradictory formulations are tripwired; the rest is meaning | Fresh adversarial review; first-use review of an enhancer |
| Enhancer clauses beyond the extracted candidates at the approved pin | Permanent audit limit: dispositions complete on extracted candidates plus declared residual per surface | First use, any pin change on the changed delta, pilot |
| Named source-document set for companion source hashes | The set is not yet enumerated per companion; the pin proves the version meanwhile | Documentation pass before release, declared in the installation protocol and both guides |
| Behaviour follows the declaration in real work | Presence and alignment are provable; behaviour is proved by cases | Behavioural cases, then the pilot on real cases before the merge gate |

A residual is a declared boundary, not a gap to hide: when a check cannot prove a clause, the clause stays in the heart, the residual names it, and the assigned review is where it is judged. Widening a deterministic pattern until it pretends to judge meaning is refused; a narrow tripwire that catches the enumerated contradiction is kept, and its limit is stated here.
