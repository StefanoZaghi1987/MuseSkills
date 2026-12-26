# Provenance: voice-note-processor

The scheduled half of the voice-note inbox: pending items are transcribed, analysed and registered without being asked each time, and silence means nothing is waiting.

## Generalisation inventory

Anonymous summary of the classified inventory for this item. The private inventory lists every unit with its pointer. The counts below are exactly the units in that list, grouped by class. A unit is one behaviour, rule or mechanism that differed between the local instance and the released version. Hardening added later by review, with no local counterpart, is listed separately in the private inventory and is not counted here.

- Preserved with pointer: 13
- Personal or platform, excluded: 2
- Deliberate simplification, approved trade-off: 2
- Obsolete, dropped: 2
- General logic lost, still to recover: 0
- Unclassified: 0
- Recreation from zero: passed, structural only for this item. The shared run is recorded in provenance/voice-note-inbox/recreation-from-zero.md; its processor case (old-schema escalation) passed against this recipe text, and the pending queue it works was executed through the skill scripts. No scheduled job was run live, so cadence behaviour is not claimed as passed live.

The 13 preserved units: scheduled pending checks without a chat nudge; silence when nothing pending; processing of forwarded notes, regeneration, cleaning and recorded replies; the card as completion report; failed items staying pending with error and retry; inbox-only privacy; configurable cadence and summaries; removal leaving skill and Space working; per-item idempotency; a lock against overlap; bounded retries; the shared manual pending-recovery fallback; the register schema check before writing.

Deliberately left out, by class.

Personal or platform, correctly excluded: personal cadence and summary values; live pending items.

Deliberate simplifications, approved trade-offs: an optional module over the skill core; a declared default interval instead of a personal cadence.

Obsolete, correctly dropped: dependence on a chat nudge to start processing; marking incomplete work processed or dropping it silently.
