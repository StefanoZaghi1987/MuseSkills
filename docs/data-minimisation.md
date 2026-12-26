# Data minimisation and the three data levels

Every tool in this repository is built on one rule: **use only the personal data that is really necessary, and let the user choose what to share.**

## The three layers

```mermaid
flowchart LR
    A[Public procedure<br/>in this repository] --> D[Working tool]
    B[Your configuration<br/>local, minimal, editable] --> D
    C[Your data and state<br/>local, never published] --> D
```

- **Public procedure**: skills, templates and recipes. Generic, fictional examples only.
- **User configuration**: sources, priorities, preferences, rules. Local, minimal, editable at any time, never in the repository.
- **Personal data and state**: registers, ledgers, transcripts, profiles. Local, never in the repository, deletable on request.

## Necessary, optional, never requested

Each item declares every data field it could use in one of three classes:

- **Necessary**: the tool cannot work without it, so it is asked on the spot. A destination for parking, a voice note for the inbox.
- **Optional**: stored configuration that improves the tool. Sources and priorities, reply style, saved places. Every optional field is editable and removable.
- **Never requested**: data the tool deliberately does not need. The driving queue needs a duration, not your location or route. Naming this class is a design act: it stops well-meaning over-collection.

If an implementation uses information that turns out unnecessary or misleading, the correct move is to remove it from the design, not to keep asking other users for it.

## Zero stored, partial, complete

Every tool works at three stored-data levels. Inputs needed on the spot, stored configuration, stored history and technical prerequisites are declared separately, so zero never promises more autonomy than exists., and declares in advance what is gained and lost at each:

- **Zero data**: nothing stored. The tool asks on the spot or uses sensible defaults. Parking from a destination alone; a queue from sources you name once.
- **Partial data**: some configuration. Reduced but useful function, with the reduction declared, not discovered.
- **Complete data**: full configuration and state. The full function, including memory of what already happened.

Moving between levels is the user's choice at any time: share more for more function, delete configuration and fall back gracefully. Removal of an item preserves configuration and data until deletion is explicitly requested, so changing your mind is cheap in both directions.
