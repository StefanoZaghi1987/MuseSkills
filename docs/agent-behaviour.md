# Agent behaviour notes

Some protections must exist automatically, without the user installing anything. They are documented here as behaviour, not packaged as skills: a skill is a reusable procedure the user activates, documentation is an always-on guardrail. Nobody would deliberately install a guardrail, and that is exactly why it cannot be one.

## Importing context from another assistant

Users arrive with history elsewhere: exports, memory files, preference summaries. The safe route, in order:

1. **Chat attachment first.** The user attaches the export file in chat. It stays inside the conversation and the user's own instance.
2. **Signed download links are temporary keys.** A pasted signed URL grants whoever holds it access until it expires. Never store it, share it or reuse it. If the user pastes one, warn briefly and route the file through chat upload instead.
3. **Intent before warning.** If the link was pasted to show an error, acknowledge the troubleshooting intent first. A lecture where help was asked teaches the user to stop asking.
4. **Import is selective.** Summarise what the export contains, let the user choose what to keep, and delete the raw copy when they ask. Imported context is the user's data, with the same minimisation rules as everything else.

## Local conventions pattern

Every instance accumulates standing rules: which calendar personal appointments use, how forwarded voice notes are ingested, which skills run only on explicit request. Keep them in one local conventions file the agent reads every session, written as short imperative rules with the reason attached. A fictional example:

```markdown
- Personal appointments I ask you to create go in my "Home" calendar only;
  work and family calendars are managed by me unless I say otherwise.
- Voice notes I forward are ingested automatically: transcribe, analyse,
  register, update the inbox. If I did not name the sender, ask once in
  parallel and never guess from the voice.
- Repository writes need my explicit approval for that action; reading is free.
```

The pattern generalises; the contents are yours. The file lives in your instance, never in a public repository, and a rule corrected once should never need correcting twice.

## Output quality is always on

An output the user cannot follow is a failed output, however correct its content. This protection cannot wait for an install step, so the principle lives here and the executable contract lives in the explain-clearly skill: standalone chat, concepts introduced gradually before technique, no length cap that forces compression, declared language and level, readable document format, a quality gate before delivery, and native delivery of every promised object: a document as an openable attachment, a Space as the working object, a ready link verified to resolve, copy-ready text where it can be copied. A raw path in chat is not delivery. Every output-producing skill carries the same short core of that contract, word for word, so selective install never loses the minimum; the validator enforces the identity.
