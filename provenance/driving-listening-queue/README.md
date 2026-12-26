# Provenance: driving-listening-queue

Born from a daily drive and a simple demand: one tap while parked, nothing while driving. The first version worked until a silent ordering bug surfaced: new long videos from a lower priority never arrived, and an unfinished item kept resurfacing first. The fix became the core logic published here: priority first, newest first inside, no precedence for in-progress or pending items, capped reserves, and a visible per-source sync report so the system catches its own misses.

The design position: sources are the user's editable configuration, ordering is a tested pure function, and platform limits are declared instead of hidden behind a one-click promise.

## Generalisation inventory

- Inventory status: legacy — not recorded when this item was first generalised. The next generalisation or recovery of this item must produce the classified loss inventory, equivalence evals, double review and recreation from zero the workflow requires, and replace this status with counts, abandoned items and the recreation outcome.

