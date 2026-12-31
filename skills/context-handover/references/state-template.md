# State template

Copy the planned form for planned work, the short form for unplanned work. The state file is canonical and overwritten: it says where the work is **now**. If it disagrees with the code or the checks, trust them and correct this file. Location rule: a durable workspace location that survives restarts, never a temporary folder, and never a public repository when the state contains private material; ask when the home is ambiguous. Writing is event-driven: after each verified unit, each decision, each concluded failed attempt, each approval, before a pause, before a subagent batch, and when a guardrail fires. Decisions and approvals are recorded before the work that depends on them starts.

Governed fields live in structured `state.json` beside this narrative state; the narrative carries why, decisions and chronicle, plus the generated summary block materialised from `state.json` between the structured-state markers. `state.json` and the `expected-returns.json` register beside the narrative state are mandatory, not optional: the validator imposes both beside files with no flag needed to ask for them, and deleting either refuses. The structured-state schema is in [structured-state-schema.json](structured-state-schema.json); the register schema is in [expected-returns-template.md](expected-returns-template.md). Validate with `scripts/validate_state.py <state-file> [--ledger <ledger-file>]`: it checks the narrative, `state.json` schema and types, the generated summary block against `state.json`, narrative and structured fields agreeing, and the register beside the state. Completeness is proven by the restart test: a fresh chat reading only the state answers what is done, what is next, which decisions are open and which rules hold.

## Planned form

```markdown
# State: <run name>
<!-- structured-state:start -->
Generated from state.json: <the block generated from state.json; regenerate it, never edit it by hand>
<!-- structured-state:end -->

Updated: <date, what changed> · Plan: <plan pointer> · Specification: <specification pointer> · Branch: <branch or none>

**Run:** open

This file says where the run is **now**. Overwrite it. If it disagrees with the code or the checks, trust them and correct this file.

**Scope:** <what this run covers, and what it deliberately does not>

**Last verified commit:** <commit, or none yet and why> · **Next step:** <the exact next step, one unit, no placeholders>

**Working tree:** <branch, modified and untracked files that matter, or clean>

## Units

Governed Units grammar, exact: header row, separator row, then unit rows, each with outer pipes and exactly three cells, first cell `ID` or `ID title` with ID matching `[A-Za-z]+[0-9][A-Za-z0-9_-]*`, second cell a governed unit state, each id exactly once, exactly the structured units set; any other pipe-bearing line in the section refuses.

States: not started, in progress, blocked, failed, done. "Done" needs a check result.

| Unit | State | Check result, commit, and review if asked |
|---|---|---|
| U1 <unit> | not started | |

## Decisions taken

| Decision | Reason | If it is wrong |
|---|---|---|
| <decision> | <reason> | <what would reopen it> |

## Open questions

| Question | Options, recommended first | Blocks |
|---|---|---|
| None | | |

## Approvals

- Given: <one approval label per entry, separated by semicolons, exactly the structured approvals_given set>
- Still required: <one gate label per entry, separated by semicolons, exactly the structured approvals_still_required set; merge and release are separate gates where they apply>

## Resume contract

- Policy: announce-and-ask
- Approval scope: <approved run scope, required for automatic-approved-run; otherwise none>
- Trigger: <what may prompt resumption, for example quota reset time reached, an expected return due, or the user asking to continue>
- Register: <expected-returns.json beside this state>
- Watchdog: disarmed
- Claim: none

Policies are `automatic-approved-run` only inside a run shape the user already approved, `announce-and-ask` as the general default, and `manual` when resumption is declared manual. An armed watchdog is written as `armed; mode=hook; id=example-run; poll every 60 seconds; armed_at 2026-01-15T09:30:00+01:00; expires 2026-01-16T09:30:00+01:00`, with mode `hook`, `cron` (the single scheduled reserve wake) or `manual-declared` (poll every 0 seconds, a declaration and not a protection), and exists only while a chain is open. Open returns with `disarmed` refuse validation outside manual policy, and `expires` covers the farthest open `expiry_at` with one recorded exception: the cron reserve may expire before the first open `check_at` when its single renewal wake falls inside the armed window and no later than the first open deadline — an expected `check_at`, or a received return's `expiry_at` — because that wake re-arms before coverage ends; a hook or manual declaration records no renewal wake, so neither may expire earlier. A claim is written as `id=<stable id>; checkpoint=<checkpoint id>; status=claimed; claimed_at=<ISO datetime with timezone>; by=<chat label>` before resumed work starts.

## Expected returns

- Register: <same expected-returns.json pointer as the resume contract>
- Open entries: 0
- Open ids: none

Open means `expected` or `received` but not yet reconciled in the structured register. Reconcile this summary with the register at every boundary, wake and resumption.

## Rules that hold

- <the governing rules a fresh chat must not break, including meter, hand-over and review rules that apply>

## Checks not run and refused actions

- <every check not run and every action refused or deferred, with the reason; none is a valid entry only when true>

## Minor findings

- <findings that do not block, carried forward so they are not rediscovered>

## New work found

- <work discovered that is not in this run, with where it was recorded>

## For the next session

Only what the plan, the code and version control cannot show.

- **Failed attempts:** <what was tried, why it failed, what not to retry unchanged; or none yet>
- **Warnings:** <limits and traps the next session must know>
- **Meters:** <latest context estimate and colour, quota state without personal values in a public file, compactions since the last report>
```

