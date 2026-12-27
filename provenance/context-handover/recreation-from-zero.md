# Recreation from zero: context-handover

Executed 27 December 2026, re-executed the same day after the review-gate fixes to the validator and skill text, again after the U4 architecture refactoring, and again after the hybrid A+B structured-state implementation in CT46, in a clean temporary folder containing only this skill, copied from the working tree, plus a declared fictional configuration (quiet reporting, a fictional alarm level, announce-and-ask resume, fictional watchdog cadence and maximum armed time, and fictional durable state, ledger and expected-returns locations). The local instance, the run state, the shared core source and the rest of the repository were not consulted during the run; the generated context core copy inside the skill was the minimum available, as in a single-skill install. Golden cases are the anonymised behavioural cases in the skill's evals, derived from the specification and the local convention before this record was written. Each case was checked structurally against the shipped skill text for every logic its expectation names; the state validator was executed from the clean copy against a fictional narrative state, structured state.json, ledger and expected-returns register beside it, with no flag imposing the beside files, and exited 0 with state, structured state, expected returns and ledger valid; the context core and output quality core markers are present exactly once. Re-executed for U5 as whole-feature recreation in a clean copy: validator check green, 14 archives built, 27 behavioural cases structurally present including interaction protocol and chat naming, role_language default English with Italian declared as personal configuration, state validator exited 0.

| Golden case | Outcome |
| --- | --- |
| Green continues quietly | passed, structural |
| Yellow finishes the unit | passed, structural |
| Red stays, managed compaction | passed, structural |
| Compaction re-anchors from disk | passed, structural |
| Fresh-eyes review chat under visibility protocol | passed, structural |
| Threshold alone never opens a chat | passed, structural |
| Quota red, review intact | passed, structural |
| Unavailable meter declared | passed, structural |
| Reporting off, checkpointing on | passed, structural |
| Subagent is not fresh eyes | passed, structural |
| State validator planted defects | passed, structural and executed |
| Handoff wrap with no hard dependency | passed, structural |
| Automatic resume inside approved run | passed, structural |
| Announce-and-ask default resume | passed, structural |
| Manual resume, no watchdog | passed, structural |
| Duplicate resume claim idempotent | passed, structural |
| Expired return reconciled | passed, structural |
| Watchdog open chain and expiry | passed, structural |
| Generated core from one source | passed, structural |
| Structured state beside mandatory | passed, structural and executed |
| Decision package before architecture change | passed, structural |
| Autonomous deep dive decides | passed, structural |
| Irreversible always user | passed, structural |
| One interface, workers silent | passed, structural |
| Worker cleanup after gate | passed, structural |
| Subagents inside, fresh only independence | passed, structural |
| Chat naming multi-chat run | passed, structural |

Twenty-seven of twenty-seven golden cases passed. Limits: no live conversation, compaction, quota exhaustion, watchdog wake or fresh chat was exercised inside the clean folder; interaction rules rest on the shipped text and evals, and the validator execution used fictional state, ledger and register. That is evidence within the inventory and these golden cases, not proof that no absence exists anywhere.


## Whole-feature recreation, U5

Executed separately in a clean copy of the whole repository without
.git: validator check green, 14 archives built, 27 behavioural cases
structurally present, state validator exited 0. Declared personal configuration held outside and separate from the shipped copy: role_language set to the local language for role words there, while the shipped example in the copy keeps the English default, so validator green and personal configuration both hold. Limit declared: no
local denylist was supplied to the clean copy, so the personal-data
check was partial (email, personal paths and secret shapes only).
