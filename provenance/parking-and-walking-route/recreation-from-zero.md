# Recreation from zero: parking-and-walking-route

Executed in a clean temporary folder containing only the released parking skill, the parking Space template and a declared fictional configuration (example town, free parking first, walking speed 60 metres per minute — deliberately different from the 75 default, so the configured speed is exercised). The local instance was not consulted during the run. Golden cases were derived from local behaviour and anonymised: each starts from the fictional example case shipped with the skill, with one change introduced.

| Golden case | Expected | Outcome |
| --- | --- | --- |
| Valid case using the new optional fields | Valid, zero errors, zero warnings | Pass, exit 0 |
| Leg caption of 91 characters | Rejected, caption over the 90 limit | Pass, exit 1 |
| Single nearby reference | Rejected, at least two concrete references | Pass, exit 1 |
| Placeholder 0,0 coordinates | Rejected as a placeholder | Pass, exit 1 |
| Empty required fields | Rejected, each empty field named | Pass, exit 1, three errors |
| Outward-only routes for a car park | Rejected, missing return direction | Pass, exit 1 |
| Strict fields absent (schema version, references, distance, minutes, leg kind, caption, route name and letter, plan B id and type) | Accepted for backward compatibility, every absence a counted warning | Pass, exit 0, 27 warnings |
| Verdict outward and return route ids swapped | Rejected, direction mismatch named | Pass, exit 1 |
| Non-string id (a list where an id belongs) | Clean reported error, no crash | Pass, exit 1 |
| `source_ids` as a string instead of a list | Type error, not per-character unknown sources | Pass, exit 1 |
| Configured speed 60 with coherent times | Valid against 60, not the 75 default | Pass, exit 0 |
| Configured speed 60 with an incoherent time | Rejected against the 60 model | Pass, exit 1 |

The Space template in the same clean folder was checked for the uncertainty-display rules: medium or low reliability provenance note, and the conflicting-hours verdict warning with days to verify and phone. All four text checks passed.

Result: 12 of 12 golden cases passed. This is evidence within the classified inventory and these golden cases, not proof that no absence exists anywhere: finite golden cases cannot prove a total absence, which is why inventory, equivalence review and recreation are used together. Limit, stated plainly: no live Space was built, so uncertainty display is verified as template and QA rules, not as a rendered page.