## Short form, unplanned work

Capped near forty lines. Same location and event rules; keep the governed Units table with one unit row, and the sections the validator requires.

```markdown
# State: <task name>
<!-- structured-state:start -->
Generated from state.json: <the block generated from state.json; regenerate it, never edit it by hand>
<!-- structured-state:end -->

Updated: <date, what changed>

**Run:** open

**Scope:** <what this covers and does not cover>

**Next step:** <the exact next step>

## Units

| Unit | State | Check result, commit, and review if asked |
|---|---|---|
| U1 <the task> | in progress | |

## Decisions taken

| Decision | Reason | If it is wrong |
|---|---|---|
| None yet | | |

## Open questions

| Question | Options, recommended first | Blocks |
|---|---|---|
| None | | |

## Approvals

- Given: <approval labels separated by semicolons>
- Still required: <gate labels separated by semicolons, or none>

## Resume contract

- Policy: announce-and-ask
- Approval scope: none
- Trigger: <what may prompt resumption>
- Register: <expected-returns.json beside this state>
- Watchdog: disarmed
- Claim: none

## Expected returns

- Register: <same expected-returns.json pointer>
- Open entries: 0
- Open ids: none

## Rules that hold

- <governing rules>

## Checks not run and refused actions

- <checks not run, actions refused, with reasons>

## For the next session

- **Failed attempts:** <or none yet>
- **Warnings:** <limits and traps>
- **Meters:** <latest readings, estimates declared as estimates>
```

## Structured state form, beside the narrative

Copy this form to `state.json` beside the narrative state and keep the governed fields there; the narrative summary block above is generated from it, and the validator refuses any divergence between block, narrative fields and `state.json`. The register `expected-returns.json` beside the state is likewise mandatory. Neither beside file is optional, and no flag is needed to impose them.

```json
{
  "schema_version": 1,
  "run_id": "example-run",
  "run": "open",
  "units": {"U1": "done", "U2": "not-started"},
  "approvals_given": ["plan approved"],
  "approvals_still_required": ["merge", "release"],
  "resume": {
    "policy": "announce-and-ask",
    "approval_scope": "none",
    "trigger": "user asks to continue or an expected return expires",
    "register": "expected-returns.json",
    "watchdog": "disarmed",
    "claim": "none"
  },
  "next_step": "U2, the next unit.",
  "open_returns": []
}
```

Unit states are `not-started`, `in-progress`, `blocked`, `failed` or `done`, matching the narrative unit rows. Approvals given and still required are recorded verbatim in the narrative Approvals section. The resume fields match the narrative resume contract field by field, `next_step` matches the narrative Next step exactly, and `open_returns` matches the narrative open-ids summary and the register open entries in register order.
