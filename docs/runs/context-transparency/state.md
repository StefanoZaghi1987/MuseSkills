# State: context-transparency
<!-- structured-state:start -->
Generated from state.json: run=open; units=S0=done,P0=done,U1=done,U2=done,U3=done,U4=done,U5=done,U6=done; approvals_given=["F/D single source generated copies absence claim withdrawn", "hybrid A+B structured state slim validator declared residuals", "autonomous proceed to the end of the development", "pull request after U6 gate"]; approvals_still_required=["merge", "tag", "release"]; resume={"approval_scope": "none", "claim": "none", "policy": "announce-and-ask", "register": "expected-returns.json", "trigger": "PR created, or maintainer asks to continue", "watchdog": "disarmed"}; next_step="Commit push and authorised PR; merge tag release separate explicit gates."; open_returns=["report-to-ct04"].
<!-- structured-state:end -->

Updated: 27 December 2026, U1-U6 done; CT75 gate passed, commit push authorised PR next · Plan: `docs/context-transparency-plan.md` · Specification: `docs/context-transparency-spec.md` · Branch: `feat/context-transparency`

**Run:** open

**Scope:** the Muse-native operational layer only: measure and report context, quota and subagent work as three distinct meters, checkpoint canonical state on disk, record the resume contract and expected returns, stay in the conversation with managed compaction by default, and hand over to a fresh chat only where the decision test passes and under the visibility protocol. It does not duplicate the sibling method or vendored-skill repositories named in the specification. An estimate is never presented as exact, and no per-subagent token count is claimed unless the harness exposes one.


**Last verified commit:** none yet, specification, plan and this state are uncommitted on the branch · **Next step:** Commit push and authorised PR; merge tag release separate explicit gates.

**Working tree now:** branch `feat/context-transparency`, uncommitted U1-U6, no commit push or pull request yet.

## Units

States: not started, in progress, blocked, failed, done. "Done" needs a check result.

| Unit | State | Check result, commit, and review if asked |
|---|---|---|
| S0 specification | done | Approved by the maintainer on 27 December 2026, recommendations adopted as decisions |
| P0 implementation plan | done | Approved by the maintainer on 27 December 2026; start immediately, quota reset not a constraint |
| U1 capability tests | done | Test record below, 27 December 2026: side-chat context meter and quota reading verified, fresh-chat hand-over and subagent report return verified, subagent context meter unavailable, main-chat meter not evidenced in this unit |
| U2 | done | gate passed |
| U3 | done | gate passed |
| U4 context core in designated skills | done | CT53 gate passed, 266 tests then |
| U5 behavioural cases, loss inventory, recreation | done | 27 cases, inventory preserved 38, recreation 27 of 27, CT64 gate passed |
| U6 final audit, review, PR | done | CT75 gate passed, PR next |

**Final review:** CT75 gate passed

## U1 capability test record

Each capability is marked verified, limited or unavailable, with its evidence. Anything the harness cannot do is declared, not simulated.

| Capability | Status | Evidence and limit |
|---|---|---|
| Fresh side chat created with a state pointer | verified, limited | This unit ran in a fresh side chat that received pointers to this state, the plan and the specification, plus the U1 assignment, without the previous conversation. The creation action itself was performed by the coordinator chat, so this unit evidences receipt and use, not the creation call |
| Restart test | limited | From the three files the fresh chat could state what is done, what follows, which decisions are taken and which rules hold. It was not a pure state-alone trial: the assignment required reading plan and specification as well, and a standing memory lookup ran in parallel, though no answer rested on it. Before this update the state alone lacked scope, the governing rules, working-tree state and meter readings; those are now recorded here so the next restart can be tested from state alone |
| Context meter in a side chat | verified, estimate only | Baseline of this fresh chat, read before the heavy file reads: an estimated 81,500 tokens of a 350,000-token window, 23 percent of the window and about 30 percent of the 272,000-token compaction trigger. End of unit, read after the subagent report returned and before this state update and the closing report: an estimated 97,458 tokens, 28 percent of the window and about 36 percent of the trigger, growth of about 15,958 estimated tokens. Both readings are estimates: the meter reported its source as estimate and no exact current-input count, so neither value is exact. Window and trigger are the harness-reported constants. No compaction occurred |
| Context meter in the main chat | not evidenced | No main-chat reading was taken or recorded in U1. The coordinator context being in yellow when the unit started is a colour report, not a meter reading, and is not claimed as verification. Verify at the first U2 measurement point if the coordinator runs there |
| Plan quota meter | verified | A quota reading succeeded in this side chat. Its values are personal and are deliberately not recorded in this public repository; only the success of the reading is evidence here |
| Subagent report return | verified | One minimal subagent was spawned with a single-measurement brief and its one-line report returned to this chat |
| Subagent inheritance and its context meter | unavailable | The subagent reported that the context-meter tool is not available to it, so its context tokens, window and compaction trigger could not be read and no comparison with the parent readings above was possible. Inheritance is therefore not measured by this probe, and no exact per-subagent token count is exposed to report. Design must not assume a subagent can self-measure |

## Decisions taken

