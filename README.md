# MuseSkills

[![Validate](https://github.com/StefanoZaghi1987/MuseSkills/actions/workflows/validate.yml/badge.svg)](https://github.com/StefanoZaghi1987/MuseSkills/actions/workflows/validate.yml) [![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

**Skills, Space templates and automation recipes for Muse**, built from daily use and audited before release, by [Stefano Zaghi](https://github.com/StefanoZaghi1987).

A *skill* is a folder of instructions. It teaches Muse a repeatable procedure. The folder always contains a file called `SKILL.md`. A *Space template* is the empty design of a small web page. Muse can build that page for you, such as a register or a one-button queue. An *automation recipe* describes scheduled background work. Space templates and automations are always optional modules. Every skill works on its own in chat first.

This repository is for a Muse user who wants useful procedures without taking a whole bundle. You can install one skill. You can add its optional modules later. You can also refuse every optional piece and still use the skill.

> Status: version 1.13.0 — nine skills, three Space templates, three automation recipes, installation guide and validator, as declared by this tree. The catalog in [catalog.json](catalog.json) is the machine-readable source for selective install and sync. Selective install means choosing item by item. Sync means comparing what you have with what changed, then choosing again. Release archives are attached to the latest GitHub Release and carry that release's version. If that version is not 1.13.0, the archives are the earlier released package and this tree is not yet the released one.

## Start here

| If you want to… | Read this first | What you will decide |
| --- | --- | --- |
| See what exists | [Catalog](#catalog) | Which skills sound useful |
| Install or update | [Installation and selective sync](docs/installation.md) | Item by item: add, update, remove or keep |
| Understand workflow choices | [Workflow orchestration](docs/workflow-orchestration.md#choices-you-can-refuse) | Heart, fragment, enhancer levels and all three companions, in comparable profiles |
| Check outside tools | [External tools and models](docs/external-tools.md) | What is optional, what it costs, what happens if you refuse |
| Check personal data | [Data minimisation](docs/data-minimisation.md) | What each tool asks, and what it never asks |
| Audit the method | [WORKFLOW.md](WORKFLOW.md) | How changes are reviewed and released |

New here? Read the catalog, then use the ready installation prompt. The prompt explains each item before asking. Nothing is installed from this page alone.

## Design rules

Every item in this repository follows the same rules:

- **General and anonymous.** Procedures are generic. Beyond the author's public attribution, no personal names, places, habits or data appear anywhere, examples included.
- **Data minimisation.** Each tool declares every data field it could use as *necessary*, *optional* or *never requested*. Nothing is asked just because the author happened to have it.
- **Three data levels.** Each tool works with **zero stored data**. Necessary inputs are asked on the spot. It also works with **partial data**, with reduced but useful functions. With **complete data**, it gives full function. The documentation says in advance what you gain or lose at each level. You choose what to share.
- **Modular.** Skill first, Space and automation only if you want them. Removing a module never breaks the core.
- **Selective install and sync.** You choose item by item at first install. You choose again at every later synchronisation. Add this, remove that, update the other, leave the rest as it is. Nobody has to take everything. Nothing updates or disappears silently.
- **It learns from you, and it is not locked.** Every tool can be customised freely. Teach it your communication and exposition style. Teach it your rules and preferences. It codifies them locally and applies them next time. Modify the tool itself if you want. When an update arrives, you choose per item. Merge it with your modifications, overwrite them, or keep yours and skip. Your codified logics are yours. Keep them private, share them, or use them as the seed of an independent fork.
- **Fidelity to the source.** A loss inventory lists what a generalisation changed. Every unit is classified, with zero unclassified units. Equivalence evals come from the local source. Review has two gates: fresh eyes and equivalence review. Recreation from zero is the closing gate. A general logic valid for everyone is anonymised and kept. It is never dropped in silence. See [WORKFLOW.md](WORKFLOW.md).
- **Honest portability.** Each item is labelled *Muse only*, *portable core* (the logic travels, the execution needs Muse) or *portable* (plain text method). Labels state what was exercised and where; untested portability is declared as such.

## Catalog

Read the first two columns to choose. Portability says where the logic can run. Optional modules add a page or background work. They are never needed to start.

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

There are also three Space templates and three automation recipes. The automations are voice-note processor, driving-listening sync and repository-watch. Guides live under [docs/](docs/README.md). Build and validation tooling protects this repository. The machine-readable catalog for selective install and sync is [catalog.json](catalog.json), checked against the real contents by the validator on every change.

## Installation

You choose item by item what to install. At every later synchronisation, you choose what to add, remove or update. The short way is one ready prompt to your Muse, in English or Italian. It explains this repository in your language. It installs only what you confirm. See [docs/installation.md](docs/installation.md).

These are the choices you will meet. Each choice is separate. Words in the table:

- *Heart*: the workflow-orchestration skill, the conductor that declares the route.
- *Route*: the declared path, naming tools or fallbacks, sequence, gates and stop conditions.
- *Enhancer*: an optional external skill that deepens one phase or one explanation layer.
- *Level One*: enhancers proposed with the skill. *Level Two*: enhancers proposed when a route first needs one.
- *Companion*: an optional external source repository, kept as a pinned local copy.
- *Fragment*: a short standing rule in your instance rules.
- *Instance rules*: the standing-rules file your agent reads in every chat, `AGENTS.md` unless you designate another single file.
- *Fallback*: the simpler generic procedure used instead of a refused tool.
- *Pin*: the exact approved version of an external source.

| Choice | When it is proposed | If you refuse |
| --- | --- | --- |
| Item: skill, Space template or automation | At install and sync | It is not installed or updated |
| Optional module | With its skill | The skill still works in chat |
| Level One enhancer | With the skill that declares it | A named generic fallback governs |
| Level Two enhancer | When a route first needs it | A named generic fallback governs |
| Companion | During selective installation | The heart stays complete, with the loss declared |
| Always-active fragment | Once, separately, with the exact text shown | The skill stays invocable on request |

One choice deserves a plain explanation here. The workflow-orchestration skill declares three optional **companions**. A companion is an external source repository that can deepen the skill. Companions are offered as **vendoring**: a pinned local copy, kept with its licence shown. They are never copied into this package and never installed silently. All three are proposed during selective installation. You can refuse each one on its own.

The first companion is ClaudeHarness. It carries the detailed software phases, the canonical software routes and the complete software tool catalogue. It also carries future semantic updates of that software workflow. The heart still governs the route, the gates and the approvals. Accepting this source does not install its whole tool fleet and does not approve any work. Some ClaudeHarness mechanisms are Claude Code mechanisms, such as slash commands, hooks, model aliases and effort levels. In Muse they are realised as rules, which is less mechanical than a platform flag. Source-document completeness is reviewed at declaration and at any pin change. The validator does not prove that completeness. The second is OrchestrationLab plan-run. Plan-run helps prepare and close the run of an approved development plan. It aims at quality and at containing token cost. It also scales down. A small plan of one or two units needs no preflight checks before the run. One unit is one piece of the plan. Such a small plan is proposed as a single session.

Installing plan-run does not choose how a plan will be executed. That form is chosen later, at the plan gate. The plan gate is the checkpoint where you approve the plan. The choice uses a motivated comparison. The single session is always among the alternatives. Plan-run never declares the route or approves the work. It never writes the specification or the plan, and it never builds the units. No token saving is guaranteed.

The third companion is ClaudeSkills. It is the source of nine declared document skills. Seven turn transcripts, requirements, technical documents and websites into finished documents. Two keep specifications and comments truthful when work closes. Accepting this companion only keeps its source locally. Each of its nine skills is still offered on its own, when your work first needs it. Refusing the companion does not refuse those skills. The [workflow guide profiles](docs/workflow-orchestration.md#choices-you-can-refuse) explain every tool in the same form. They cover purpose, proposal, use, non-use, fallback, platform limits and open proof.

## Related projects

- [ClaudeSkills](https://github.com/StefanoZaghi1987/ClaudeSkills) — portable skills for Claude Code and claude.ai, the twin of this repository and the declared document companion above.
- [ClaudeHarness](https://github.com/StefanoZaghi1987/ClaudeHarness) and [OrchestrationLab](https://github.com/StefanoZaghi1987/OrchestrationLab) — AI-assisted coding methodology and tooling.

## Contributing and workflow

See [WORKFLOW.md](WORKFLOW.md): feature branch, pull request, squash merge, release from tags, and the anonymisation checklist every change must pass.

## License

[Apache License 2.0](LICENSE) — © Stefano Zaghi.
