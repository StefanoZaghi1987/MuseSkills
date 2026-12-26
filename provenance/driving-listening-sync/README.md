# Provenance: driving-listening-sync

The scheduled half of the driving-listening queue: sources are fetched and reported per source, so a silent failure is visible instead of a queue that quietly stops growing.

## Generalisation inventory

Anonymous summary of the classified inventory for this item, recorded with the driving-listening recovery. Counts cover the units that differed between the local instance and the released recipe.

- Preserved with pointer: 7
- Personal or platform, excluded: 2
- Deliberate simplification, approved trade-off: 2
- Obsolete, dropped: 2
- General logic lost, still to recover: 0
- Unclassified: 0
- Recreation from zero: passed, 12 of 12 golden cases for the driving-listening set (recorded in the queue provenance)

Preserved: scheduled fetch through the fallback chain; per-source new and filtered counts by kind, language, topic and backlog; both primary and fallback errors with recovered-fallback provenance and explicitly absent dates; silence when nothing changed; failure reported once; the ledger never marks anything listened; idempotent outcome recording. Personal or platform, excluded: real cadence and departure values; real sources. Deliberate simplifications: the automation as an optional module; the later-writer rule declared instead of locking. Obsolete, dropped: a generic report without filter or provenance detail; a recovered fallback presented as if the primary feed had succeeded. Limit: no live scheduled job was run in this recovery; behaviour is verified as recipe rules plus the shared scripts.