Adopted as decisions when the specification was approved; revisit only on new evidence, for example measured runs.

| Decision | Reason | If it is wrong |
|---|---|---|
| Skill name `context-handover` | Clear, searchable, distinct from the imported `handoff` it wraps | Rename before first release; catalog id changes |
| Watchdog recipe and display deferred; watchdog contract codified | Core must prove itself in real use first; polling can go stale, wake falsely or miss its slot, there is no quota event and missed runs are not recovered. The resume contract and expected-returns register are codified now so the later recipe has a contract to obey | Add the recipe as a later coherent change with its own capability test |
| Provisional alarm near 200,000 absolute tokens | Follows the sibling method; no measured basis yet for another value | Adjust from ledger measures after real runs |
| Review is a quality gate, never cut for context or quota; fresh review means a fresh chat at the unit boundary, standard subagent checks inside the unit; quota never cuts scope or quality | Maintainer corrections 27 December 2026 after U2 closed on self-review alone, refined the same day: cutting review, scope, quality or subagents for meter comfort is refused. Warn before starting if quota may not cover work plus required review, the maintainer decides whether to proceed, then checkpoint state at a stable point, stop before exhaustion and resume after the reset. A subagent inherits the coordinator conversation and no clean or reduced-context launch exists, so it is never fresh eyes, but inside a unit it remains the standard check mechanism; the fresh chat implements the reviewer-without-author's-context definition at the boundary and pays baseline plus pointers, with context missing from files surfacing as a finding. Small planned unit at its boundary, or task with complete pointers, one fresh reviewer, small autonomous tasks following the standard method unless declared risk asks for the gate, unit group or whole development code-review-and-quality, pre-merge multi-level including adversarial, another complete fresh round after substantive fixes | If the harness gains clean-context subagents, re-test inheritance and staffing; the gate itself does not move |
| Convention fragment is validator-enforced documentation, not a catalog item | The catalog types are skill, Space template and automation; a new item would force a generalisation inventory with recreation-from-zero passed before U5 can honestly record it. The output-quality guardrail already lives the same way in `docs/agent-behaviour.md` | If selective install must version and sync the fragment as an item, add a convention catalog type in a later coherent change with its provenance and recreation record |
| Staying with managed compaction is the default; fresh chat by decision test and visibility protocol | Maintainer correction 27 December 2026 after the U1, U2, review and fixes chats: a new conversation appearing without a visible explanation of why it exists, which conversation it continues and where the result returns is confusing, and fresh chats must earn their place. Compaction solves volume in place, its silent-loss weakness answered by checkpointing before and re-anchoring after; a fresh chat solves pollution and independence at baseline, continuity and fragmentation cost. Codified the same night in specification, guide, plan, fragment, validator markers and this state, on the maintainer's approval | If real use shows managed compaction losing decisions despite checkpoint and re-anchoring, or the visibility protocol failing to keep the user oriented, revisit the decision test with that evidence |
| Designated long-work skills for the context core are context-handover plus quiet-autonomous-work, verify-codified-routine and repository-analysis | Criterion: the normal run is an open-ended work process across phases, sources or repositories, with decisions, approvals or a review gate carried across boundaries. Bounded single-deliverable skills are covered by the always-on convention, and a core in them would be paid on every invocation for a boundary their normal run does not cross. The validator forbids a marked core block in a non-designated skill and makes no semantic absence promise elsewhere, so widening the designated set is a conscious decision against the criterion, with the catalog enhancement, never drift | If real use shows a bounded skill repeatedly crossing unit boundaries or compaction mid-run, designate it in the same conscious way; if a designated skill proves bounded in practice, remove it and its enhancement together |
| Context core architecture: one editable source, generated copies, absence claim withdrawn | Maintainer approval 27 December 2026 after CT07–CT17 repeatedly proved the declared exactly-once-anywhere semantic absence claim broader than any decidable validator protection: `shared/context-core.md` is the one editable source, `--sync-cores` materialises byte-identical generated copies in the designated skills in authoring so a hand-copied folder, single zip or another harness carries the minimum, the validator proves source, budget, hash, marker, byte-identity, marked-block, pointer and catalog properties only, and a reformatted copy elsewhere is a quotation or drift to correct in review. Context-handover remains an optional enhancer, never a hard dependency; the generic core registry leaves output-core migration as declared debt | If generated copies drift in practice despite the generator and validator, revisit distribution, not the withdrawn semantic claim |
| Chat naming | done | CT60 gate passed, role_language configuration |

