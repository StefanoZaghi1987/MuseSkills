# Automation recipes

An automation recipe describes scheduled background work: cadence, rules, behaviour on error, and when to stay silent. Recipes are opt-in modules. Nothing here runs until you ask your Muse to set it up, and each recipe declares the configuration it needs.

- [voice-note-processor](voice-note-processor/README.md) — periodic processing of forwarded notes and Space requests, silent when nothing is pending.
- [driving-listening-sync](driving-listening-sync/README.md) — scheduled source sync with visible per-source report, silent when unchanged.
- [repository-watch](repository-watch/README.md) — daily read-only watch of a repository you learn from, comparative analysis when it changes, silence when it does not.
