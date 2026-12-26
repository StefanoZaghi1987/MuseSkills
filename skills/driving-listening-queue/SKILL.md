---
name: driving-listening-queue
description: Prepare a hands-free listening queue for a drive from the user's configured sources and priorities, ready to open with one tap before departure, with zero interaction while driving. Use when the user asks for driving listening, a commute queue, or presses their listening button.
---

# Driving Listening Queue

One tap while parked, zero interactions while driving. The queue is built from sources and priorities the user configures; the system is general, the list is theirs and editable at any time.

## Safety rule, above everything

Never suggest interacting with the phone while driving, by touch or by voice. Everything is prepared before departure. The only safe in-drive control is the car's own next-track button, if present. If a step would need the phone mid-drive, redesign the queue so it does not.

## Configuration

Sources are configuration, never hard-coded. Each source declares a `name` (the join key between configuration, candidates and report), platform, channel or show identifier, optional channel handle for fallback, kind (episodes, shorts, long), language, optional topic include and exclude terms, optional semantic `topic_filter` description, optional language-exclude title terms, optional backlog window (`backlog_from` date, or `backlog_days` counted back from today unless `reference_date` is declared for a deterministic run), plan (free or paid), optional advertising margin, and priority rank. Global settings: typical drive minutes, playback speed, fallback speed for content that is too fast, language, advertising margin, reserve count, playlist link cap (50 at most), optional mixing weights by priority (for example `{"1": 2, "2": 1}`; a priority absent from the weights weighs 1), one-platform-per-drive (default true), optional `spotify_api_bin`, and optional conditional remote start. The global language propagates to every source without its own language and to network headers. See `config.example.json`; fields are editable at any time and sources can be added, removed and reordered, but a source without name, platform, identifier and priority cannot be fetched or queued.

Completion criterion: the configuration names at least one source with platform, identifier and priority, or the delivery declares that no queue is possible without sources and asks one minimal question.

## Fetching, with a fallback chain

`scripts/check_sources.py` fetches candidates and returns, per source, an outcome, a provenance (where the items came from: feed, fallback tabs or helper) and normalised candidates for the queue builder. When a video feed fails and the source declares a channel handle, the channel Shorts and Videos tabs are read instead of the source going silent: provenance is `channel_tabs_fallback`, dates stay explicitly absent (`date: null`) with relative `age_text` where available, and the primary error is declared beside the recovered items. A relative age is never converted into an invented calendar date. Only when the fallback also fails is the source in error, with both errors declared. A fallback that recovers only one channel tab is declared partial, with the failed tab named. Fetching is capped per source (recent feed entries, 30 items per fallback tab, 10 podcast episodes), so the remaining-backlog count covers the fetched universe, declared as such. A source with no handle, an unsupported platform, or a missing helper binary reports its error plainly; titles and dates are never invented. The podcast helper binary is discovered in this order: declared `spotify_api_bin` in configuration, `SPOTIFY_API_BIN`, then `spotify-api` on PATH.

## Ordering and filtering logic, the heart of the skill

`scripts/build_queue.py` implements this section as a pure function over candidates, so every rule is testable without a platform:

1. **Confirmed first out.** Confirmed items, and duplicates of confirmed items, are excluded and counted.
2. **Filters counted.** Kind, explicit language, language-exclude title terms, topic include and exclude terms, and the backlog window are applied per source, each exclusion counted in the per-source report. An item whose kind cannot be established for a shorts-only or long-only source is excluded as unknown-kind, counted, never guessed in. A dateless fallback item inside a backlog window is kept and counted as unknown-date-in-window, because its source order is the only evidence; the ledger markers, not an invented date, bound the slice.
3. **Duplicates detected.** Same platform channel, normalised title and duration, or the same video id: the first in queue order stays in place, the others are listed separately after the reserves in the report, flagged with what they duplicate, and excluded from the delivery link. A duplicate reference to a missing or self id is counted invalid and ignored.
4. **Source priority first, newest first inside each priority.** Unknown dates sort after dated items inside their priority, keeping source order, which is the order a dateless fallback list provides. **No precedence for in-progress, pending or previously queued items**: an unfinished item keeps only its priority-and-date place.
5. **Mixing only when configured.** Mixing weights interleave priorities in that ratio. Mixing stays inside the chosen platform unless the user explicitly sets one-platform-per-drive to false; then platform segments are prepared before departure and any switch happens only while parked, declared in the checklist.
6. **One platform per drive** by default. The platform of the highest priority wins when it can fill at least half the drive; otherwise the platform that fills most wins and the priority loss is declared.
7. **Trip-filling item.** When the first item alone covers the sized budget, it is the whole queue: no fillers from other priorities or platforms, no reserves behind a link that cannot be reached safely.
8. **Sizing.** Nominal content minutes are drive minutes times speed, minus the advertising margin of the plan that will actually play (a paid plan carries no margin unless one is declared), plus a capped number of reserve items for traffic. Strict order: once an item does not fit, no later item jumps ahead of it; the rest are reserves, then remaining backlog, counted per source so a sliced backlog is visible without title-by-title matching.
9. **Unknowns declared, never fatal.** An unknown date or duration never fails the queue and is never guessed into a total: the queue is labelled partial with the unknown counted, and sizing stops beyond an item of unknown duration.
10. **Per-source report complete.** Every configured source reports candidates, confirmed excluded, each filter count, duplicates, queued, reserves, remaining backlog, other-platform exclusions, unknown dates and durations, fetch outcome, provenance and errors, and the buckets sum to the candidate count, so a missing new item is noticed by the system, not by the user on the road.

