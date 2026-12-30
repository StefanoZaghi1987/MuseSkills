## What this change does

<!-- One or two sentences, in English, no personal data. -->

## Checklist

- [ ] The procedure is generic: no personal names, places, habits, sources or data anywhere, examples and commit messages included.
- [ ] Examples are fictional or public and neutral.
- [ ] Every data field is declared necessary, optional or never requested, with zero / partial / complete data behaviour.
- [ ] Configuration is user-editable; no personal list is hard-coded.
- [ ] Portability label is honest and prerequisites are declared.
- [ ] Optional modules can be removed without breaking the skill core.
- [ ] Human README, catalog table and provenance note are updated.
- [ ] `python3 build_skills.py --check` and the tests pass locally.
- [ ] If this change touches a core or the always-on fragment, the budget guard declaration is written here per touched layer: size before __, size after __, budget before __, budget after __, estimated cost per payment __, equivalence inventory against the previous version with zero unclassified and zero weakened or lost clauses without approved, declared trade-off; no operative clause was shortened, weakened or deleted to fit a budget. (Or "no core or fragment touched".)
- [ ] Version decision stated: package and changed catalog items bumped, unchanged items keep their version, catalog hashes refreshed.
- [ ] If this change alters a rule, the changed-rule manifest is written here and carried into the release: per rule, the rule in plain words, the superseded formulations and close variants to search for, and the consumer kinds expected to carry it. The consumer scan is planned for realignment under that manifest: consumers discovered kind by kind and registered, searched, each updated or kept as a declared exception on confirmation, every expected consumer kind reconciled, none left unsearched, gate outcome favourable, behaviour proved through a consumer with side effects controlled or specifically consented. A scan with unsearched consumers stays open. Parity alone does not close a rule change.
- Changed-rule manifest (or "no rule changed"): __
- [ ] External enhancers, if any, are declared in the catalog with layer, origin, path, licence and installation, never copied into the package and never required; their published invocation mode is stated honestly, and any preventive use rests on the confirmed local adaptation, verified after installation and recorded in the register.
- [ ] Ephemeral artefacts of this change (working specification — a canonical specification under `docs/specs/` excepted — plan, run state, ledger, expected-returns register, review records) live only in their named locations on the branch and are deleted before merge, and every durable decision they carried now lives in its canonical home: provenance, `docs/decisions/`, WORKFLOW, guide or skill.

## Generalisation gate (every generalisation or recovery; otherwise state why it does not apply)

- [ ] Classified loss inventory completed against the local source, complete copy kept private next to the denylist, anonymous summary in provenance. Counts: preserved with pointer __, personal or platform excluded __, deliberate simplification with approved trade-off __, obsolete dropped __, general logic lost still to recover __, **unclassified: 0**.
- [ ] Every preserved logic points to an existing released section; every abandonment or weakened default carries the maintainer's approval, recorded here or in the linked issue.
- [ ] Equivalence evals derived from the source before generalisation, executed against the released version, outcome recorded here; or explicit waiver with reason and approval.
- [ ] Double review gate: fresh-eyes outcome recorded, and equivalence review (source, inventory, released version) outcome recorded, blocking findings fixed and re-verified or explicitly accepted.
- [ ] Recreation from zero in one shot executed in a clean environment from the released version plus declared personal configuration only, golden cases anonymised, outcome pass/fail per golden case recorded here and in provenance. The generalisation does not close until it passes.
