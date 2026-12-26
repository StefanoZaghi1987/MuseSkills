# Sender profile example (fictional)

The stored profile is one JSON file per sender in the `profiles/` folder
beside the register, shaped by `schema/sender-profile.schema.json` and
checked with `scripts/inbox.py validate-profile`. The fictional example
is `sender-profile.example.json` beside this file.

Address precedence for a draft toward this sender is mechanisable: the
profile's `form_of_address` when declared and not `auto` (here
`informal`, overriding the configuration in drafts only), then the
configuration, then the conversation's own usage. Levels are `informal`,
`formal`, `honorific`, `auto` and `custom` with its declared form.

Profiles live only in the user's inbox data folder, are deletable on
request, and never enter general memory.
