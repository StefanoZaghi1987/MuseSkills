# Validation: what is proved, what stays semantic

Read this reference when changing this skill, its declarations or its validator, and when a review asks what the checks actually prove. Validation proves the structure of the single declaration sources and the byte identity of the marked blocks generated from them, plus protocol markers, behavioural-case form and a narrow tripwire over enumerated contradictory formulations. It is never a natural-language grammar: narrative prose outside the generated blocks and meaning itself are declared semantic residual with review assigned, instead of claiming a proof it does not have.

```text
single sources
  catalog.json: enhancers and companions, every field
  declared-exceptions reference: the closed exceptions list
  family registry in build_skills.py: this map
        |  generation, marked blocks, do not edit by hand
        v
signal table and companions in the catalogue reference
counts and companions in the external-tools guide
exceptions copy in the agent-behaviour guide, this map
        |
        v
validator: source structure, byte identity in live text,
protocol markers, behavioural cases, enumerated tripwire
prose outside the blocks: semantic residual, fresh review on diff
```

<!-- generated-declaration:validation-map:start -->
<!-- Generated from build_skills.py by build_skills.py --sync-declarations. Do not edit this block; edit the source and regenerate. -->
## Executable checks

| Acceptance family | Executable check |
| --- | --- |
| Catalog declares the skill completely, hash current | Validator catalog check: fields, portability, dependencies, content hash against the real files |
| Enhancer and companion declarations complete in the single source | Every enhancer on this skill carries level, phase, regime, artefact, signal, non-use condition, a meaningful generic fallback, a licence name and a full approved pin, and every phase-tool enhancer carries the phase-tool layer; all three companions are present with role, origin, path, licence, full pin, enumerated source documents and vendoring installation. A half declaration, a boolean level or a hollowed fallback, signal or non-use condition refuses. Verification of the licence at origin is not executable and stays residual below |
| Generated declaration blocks identical to their source | The signal table, the companion blocks, the counts block, the declared-exceptions copy and this map are generated from their single source between marked blocks; the validator requires exactly one marker pair per designated block, in live text, byte-identical to what generation produces. The live-text proof is on the designated block's own marker pair, the same proof sync applies, so a block hidden in a fence or comment beside a duplicated live copy refuses in both; the same marker-pair proof guards generated core copies. A hand edit inside a block, a source changed without regeneration, or a missing or duplicated block refuses in any Markdown form; regenerate with build_skills.py --sync-declarations. Only exact protocol markers are governed: near-marker text, a digit in the name, variant spacing or upper case, is inert and renders nothing, and a block inside a collapsible HTML element stays reachable and counts as live; neither is a hidden form this check claims to catch. Sync regenerates from a source sound enough to generate from and refuses a hidden or missing block without partial writes; full declaration validity, exact fields, full pin, licence name and install semantics, is the catalog check above, so a successful sync is never a validation pass |
| Fragment protected | Canonical hash, budget guard and operative markers for the fragment, its guide section and the installation protocol; consent independent from the context convention |
| Register and migration clauses present | Installation markers for schema version 3, preserved prior state, oldest provenance, absent-key semantics, declared local overrides reapplied and re-verified at every sync with a failed reapplication never claimed as applied, and the corrupt-register definition: invalid state values, missing or wrongly typed objects, wrongly typed record fields, never read as never proposed |
| Declared exceptions source closed | The source table in this skill sits in live text, not in a code fence or HTML comment, and carries an exception, a verified reason and a cost on every row; the guide copy is the generated block above, identical byte for byte |
| Companion source documents enumerated | Each companion declaration in catalog.json carries a non-empty source_documents list of unique relative paths inside its declared path; the generated companion blocks repeat that exact set, and the installation protocol makes those paths the exact keys of source_hashes. Whether the chosen set is semantically complete at the approved pin stays review, declared below |
| No third-party content copied | No folder or file inside this skill is named for a declared enhancer or companion; content copied under another name or pasted into a reference is semantic residual below, not claimed here |
| Behavioural cases declared | The eval cases exist with unique ids, a prompt and expected behaviour, including the negative cases: specification exceeding its sheet, route deviation, dishonest combinations, planted drift, corrupt register, the companion case where installing the execution companion does not choose the execution form, the document-companion case where accepting the source installs no enhancer and one skill keeps one installation path, and the gate cases: front-loaded questions in a non-interactive run, a waiting hard gate never approved by timeout, a recording gate inside the approved perimeter; removing a required case refuses |
| Enumerated contradictions tripwired | The enumerated contradictory formulations refuse in the raw text of exactly these governed surfaces, fenced copyable prompts included: `docs/external-tools.md`; `docs/installation.md`; `docs/agent-behaviour.md`; `README.md`; the catalog declaration texts (the role, install, fallback, signal and non-use fields of enhancers and companions); every Markdown file under `skills/workflow-orchestration/` (`.md` or `.markdown`, any case); a reformulated contradiction, and an exact formulation on a readable surface outside this set, is semantic residual below, never claimed by a wider pattern |

