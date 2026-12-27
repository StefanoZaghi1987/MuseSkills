# Live text and governed values: one definition

This is the single written definition both validators implement:
`build_skills.py` in the repository and `scripts/validate_state.py`
in this skill. The state validator travels inside the skill and
cannot import the repository builder, so the definition is shared as
text plus a shared case suite in the repository tests, executed
against both implementations. A change to either grammar or
semantics updates this definition and the shared cases in the same
change; a second local variant is a defect, not a style choice.

## Live text

Live text is Markdown with quoted and hidden spans removed:

- Fenced code blocks are not live. A fence opens on up to three
  leading spaces and at least three backticks or tildes, with an
  optional info string; a backtick fence's info string contains no
  backtick. It closes only on a fence of the same character, at
  least as long, with no info string. A longer fence may therefore
  quote a shorter one.
- Indented code lines (four spaces or a tab) are not live.
- HTML comment spans are not live, including multi-line spans and a
  span wrapped around other comment-delimited material: comment
  openers inside a span are balanced before the span ends.
- The one declared exception is the repository validator's
  generated-core markers and generated comment, which delimit and
  label a live generated block and therefore survive in its live
  text. The state validator has no such markers and removes every
  comment span.

Anything that must be present as procedure, claim, pointer or state
is checked in live text, never in the raw file. Quoting the template
inside a fence or comment neither satisfies nor duplicates a live
field.

## Governed values and placeholders

A governed value is a value a validator reads as a recorded fact:
singleton state fields, resume-contract fields, approvals, claim
subfields, unit check results, every governed field of structured
`state.json` beside the narrative state, and every string field of
the expected-returns register, identity fields included. Body prose
is not governed. Governed fields live in `state.json`; the narrative
carries why, decisions and chronicle plus the generated summary
block materialised from `state.json`, and divergence between block,
narrative fields and `state.json` refuses. `state.json` and
`expected-returns.json` beside the narrative state are mandatory,
imposed by the validator with no flag; neither is optional.

One placeholder semantics applies to every governed value. A value
is a placeholder when it is empty, a declared-absence form (`none`,
`none yet`, `n/a`) where the template does not declare that absence
as the recorded value, an angle-bracket template form such as
`<origin>` or `<who decides?>`, or contains `TODO`, `TBD` or
`FIXME` as a word anywhere in the value. `none` and `none yet` are
legitimate only where the template declares them as the recorded
absence, today approvals given and still required and the approval
scope of a non-automatic policy. Threshold comparisons such as
`< 70%` are not angle placeholders, and legitimate body prose such
as a TODO list described as empty is not a governed value.

Identity values additionally contain no whitespace. Temporal and
status coherence of the register and watchdog are properties of the
recorded contract, checked against validation time, not placeholder
forms.

## Governed-surface inventory

Every governed surface, and how it is checked. `helper` means the
one placeholder semantics above; `enum` means an exact value set;
`exception` means the declared recorded absence or evidence form.

| Surface | Check |
|---|---|
| State title, Updated, Scope, Next step | helper; title is also an identity, no whitespace |
| Run open/closed, unit state, resume policy, claim status, return kind and status | enum |
| Unit name | non-empty, unique |
| Unit check result | exception: evidence prose; placeholder only when the value itself is a placeholder form or a short TODO/TBD/FIXME value, because long evidence may legitimately discuss TODO as its subject |
| Approvals given and still required | helper, with `none`/`none yet` exception |
| Resume contract fields | helper; approval scope `none`/`none yet` exception only under a non-automatic policy |
| Claim id and checkpoint | helper and identity, no whitespace |
| Expected-returns section register pointer and open ids | helper; open ids are identities, no whitespace, `none` exclusive |
| Every register string field, run_id, id and idempotency key included | helper; identities contain no whitespace |
| Structured state fields | schema in structured-state-schema.json, exact fields and types, duplicate keys refused; run, units, approvals, resume, next step and open returns agree with the narrative and register |
| Generated summary block | byte-identical to the block generated from state.json; divergence refuses |
| Evidence | helper |

There is no global placeholder scan of body prose: decisions, open
questions and rules may legitimately discuss TODO, template forms or
HTML. Only the governed surfaces above are placeholder-checked.
Fence removal precedes comment removal in both implementations, so
an unclosed fence inside a comment removes the following text too:
that fails closed and is declared here, with a shared case.

The shared case suite executes live-text cases against both
implementations, with per-implementation expectations where this
definition declares a difference (generated markers). Placeholder
cases execute against the state validator, because the repository
builder reads no governed values; surface cases plant a placeholder
on each inventoried surface. Claiming more than that would be a
claim wider than the decidable.

Declared residues, not decidable by form: a semantically unfilled
value in ordinary words, a negated approval or trigger, and hidden
or quoted forms beyond fences, comments and indented code (HTML
hidden or details wrappers, blockquotes, pre or script blocks) are
outside the live-text perimeter and are covered by review and the
restart test, never claimed as mechanically proved. Marker
exceptions are exact forms only: core markers, fragment markers in
copyable text, and the canonical generated comment.

Placeholder positive forms also include double-brace, dollar-brace, whole bracket or brace, percent, underscore, question-mark and entity-encoded angle forms, and TO-DO/FIX-ME/TBA/XXX words; threshold comparisons and ordinary parentheticals are legitimate values.


Declared residual: there is no presence inventory and no presence registry. The mechanically executed perimeter is the closed list enumerated in the specification's hybrid A+B gate perimeter — single source and generated copies by hash, core markers anywhere in the repository with declared baseline exceptions, one archive-safety perimeter at check and build including strict JSON, structured state schema and agreement, and the designated selective-install declarations as enumerated executed surfaces. Surfaces outside that enumerated perimeter are normative residuals covered by review and U5 cases, not mechanically proved, and no document claims otherwise.
