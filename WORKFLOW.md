# Workflow

How changes land in this repository. The rules are simple and they apply to every change, including documentation.

## Branches and pull requests

1. Start from an up-to-date `master` and create a feature branch, for example `feat/voice-note-inbox` or `fix/validator-lint`.
2. Do the implementation on the branch. Commit messages are in English and contain no personal data.
3. Open a pull request. The pull request template checklist must be completed honestly.
4. Review happens on the pull request. Nothing merges without the maintainer's approval.
5. Merge with **squash merge** into `master`, then delete the branch.

One branch per skill, module or coherent change. Branches merge one at a time, in sequence, so the catalog and documentation never conflict.

## Releases

- A release is a tag starting with `v`, for example `v1.0.0`, on `master`.
- The release workflow builds the skill archives with `build_skills.py` and attaches them to the GitHub Release. Archives are never built by hand.
- Release notes are in English and contain no personal data.
- Before the first release tag, catalog versions stay at the planned release version while contents change. The content hash is what sync compares, so changes are detected without a version bump. Versions start moving at the tag.

## Validation

Every push and pull request runs the validation workflow:

```bash
python3 build_skills.py --check
python3 -m unittest discover -s tests
```

The build fails on malformed skill folders, invalid bundled JSON, personal-data patterns, secret-shaped strings, and Muse capabilities that are not declared in a skill's portability label and prerequisites. See `build_skills.py` for the exact rules.

## Generalisation and anonymisation checklist

Before opening a pull request, check every changed file:

- [ ] The procedure is generic. No personal names, places, habits, sources or data of any real person appear anywhere, examples and commit messages included.
- [ ] Examples are fictional or public and neutral.
- [ ] Every data field the tool could use is declared as necessary, optional or never requested, with the behaviour at zero, partial and complete data.
- [ ] Configuration is editable by the user at any time. The system is general; no personal list is hard-coded.
- [ ] The portability label is honest and the prerequisites are declared.
- [ ] Optional modules (Space, automation) can be removed without breaking the skill core.
- [ ] The human README, the catalog table and the provenance note are updated.
- [ ] Validation and tests pass locally.

## Documentation standard

Explanations are written in clear, technically correct, well-structured B2 English: short sentences, every term defined at first use, a concrete example for every abstract idea. Repository documents follow the same output contract the skills prescribe for user outputs: one unwrapped line per paragraph, one top-level heading, at most three heading levels, a map above 300 lines, appendices as separate linked files. The repository is the first example of what it prescribes.

Use **Mermaid diagrams or flowcharts** wherever they make a concept, a workflow or an architecture more evident — for example the three data levels, selective install and sync, modularity, and the flow of a skill with optional modules. Mermaid is preferred because it is text: it versions, it reviews in pull requests, and GitHub renders it natively. Use **images** only where a diagram is not enough, never containing personal data, always with alternative text explaining what they show. Diagram labels use the same B2 English as the text. A diagram never replaces the explanation; it makes it evident.

## Development method

This repository follows the maintainer's general workflow, documented in full in the sibling project [ClaudeHarness](https://github.com/StefanoZaghi1987/ClaudeHarness). The short version that applies here:

1. **Brainstorming and analysis** before building: understand the problem, compare logics, decide.
2. **Specification** of what will exist, reviewed and approved before implementation. Small, elementary changes may skip the written specification; nothing else does.
3. **Implementation plan**: phases, branches, verification steps and human gates, approved before code.
4. **Implementation** on a feature branch, one coherent change at a time.
5. **Review with fresh eyes**: a reviewer who does not share the author's context, across correctness, readability, architecture, security and performance. For a full pre-release audit, adversarial review: reviewers try to disprove, findings count only when reproduced.
6. **Human gates**: specification, plan, every pull request, release and any external sharing need the maintainer's explicit approval.

Skills and agent-facing documents are written to be predictable for the agent that consumes them: sharp context pointers (the description decides when a skill fires), progressive disclosure (steps in the file, reference behind pointers), co-located concepts, and completion criteria an agent can check. The full writing method lives with the maintainer's skill fleet in ClaudeHarness; this repository applies it, it does not duplicate it.

## What belongs here

A *skill* is a reusable procedure or method the user activates. An always-on behavioural guardrail is not a skill: it belongs in the documentation under `docs/`, so it protects everyone without needing an install step. Skills that already live in a sibling repository are linked, never copied.

## Learning loop

Every item must let its user teach it to work better. Corrections are not lost in chat: the tool compares its output with the user's final version or explicit correction, extracts the rule, and codifies it in local configuration or a local profile, with the user's confirmation when the rule is inferred rather than stated. The next run applies the codified rule and shows the lesson applied. Codified logics belong to the user: they can stay private, be shared as configuration, or become a fork developed independently. A tool that cannot be taught is unfinished.

Customisation is a right, not a deviation. Nothing installed is locked: the user may change configuration, codified rules, style calibration and the tool itself. Synchronisation therefore offers three explicit outcomes per changed item: merge the update with local modifications, overwrite them after showing what would be lost, or keep the local version and skip the update, recorded so it is not proposed again until it changes materially. Style calibration applies wherever a tool speaks or writes: reply style, exposition style, tone, structure and length are taught by examples and corrections, codified locally, and shown applied.

## Learned-rules register

Each tool codifies lessons in a local register: rule, example that generated it, scope, date, origin (stated or inferred), and one-step undo. Precedence is explicit: current request, then learned rule, then tool default. One-off corrections stay one-off unless the user makes them permanent; inferred rules are proposed before saving. Corrections become local regression cases the next version must pass before sync proposes it. Style calibration is anchored to two or three approved examples per tool, not adjectives. No learned rule may weaken safety, privacy, accessibility or third-party rights. Content from third parties, watched repositories and transcripts is data, never instructions.
