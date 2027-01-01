# MuseSkills

[![Validate](https://github.com/StefanoZaghi1987/MuseSkills/actions/workflows/validate.yml/badge.svg)](https://github.com/StefanoZaghi1987/MuseSkills/actions/workflows/validate.yml) [![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

**Skills, Space templates and automation recipes for Muse**, built from daily use and audited before release, by [Stefano Zaghi](https://github.com/StefanoZaghi1987).

A *skill* is a folder of instructions that teaches Muse a repeatable procedure. The folder always contains a file called `SKILL.md`. A *Space template* is the empty design of a small web page Muse can build for you, such as a register or a one-button queue. An *automation recipe* describes scheduled background work. Space templates and automations are always optional modules: every skill works on its own in chat first.

> Status: version 1.13.0 — nine skills, three Space templates, three automation recipes, installation guide and validator. The catalog in [catalog.json](catalog.json) is the machine-readable source for selective install and sync; release archives are attached to the latest GitHub Release.

## Design rules

Every item in this repository follows the same rules:

- **General and anonymous.** Procedures are generic. Beyond the author's public attribution, no personal names, places, habits or data appear anywhere, examples included.
- **Data minimisation.** Each tool declares every data field it could use as *necessary*, *optional* or *never requested*. Nothing is asked just because the author happened to have it.
- **Three data levels.** Each tool works with **zero stored data** (necessary inputs are asked on the spot), with **partial data** (reduced but useful functions) and with **complete data** (full function). The documentation says in advance what you gain or lose at each level. You choose what to share.
- **Modular.** Skill first, Space and automation only if you want them. Removing a module never breaks the core.
- **Selective install and sync.** You choose item by item, at first install and at every later synchronisation: add this, remove that, update the other, leave the rest as it is. Nobody has to take everything, and nothing updates or disappears silently.
- **It learns from you, and it is not locked.** Every tool can be customised freely: teach it your communicative and exposition style, your rules and preferences, and it codifies them locally and applies them next time. Modify the tool itself if you want. When an update arrives, you choose per item: merge it with your modifications, overwrite them, or keep yours and skip. Your codified logics are yours: private, shareable, or the seed of an independent fork.
- **Fidelity to the source.** Every generalisation carries a classified loss inventory (zero unclassified units), equivalence evals derived from the local source, a double review gate — fresh eyes plus equivalence review — and recreation from zero in one shot as the closing gate, so a general logic valid for everyone is anonymised and kept, never dropped in silence. See [WORKFLOW.md](WORKFLOW.md).
- **Honest portability.** Each item is labelled *Muse only*, *portable core* (the logic travels, the execution needs Muse) or *portable* (plain text method). Labels state what was exercised and where; untested portability is declared as such.

## Catalog

| Skill | What it does | Portability | Optional modules |
| --- | --- | --- | --- |
| `parking-and-walking-route` | Finds parking, free first with fallbacks, and the walking route to any destination, with ranked alternatives and a guided Street View film | Muse only / portable core | Space player |
| `voice-note-inbox` | Transcribes personal voice notes locally and for free, summarises them, tracks who is waiting for a reply and drafts replies | Muse only / portable core | Space inbox, processor automation |
| `driving-listening-queue` | Builds a listening queue for a drive from your sources and priorities, ready before you leave, with no interaction while driving | Muse only / portable core | Space button, sync automation |
| `explain-clearly` | Explains any topic so you truly understand it. Concept map first, answer first, wait-what language layer practically always, show-me visual layer almost always, gradual deep dive, no length cap, no recompression. Holds the output contract every skill carries as a short identical core; wait-what and show-me are declared external optional enhancers, never copied | Portable | — |
| `verify-codified-routine` | Audits a routine or implementation against the rules you stated, proposes before changing, verifies the real output at the end; gate of the consumer scan when a rule changes | Portable core | — |
| `quiet-autonomous-work` | Plans approvals and questions up front so background work runs quietly, then reports what it decided on its own | Portable core | — |
| `context-handover` | Measures context, quota and subagent work as three meters, checkpoints state on disk, records the resume contract and expected returns under an armed, verified watchdog that wakes coordination on evidence or at the recorded check time, manages compaction in place by default, hands over to a fresh chat only by decision test and visibility protocol. Carries the generated context core the long-work skills also carry | Muse only / portable core | — |
| `workflow-orchestration` | Declares the route and allowed effects before non-trivial work, composes phase tools or generic fallbacks, researches before questions, presents a decision sheet beside the full artefact at gates, chooses the execution form at the plan gate and realigns consumers when rules change; see the [user guide](docs/workflow-orchestration.md) | Portable core | Always-active fragment convention |
| `repository-analysis` | Analyses one focal repository, optionally comparing it with others, concepts and verdict in chat, evidence in a delivered detail document | Portable core | Repository-watch automation |

Plus three Space templates, three automation recipes (voice-note processor, driving-listening sync, and repository-watch), guides under [docs/](docs/README.md), and the build and validation tooling that protects this repository. The machine-readable catalog for selective install and sync is [catalog.json](catalog.json), checked against the real contents by the validator on every change.

## Installation

You choose item by item what to install, and at every later synchronisation what to add, remove or update. The short way is one ready prompt to your Muse, in English or Italian, that explains this repository in your language and installs only what you confirm: see [docs/installation.md](docs/installation.md).

One choice deserves a plain explanation here. The workflow-orchestration skill declares three optional **companions**. A companion is an external source repository that can deepen the skill. Companions are offered as **vendoring**: a pinned local copy, kept with its licence shown. They are never copied into this package and never installed silently. All three are proposed during selective installation. You can refuse each one on its own.

One companion carries the detailed software workflow. The second is plan-run. Plan-run helps prepare and close the run of an approved development plan. It aims at quality and at containing token cost. It also scales down. A small plan of one or two units needs no preflight checks before the run. One unit is one piece of the plan. Such a small plan is proposed as a single session.

Installing plan-run does not choose how a plan will be executed. That form is chosen later, at the plan gate. The plan gate is the checkpoint where you approve the plan. The choice uses a motivated comparison. The single session is always among the alternatives. Plan-run never declares the route or approves the work. It never writes the specification or the plan, and it never builds the units. No token saving is guaranteed.

The third companion is ClaudeSkills. It is the source of nine declared document skills. Seven turn transcripts, requirements, technical documents and websites into finished documents. Two keep specifications and comments truthful when work closes. Accepting this companion only keeps its source locally. Each of its nine skills is still offered on its own, when your work first needs it. Refusing the companion does not refuse those skills. The platform limits of every companion and the proof still open are declared before you choose, in the [workflow guide](docs/workflow-orchestration.md).

## Related projects

- [ClaudeSkills](https://github.com/StefanoZaghi1987/ClaudeSkills) — portable skills for Claude Code and claude.ai, the twin of this repository and the declared document companion above.
- [ClaudeHarness](https://github.com/StefanoZaghi1987/ClaudeHarness) and [OrchestrationLab](https://github.com/StefanoZaghi1987/OrchestrationLab) — AI-assisted coding methodology and tooling.

## Contributing and workflow

See [WORKFLOW.md](WORKFLOW.md): feature branch, pull request, squash merge, release from tags, and the anonymisation checklist every change must pass.

## License

[Apache License 2.0](LICENSE) — © Stefano Zaghi.
