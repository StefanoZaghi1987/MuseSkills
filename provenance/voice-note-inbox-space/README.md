# Provenance: voice-note-inbox-space

The inbox surface for the voice-note skill: cards waiting for a reply, urgency visible, drafts ready to copy. It exists so forwarded notes are never lost in a chat scroll.

## Generalisation inventory

Anonymous summary of the classified inventory for this item. The private inventory lists every unit with its pointer. The counts below are exactly the units in that list, grouped by class. A unit is one behaviour, rule or mechanism that differed between the local instance and the released version. Hardening added later by review, with no local counterpart, is listed separately in the private inventory and is not counted here.

- Preserved with pointer: 17
- Personal or platform, excluded: 3
- Deliberate simplification, approved trade-off: 2
- Obsolete, dropped: 2
- General logic lost, still to recover: 0
- Unclassified: 0
- Recreation from zero: passed, structural only for this item. The shared run is recorded in provenance/voice-note-inbox/recreation-from-zero.md; its Space cases (sender-to-confirm state, flat-draft fallback, background only with the automation) passed against this template text. No live Space was built, so layout and interaction behaviour are not claimed as passed live.

The 17 preserved units: waiting list ordered by urgency and waiting time; card detail with themes, selectable points, uncertain passages and expandable transcript; immediate draft and copy updates; three segmented style variants; regeneration requests carrying style, points and note; dictation cleaning; recorded-reply transcription; process-now retry; replied, archive and confirmed deletion; explicit states; private-by-default surface; mobile-first presentation without truncation traps; delivery as the working Space object; pending requests closed only after delivery; anti-cooling regeneration; the shared segment schema; learning from corrections.

Deliberately left out, by class.

Personal or platform, correctly excluded: the live Space name and cards; live layout and wiring specifics; real sender data.

Deliberate simplifications, approved trade-offs: a template specification instead of shipped live Space code; an optional module, with chat-only use complete.

Obsolete, correctly dropped: expecting legacy localised register fields; pending requests waiting for a chat nudge.
