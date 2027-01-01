# Data minimisation and the three data levels

Every tool in this repository follows one rule. **Use only the personal data that is really necessary. Let the user choose what to share.**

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

Information may turn out unnecessary or misleading. Then remove it from the design. Do not keep asking other users for it.

## Zero stored, partial, complete

Every tool works at three stored-data levels. Inputs needed on the spot are declared separately. Stored configuration, stored history and technical prerequisites are also declared separately. So zero never promises more autonomy than exists. Each level declares in advance what is gained and lost:

- **Zero data**: nothing stored. The tool asks on the spot or uses sensible defaults. Parking from a destination alone; a queue from sources you name once.
- **Partial data**: some configuration. Reduced but useful function, with the reduction declared, not discovered.
- **Complete data**: full configuration and state. The full function, including memory of what already happened.

Moving between levels is the user's choice at any time. Share more for more function. Delete configuration and fall back gracefully. Removal of an item preserves configuration and data until deletion is explicitly requested. Changing your mind is cheap in both directions.

For example, a parking tool can work from one destination you name now. Saved places are optional configuration. Your home address is not needed just to find parking near a destination. During [installation](installation.md), the prompt asks only the minimum configuration for items you chose. It explains what each answer changes before you decide.
