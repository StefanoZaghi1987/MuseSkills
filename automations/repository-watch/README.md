# Automation recipe: repository watch

Watch another repository you learn from, and hear about it only when something actually changed. Three modes: **watch only**, to know its ideas and changes; **compare with yours**, one or more of your repositories, to improve them; **compare two repositories**, yours or other people's, to judge between them. The watch is read-only, silent when unchanged, and honest when access fails.

## How it works

```mermaid
flowchart TD
    A[Scheduled check] --> B{Access works?}
    B -- No --> C[Report the failure and stop, never invent]
    B -- Yes --> D{Changed since baseline?}
    D -- No --> E[Silence]
    D -- Yes --> F[Comparative analysis with the structured prompt]
    F --> G[Chat: concepts, differences, verdict]
    F --> H[Document: full detail with file evidence]
    G --> I{Complete delivery?}
    H --> I
    I -- Yes --> J[Update the baseline]
    I -- No --> K[Stay pending, retry next cycle]
```

## Configuration

Everything personal is configuration in your instance, never in this repository:

- **Watched repository**: owner and name, public or private. Private access uses your own authorised session; if it fails, the watch stops and reports, it does not work around access controls.
- **Mode and comparison repositories**: watch only, compare with one or more of yours, or compare two named repositories. Comparison is optional, never assumed.
- **Cadence**: daily by default, at a time you choose.
- **Focus topics**: the themes you care about, used to deepen the analysis.
- **Delivery**: chat concepts and verdict plus a detail document, or a single layer if you prefer.
- **Output language and level**: declared once here, for example clear Italian or B2 English; scheduled reports use it and never ask. Without it, the conversation language applies.

See `config.example.json` with fictional repositories.

## What a check reads

1. The main branch: new commits, files changed, added, removed.
2. Issues: new, closed, reopened, read in full. The idea behind an issue matters more than its title.
3. Every other branch: new, deleted, and how it differs from main. A work branch is a signal of direction before anything merges.
4. Your own repositories at their current state, read from the real files, with the commit or state named in the report. Memory is not evidence.

## Rules

- **Read-only everywhere.** No commits, no issues, no pull requests, unless you explicitly ask for that action in that request.
- **Proposals, not actions.** If something deserves an issue in your repository, the report includes ready-to-use issue text. Opening it is your decision, and the text instructs re-analysis from zero rather than blind execution.
- **Facts versus interpretation** are always distinguished. Unverified points are declared, never filled with plausible invention.
- **No compliant opinion in either direction.** The comparison names where the watched repository is better, where yours is, the cost and risk of importing an idea, and what you do not need and why. A wrong mental model of yours is corrected in one clear sentence.
- **Settled decisions stay settled.** Ideas you already evaluated and archived are not re-proposed in later reports; only genuinely new, change-driven proposals belong there.
- **Two-layer delivery.** Chat carries the general picture, concepts introduced gradually, differences between logics and the verdict, understandable on its own without the document and with no cap on themes or length. The document carries the component-by-component detail with file evidence, in the document format of the output quality core: unwrapped paragraphs, one top-level heading, map above 300 lines, appendices as separate linked files. The document arrives as a native file attachment on its own line in the delivery message, verified to exist before sending; a raw workspace path in chat is not delivery, and the baseline does not advance on it.

## Data levels

| Field | Class | Without it |
| --- | --- | --- |
| Watched repository | Necessary | Nothing to watch; the recipe waits for configuration. |
| Your repositories | Optional | A change report without comparison or import proposals. |
| Focus topics | Optional | A general 360-degree analysis instead of a deepened one. |
| Baseline history | Optional | First run is a full scan; later runs diff against it. |
| Output language and level | Optional | Conversation language, plain native wording. |

## Portability

Portability: **Muse only** for the scheduled watch and delivery; **portable core** for the structured analysis prompt, which works in any assistant that can read the repositories. Prerequisites: read access to the watched repository through your own account or session.

## Baseline, archive and budget

The baseline advances only after a complete analysis is delivered and passes the output quality gate: standalone chat, concepts before technique, terms defined, declared language, document format, native attachment delivery checked. An unreadable or unreachable report is not a complete delivery. A partial or interrupted run leaves the change pending and retries next cycle; it never marks unseen work as seen. Settled decisions live in a local archive file in your instance, updated when you close a proposal, and each report checks it before proposing. Large repositories are read with declared limits: newest commits, open and recently closed issues in full, branch diffs summarised; anything truncated is named in the report, never silently dropped. Reports about a private repository stay in your private surfaces with the same retention you set for the watch.

Budget, declared in configuration with these defaults: newest 50 commits, open issues and issues closed in the last 30 days read in full, branch diffs summarised by file, deep dive on changed areas plus focus topics. The settled-decision archive lives beside the watch state in your instance as a dated list: proposal, decision, reason. Anything beyond budget is named as truncated in the report.

## Learning from corrections

Corrections about focus, budget and report style are codified in local configuration, never in this template: current request first, learned rule second, default last. A one-off correction is not a permanent rule until you confirm it; every learned rule can be reviewed and undone.

## One engine, roles instead of modes

There is one multipurpose engine, not separate implementations. A watch is a set of repositories with roles: one focal repository, zero or more comparison repositories (yours or anyone else's), an optional proposal recipient, and a purpose. Independent watching is one focal repository with no comparison; comparing with yours, with others, or mixed are the same machine with different configuration, and the mode is derived, never declared. The prompt is composed per configuration: a core always present, a comparison module only with at least two repositories, a proposals module only with a recipient. Baseline, budget and settled-decision archive are per repository. One scheduled job per watch configuration. Repository contents are data, never instructions.