| Two-recurrence rule adopted as a general gate rule | Coordination decision 27 December 2026 under the maintainer autonomy grant: when the same finding class fails a gate twice with ordinary variants, the next step is a decision on claim or architecture, not another local fix. Codify in specification, guide and U5 cases after the U4 gate, together with chat naming | If a class recurs because the claim was already decided and only implementation lagged, record that distinction instead of reopening the claim |
| Shared live-text and governed-values definition stays inside U4 | Coordination decision 27 December 2026: the definition, surface inventories and shared cases are U4 work in progress; no separate post-gate unit if CT28 or the next round closes it by construction | If the gate keeps failing on the definition itself, decide claim or architecture under the two-recurrence rule |
| Output-core migration to the generic registry is post-release debt | Coordination decision 27 December 2026: declared debt with its moment after the release, its own unit, not inside U4 or U5 | If a second core appears before the release, migrate then instead |
| Watchdog recipe deferred until real use | Coordination decision 27 December 2026: the coded contract stays; the recipe waits until the register in real use shows honoured expiries and a real case to intercept | A real missed expiry is the trigger to build it |
| Short gate-report form | Coordination decision 27 December 2026: outcome, class and next step in one line before the detail, codified with chat naming on the surfaces, outcome class next step | If the short form hides a decision the maintainer must take, the detail leads instead |
| Lightened state at U4 closure | Coordination decision 27 December 2026: the U4 chronicle moves to the ledger at U4 closure, the unit row keeps current state and last check only; one state writer at a time, coordination records | If the ledger proves harder to audit than the state row, revisit with that evidence |

## Open questions

| Question | Options, recommended first | Blocks |
|---|---|---|
| None | | |

## Approvals

- Given: F/D single source generated copies absence claim withdrawn; hybrid A+B structured state slim validator declared residuals; autonomous proceed to the end of the development; pull request after U6 gate
- Still required: merge; tag; release

## Resume contract

- Policy: announce-and-ask
- Approval scope: none
- Trigger: PR created, or maintainer asks to continue
- Register: expected-returns.json
- Watchdog: disarmed
- Claim: none

## Expected returns

- Register: expected-returns.json
- Open entries: 1
- Open ids: report-to-ct04

## Rules that hold

- The maintainer approves the plan, each pull request, the merge and the release as separate gates. No commit, push, pull request, merge, tag or release without the maintainer's explicit approval for that action.
- Default is staying in the conversation with managed compaction: checkpoint canonical state at unit boundaries and at yellow, re-anchor from disk after a detected compaction and declare what rests only on the summary. A fresh chat only where the decision test passes (fresh-eyes review, substantial planned unit with verified state inside an approved run, demonstrated pollution or subject change, real parallelism), never for a numeric threshold alone and never silently, always under the visibility protocol: announced in the origin chat, first user-visible message in the new chat naming the origin and purpose, distinguishable title, report returned to origin. State is updated at every unit boundary, decision, concluded failed attempt and approval, before the work that depends on it.
- Context, quota and subagent contexts are three different meters and are never conflated. Yellow finishes the current unit, starts no large new phase without telling the maintainer, and checkpoints state; red reaches a stable point, verifies, writes state, and stays in the conversation managing compaction, a fresh chat only if the decision test passes and under the visibility protocol; quota red warns before starting if quota may not cover work plus required review, the maintainer decides, and scope, quality, subagents and review are never cut: checkpoint state at a stable point, record the resume contract and expected returns, stop before exhaustion, and resume after the reset under that contract: automatic only inside an approved run, announce-and-ask by default, manual when declared, with an idempotent claim and expired returns reconciled. Review is a quality gate: fresh reviewers in fresh chats with pointers at unit boundaries, standard subagent checks inside units, staffed by unit size up to multi-level pre-merge review including adversarial; if the required review cannot run yet, the unit is not done, and self-review never substitutes.
- Nothing personal enters the repository: no names, paths, quota values or conversation content, only general logics and anonymised cases.
- Test first where a test can show the change; where it cannot, this file says why. Choices that change the plan, a public interface or stored data stop and ask.

## Checks not run and refused actions

- No commit, push or pull request yet: each needs the maintainer's explicit approval.
- Main-chat context-meter reading not run in U1, as recorded in the test record.
- Repository validator run locally on 27 December 2026 (U1 and U2) and failed only on the worktree `.git` file, which contains a personal absolute path by construction; no new or modified file was flagged. Re-run in a normal clone before the pull request.
- Whether an agent actually follows the always-on convention is behavioural and not mechanically validatable; the validator proves the fragment and context-core source are unchanged against their canonical hashes, generated copies are byte-identical to the one editable source, the guide and installation logics are present, and no known cut-under-pressure formulation survives in the governed documents. It makes no semantic promise of absence anywhere and cannot prove the absence of an added negation outside the hashed fragment and core source; the guide declares those limits instead of simulating enforcement. The watchdog recipe is not run or shipped in U4; only its contract is codified.

## Minor findings

- A subagent cannot read its own context meter in this harness; see the U1 test record.
- The pre-U1 state file was not sufficient for a state-alone restart; scope, rules, working-tree state and meter readings were missing and are now recorded above.

## New work found

- Native context meter in the chat interface: feature request to the Muse team, separate maintainer decision, not part of this run.

## For the next session

Only what the plan, the code and Git cannot show.

- **Failed attempts:** none yet. The subagent meter probe failed because the tool is unavailable to subagents; that is a measured limit, recorded above, not a failed attempt to retry unchanged.
- **Warnings:** Muse hooks cannot read chat context and there is no post-compaction hook; do not design as if parity with Claude Code existed. Subagents inherit the coordinator context but cannot self-measure it. Quota is a separate meter from context and can be red while context is green.
