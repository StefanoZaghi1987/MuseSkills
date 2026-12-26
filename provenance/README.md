# Provenance

How each item was built and why it behaves the way it does: the problem it solves, the design decisions, and what was deliberately left out. Provenance notes are anonymised like everything else in this repository: they explain the reasoning, never the author's personal data.

One folder per catalog item — skill, Space template or automation — named by its catalog id and added with the item itself. The validator checks that every catalog item has its note.

Every note carries a **Generalisation inventory** section: the anonymous public summary of the classified loss inventory the workflow requires for every generalisation — counts per class, abandoned items named in general terms, and the recreation-from-zero outcome. The complete inventory stays private next to the local denylist, because it names the local instance; this summary never does. A note whose inventory was not recorded when the item was first generalised says so plainly as a legacy status; only the allowlisted pre-method items may declare it, never combined with counts, and the next generalisation or recovery of that item must replace it with real counts and a passed recreation.