## Delivery link and checklist

For video platforms, one playlist link in listening order, built by the queue builder and never above the cap: items beyond the cap are named as omitted, never silently dropped. Before delivering, verify the link resolves to a playlist with `scripts/build_queue.py --verify-link <url>` (the platform redirects to the first item carrying a `list=` parameter). A queue is ready only with a verified link; if verification fails, deliver the summary declaring the link unverified and the manual step, never presenting it as ready. For podcast apps, the episode link. The checklist is derived from the chosen platform and plan: audio connected, open the link while parked, set the speed, use the configured fallback speed when the content is too fast (set before departure, never remotely), free-plan advertisements left playing untouched, and free-plan background-playback limits named as manual constraints. Remote start, when configured, is conditional: only on the user's explicit request in the moment, only when the target device is already active, with the prerequisite declared — opening the app alone does not register the device; pressing play once does.

## Procedure

1. The user invokes the queue by phrase, button or Space, optionally with a different drive duration. No preliminary questions when sources are configured: prepare and deliver.
2. Read the local ledger (the user's listening register): confirmed markers per source, pending queue, setup. The ledger lives in the user's instance, never in this repository. Marker semantics are fine-grained: confirmed means the user reported listening; pending confirmation means queued, not listened; in-progress means started, with no queue precedence. Markers move to confirmed only on the user's report of how far they got; never assume they listened to everything.
3. Fetch every configured source through the fallback chain; keep each source outcome and provenance for the report.
4. Semantic pre-filter, by the agent, before the builder: when a source declares a semantic `topic_filter` or a language the metadata cannot prove, judge titles and metadata yourself and mark each candidate `topic_match` true or false and its explicit `language` where you can establish it. The builder executes term filters and counts; it never executes a semantic description as search terms.
5. Build the queue with the pure builder: flatten every source `candidates` list into one `candidates` array and pass the whole fetch result as `source_reports`, with the same configuration.
6. Verify the delivery link, then deliver one ready link on its own line with a clear label, what the queue contains and why, estimated duration at the configured speed, coverage (complete or partial, with what is missing or unknown), the per-source outcomes including failures and fallbacks, and the plan-derived checklist.
7. Update the ledger: the queue marked pending confirmation with date and item identifiers, confirmed markers unchanged.

Completion criteria, all checkable before delivery: every source reported an outcome; filters, duplicates and backlog remainder are counted; reserves are capped; coverage is stated honestly with unknowns declared; the link is within the cap and verified to resolve for a ready queue, or the delivery declares it unverified and not ready; the checklist matches the platform and plan that will play; nothing in the delivery needs the phone while driving.

## Limits never to promise

- No direct control of the user's apps. The only platform listening state read is the optional completed flag a podcast helper already returns, declared as optional data; markers otherwise live in the ledger and move only on the user's report.
- No remote playback-speed change; the user sets speed and fallback speed before departure.
- No automatic platform switch mid-drive.
- A home-screen button or shortcut depends on the phone platform; declare exactly which steps remain manual instead of promising one click.
- Automatic fetching covers the platforms the scripts implement; other channels enter as configured sources with the declared manual or agent-checked path, never pretend coverage.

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
