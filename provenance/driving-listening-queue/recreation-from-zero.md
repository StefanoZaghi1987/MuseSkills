# Recreation from zero: driving-listening-queue

Executed in a clean temporary folder containing only the recovery-branch driving-listening skill, the Space button template, the sync automation recipe and a declared fictional configuration. The local instance was not consulted during the run. Golden cases were derived from local behaviour and anonymised; network failures and the playlist redirect were mocked, so no platform was called.

| Golden case | Expected | Outcome |
| --- | --- | --- |
| New item, older in-progress and pending items, same priority | Newest first; no state precedence; reserves in order | Pass |
| Reserves and backlog remainder | Reserves capped; remainder counted per source | Pass |
| Feed failure with channel handle | Recovered from channel tabs, provenance marked, date absent, age text kept, primary error declared | Pass |
| Feed and fallback both fail | Source in error, both errors declared | Pass |
| Wrong kind, wrong language, off-topic item, duplicate | Each exclusion counted; duplicate flagged after reserves | Pass |
| Unknown date and unknown duration | Queue built, labelled partial, unknowns counted, nothing guessed | Pass |
| 62 video items for one playlist link | Link capped at 50, 12 omitted named, redirect with `list=` verifies | Pass |
| Mixing weights 2 to 1 | Priorities interleaved in ratio inside one platform | Pass |
| First episode covers the sized budget | Trip-filling episode alone, no fillers | Pass |
| Fallback speed and free-plan checklist | Fallback speed before departure, advertisements and background limits declared, remote-start prerequisite stated | Pass |
| Language and helper discovery | Language reaches headers; declared helper path wins | Pass |
| Skill, Space and sync texts | Fallback, provenance, both errors and partial coverage declared consistently | Pass |

Result: 12 of 12 golden cases passed. This is evidence within the classified inventory and these golden cases, not proof that no absence exists anywhere. Limits, stated plainly: platform calls were mocked, so live feed and tab page shapes were not re-verified in this run; no live Space was built, so button behaviour is verified as template rules.