## Semantic residual, with review assigned

| Residual | Why no executable check proves it | Review assigned |
| --- | --- | --- |
| Description triggers: one trigger per branch, no duplicated synonyms | Trigger quality is judgement over wording, not a pattern | Fresh review of any description change |
| Completion criteria are checkable without interpreting intentions | A marker proves presence, not clarity | Fresh review at each unit gate |
| Decision sheet covers every normative clause of a specification | Coverage is semantic; mechanical aids only prepare the map | Fresh gate reviewer, blocking finding |
| Prose around the generated blocks, including a governed field repeated or a contradiction reformulated beside intact blocks | The validator proves the generated blocks and the enumerated tripwire over its named governed surfaces, not the meaning of narrative; a pin, count, licence or path repeated in prose is drift no byte check sees, and near-marker text or a block placed inside a collapsible HTML element is placement judgement on the diff, declared above. Readable surfaces outside the governed set are not scanned by the tripwire at all, exact enumerated formulations included: the guide docs/workflow-orchestration.md outside its changed-rule manifest, skills/README.md, docs/README.md, provenance/workflow-orchestration/README.md, the catalog item descriptions in catalog.json, and non-Markdown readable files inside the skill itself (`.txt`, extensionless and other non-Markdown extensions) | Fresh review of any diff touching a declaration source, the prose around its blocks or an unscanned readable surface named here; first-use review of an enhancer |
| Enhancer clauses beyond the extracted candidates at the approved pin | Permanent audit limit: dispositions complete on extracted candidates plus declared residual per surface | First use, any pin change on the changed delta, pilot |
| Licence verified at origin at the approved pin | The validator proves the licence name, the full pin, the source structure and the generated identity, not the origin itself | Inventory at declaration; first use and any pin change, before the new pin is declared |
| Third-party content copied under another name or pasted into a reference | A name check cannot prove the provenance of renamed or pasted text | Fresh review of any skill change; first-use review of an enhancer |
| Semantic completeness of the companion source-document set | Structure proves the set is enumerated, unique, relative and generated identically; it cannot prove that no other source document carries relied-on meaning at the approved pin | Fresh review at declaration and at any pin change, against the companion tree at that pin |
| Behaviour follows the declaration in real work | Presence and alignment are provable; behaviour is proved by cases | Behavioural cases and simulated tests for the form, which satisfy the merge evidence criterion by maintainer decision; then the light pilot on three real cases decides the default, with simple measures, success criteria declared before the first case and exactly one case with a real question round carrying an HTML sheet after its wake limit is re-verified, the HTML axis declared unexercised if no case has a real question round |
<!-- generated-declaration:validation-map:end -->

A residual is a declared boundary, not a gap to hide: when a check cannot prove a clause, the clause stays in the heart, the residual names it, and the assigned review is where it is judged. Widening a deterministic pattern until it pretends to judge meaning is refused; a narrow tripwire that catches the enumerated contradiction is kept, and its limit is stated here.
