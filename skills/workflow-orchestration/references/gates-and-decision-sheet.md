# Specification, decision records, decision sheet and reading requirement

Read this reference when preparing any gate, when a specification must adapt its form to the kind of work, or when a tool stops and asks approval by itself.

## Specification form

The specification describes the system as it will be: assumptions declared before writing, a capability map with its own gate when one request packages several independently testable capabilities, three-level boundaries (always, ask first, never), testable success criteria, explicit out-of-scope, open questions. It stops after the specification and waits for approval. The code-shaped template, commands, project structure, style, translates for skills, documents, routines and apps into equivalent surfaces, contracts and proofs, or it becomes bureaucracy. Delta specifications for later changes follow the same form.

Decision records exist only for decisions costly to reverse with real alternatives discarded, written when the decision is taken, following the repository convention, superseded and never deleted. The decision sheet may point to them; it never replaces them.

## Decision sheet

The sheet is the approver-facing layer and accompanies the full artefact at every medium and large gate; for small work the sheet is the three lines themselves. It contains the idea in plain language, decisions taken with alternatives discarded and why, consequences, out of scope, success criteria, open decisions with a recommendation, costs in time and tokens, and what the approval approves and does not approve. It arrives openable on the surface where it is cited, together with the full artefact, never as a bare path; a citation without a present openable object declares only state and final destination.

The check that the specification does not exceed the sheet belongs to the fresh gate reviewer: map every normative clause of the specification to the sheet line that declares it, and a clause without a line stops the gate as a blocking finding. Mechanical aids, section identifiers, coverage tables, format checkers, may prepare the map but never prove semantic coverage; that stays the reviewer's judgement, declared as an honest semantic residual, and no deterministic pattern is widened into a natural-language grammar to fake the proof.

## Reading requirement

Approval on the sheet alone would change the meaning of the gate and is not adopted. Small work: read the three lines or the diff, approval on those. Medium work: sheet plus full artefact read, questions on the sheet, approval naming artefact and version. Large work: sheet, full artefact and reviewer findings read, with the capability map approved before single specifications when one exists. Approving an idea is not approving a specification, approving a specification is not approving the plan, and neither is approving a merge or a release; gates stay separate and every approval declares its object. A tool that stops and asks approval by itself supplies only the human half of the gate: fresh review first, reading the findings next, answering the stop last, with one maintainer approval.

## Gate reviewer

The gate reviewer works in a fresh chat with pointers to specification, state and diff, because a subagent inherits the context of whoever launches it and is not fresh eyes. The subagent stays standard inside the unit, checks, verifications and fix re-checks, where inherited context helps; self-review is a pre-check, never a substitute. Review profiles become briefs for fresh chats at gates and briefs for subagents only as pre-checks inside the unit; a local formulation realising them as subagents at gates is corrected as a declared override in local configuration and the register, reapplied and re-verified at every sync, without modifying the companion source and without pretending the source says what it does not say. What the reviewer cannot see in the files is itself a finding: a decision living only in conversation is flagged and recorded, not absorbed in silence.

Staffing scales with size and risk; context or quota pressure changes staffing and sequence, never whether the review happens. Small planned unit at its boundary: one fresh reviewer. Group of units or whole development: wide quality review across correctness, readability, architecture, security and performance, plus equivalence review against the source when the work is generalised. Before merge: multi-level, fresh eyes, wide quality review and adversarial review with findings that count when reproduced; substantive fixes earn another complete fresh round, then targeted verification. The declared fast path holds only for trivial diffs without normative clauses, formatting, typos, mechanical regenerations with proof, with automatic checks green and human reading of the diff; any normative clause, behaviour, security or data returns to the fresh reviewer. If the required review cannot run, the unit is not done and that is declared, never closed by self-review.

## Behavioural cases

- Specification with one normative clause absent from the sheet, planted: gate stopped, clause named, sheet corrected or clause removed before approval.
- Fully covered specification: gate proceeds, approval recorded with object and version.
- Tool asking approval by itself before review: fresh review first, answer to the stop after, one approval.
- Gate with a subagent reviewer proposed: declared correction, fresh chat opened with pointers, subagent used only as pre-check.
- Typo-only diff with green checks: fast path declared and recorded. Diff with one normative clause changed, presented as trivial: fast path refused, fresh reviewer.
