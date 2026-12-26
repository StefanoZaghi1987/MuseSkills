---
name: driving-listening-queue
description: Prepare a hands-free listening queue for a drive from the user's configured sources and priorities, ready to open with one tap before departure, with zero interaction while driving. Use when the user asks for driving listening, a commute queue, or presses their listening button.
---

# Driving Listening Queue

One tap while parked, zero interactions while driving. The queue is built from sources and priorities the user configures; the system is general, the list is theirs and editable at any time.

## Safety rule, above everything

Never suggest interacting with the phone while driving, by touch or by voice. Everything is prepared before departure. The only safe in-drive control is the car's own next-track button, if present. If a step would need the phone mid-drive, redesign the queue so it does not.

## Configuration

Sources are configuration, never hard-coded. Each source declares: platform (for example a podcast app or a video platform), channel or show identifier, kind (podcast episodes, shorts, long videos), language filter, optional topic filter, optional backlog window, and its priority rank. Global settings: typical drive minutes, playback speed, language, free-plan advertising margin, reserve count. See `config.example.json`; every field is optional and editable, sources can be added, removed and reordered at any time.

## Ordering logic, the heart of the skill

1. **Source priority first.** A higher-priority source fills the queue before a lower one is touched, unless the user configured mixing.
2. **Newest first within each priority.** No exceptions.
3. **No precedence for in-progress, pending or previously queued items.** An unfinished item the user may not want to finish must not keep resurfacing first. It keeps only its place by priority and date.
4. **One platform per drive** when switching platforms mid-drive would need the phone. The priority decides which.
5. **Duplicates**: same title and duration, keep the newest in place and move the other to the end, flagged.
6. **Language and topic filters** apply per source, judged from titles and metadata. Exclude translated duplicates when the user asked for one language.
7. **Size the queue**: nominal content minutes about drive minutes times playback speed, minus an advertising margin on free plans, plus a capped number of reserve items at the end for traffic. Reserves are capped: a reserve that grows without limit hides ordering bugs.
8. **Per-source sync outcome is visible**: each source reports what it contributed, what failed and what was filtered, so a missing new item is noticed by the system, not by the user on the road.

`scripts/build_queue.py` implements ordering and sizing as a pure function over candidate items, so the logic is testable without any platform. `scripts/check_sources.py` fetches candidates from the configured sources.

## Procedure

1. The user invokes the queue by phrase, button or Space, optionally with a different drive duration. No preliminary questions when sources are configured: prepare and deliver. With no sources configured, ask one minimal question (what do you follow, in which order) or declare the queue impossible without them.
2. Read the local ledger: confirmed markers per source, pending queue, setup. The ledger lives in the user's instance, never in this repository.
3. Fetch candidates from every configured source. If a source fails, say so and use the others; never invent titles or dates.
4. Apply filters, ordering and sizing. Exclude items already confirmed listened; include pending ones only in their priority-and-date place.
5. Deliver one ready link for the chosen platform, in listening order. If the first priority cannot fill the drive, fill from the next priority on the same platform; switch platform only before departure, with one link, and say why. For video platforms that support it, a single playlist link with items in order; verify it resolves before delivering. For podcast apps, the episode link.
6. Update the ledger: queue marked pending confirmation with date and item identifiers. Move markers to confirmed only when the user reports how far they got. Never assume they listened to everything.

## Delivery

Short message, ready to use while parked:

- what the queue contains and why (priority applied), estimated duration at the configured speed;
- the link, on its own line with a clear label;
- minimal checklist: audio connected, open the link, set the speed, screen and background-playback constraints of the user's plan, let advertisements play without touching anything;
- final request: at destination, report how far you got.

## Limits never to promise

- No direct control of the user's apps and no reading of their platform history: markers live in the ledger.
- No remote playback-speed change; the user sets it before departure.
- No automatic platform switch mid-drive.
- A home-screen button or shortcut depends on the phone platform; declare exactly which steps remain manual instead of promising one click.

Mixing, when configured with a `mixing` ratio in configuration, means interleaving priorities in that ratio instead of filling from the first. Without that field, priority order is strict. Duplicates sit after the reserves, outside the budget, flagged. When available content cannot cover the drive, deliver a partial queue labelled with its real duration and what is missing; never pad it with unconfigured sources. Platform choice: the platform of the highest priority that can fill at least half the drive wins; otherwise the platform that fills most, with the priority loss declared.

## Completion criteria

The queue is ready only when its estimated duration covers the drive at the configured speed, reserves are capped, every source reported its outcome, and the link was verified to resolve. Unknown durations are declared, never guessed into the total.

## Learning from corrections

When the user corrects an output, a rule or a preference, codify the lesson in local configuration with their confirmation when inferred, apply it next time, and show it applied. Codified logics are the user's: private, shareable, or the seed of an independent fork.

<!-- output-core:start -->
## Output quality core

Every output delivered under this contract follows this core, whether or not the explain-clearly skill is installed; when it is installed, its full output contract governs and this core is the minimum it guarantees.

- Standalone: the chat message is understandable on its own, without opening any attached document; introduce every concept before using it, logics and ideas before technique, one concrete example per abstract idea, verdict and decisions last.
- Length serves understanding: no cap on themes, sentences or length forces compression; when material is rich, structure it by theme and write more, never denser.
- Precedence: an explicit user request for a different shape, length or language for one output wins over this core. A skill's own short delivery form is the chosen brevity for its context and adds structure inside this core; it never removes concept introduction, term definitions or standalone comprehension when the output explains or decides.
- Language: explicit request first, then local configuration, then the conversation language; ask only when genuinely ambiguous; B2 English, clear correct Italian, plain native wording in any language, with a final pass against calques, distorted terms and inconsistent terminology.
- Documents: one unwrapped line per paragraph, one top-level heading, at most three heading levels, a map of sections and reading paths above 300 lines, appendices as separate linked files, readable on a phone.
- Visuals: the smallest representation that makes the point evident — table, tree, flowchart, Mermaid diagram, pseudocode, or HTML where the surface supports it — beside the text it supports, never instead of the explanation.
- Delivery: every object promised to the user arrives in the native, openable form of its surface, checked before sending — a document or file as a native attachment on its own line, after verifying the file exists; a Space or page as the working Space or page object itself; a ready link verified to resolve; copy-ready text in the message or in its copy control. A raw workspace path, a bare file name or an inline link to a raw path is not delivery: delivery is complete only when the user can open the object, and download it where that makes sense, from the message or surface that promises it.
- Self-check before delivery: standalone chat, concepts before technique, terms defined at first use, examples present, language and format as above, and every promised object in its native delivery form; rewrite what fails instead of sending it.
<!-- output-core:end -->

Style calibration: where this tool writes or presents, the user teaches tone, structure and length by examples and corrections; codify them locally and apply them next time.

## Channels and plans

Sources are configuration, not code: YouTube and Spotify are the two automatic fetchers today, each usable with a free or paid plan, and the plan's limits (ads, downloads, background play) are declared per source instead of assumed. Other channels — podcast RSS, other podcast or audiobook apps, local files — enter as configured sources with the same priority, language and freshness rules; where automatic fetching is not available for a channel, say so and use the declared manual or agent-checked path rather than pretending coverage.
