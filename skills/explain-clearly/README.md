# explain-clearly

Explains any substantive or technical topic so you truly understand it, every time, without waiting for you to ask for clarity. It also holds the output contract every other skill follows: standalone chat, gradual concepts, declared language, readable documents.

## How it works

```mermaid
flowchart TD
    A[Your question or topic] --> M[Concept map: mental model, concepts in order, one concrete case, the view]
    M --> B[Answer in one line]
    B --> C[Logics, architectures, ideas]
    C --> D[Technical depth, balanced on need and importance]
    D --> E[Verdict]
    E --> F[Decisions that remain yours]
    B -.-> G[Deep document: proof and detail, appendices separate]
```

The answer comes first. Then comes the context from the basics. Then the logic of the thing, and only then how it is built, with a real deep dive after the ideas.

There is no cap on themes or length. Rich material gets a longer, well-structured explanation, never a denser one. The chat message is understandable on its own, without opening any document, and carries what changes the concept, the difference, the verdict or the decision; minor defects and unverified angles live in the deep layer when one exists, otherwise they are named in the one-line remaining-theme map as unexplained and offered. Comparisons show both logics, the concrete difference and a verdict for every theme explained in chat, with deferred themes named in the map and treated the same way in the deep layer — never a scoreboard. When you ask for more, it asks which single theme to deepen instead of expanding everything, unless you explicitly ask for everything.

Three layers, none optional. This skill orchestrates: answer, concept order, depth, verdict, decisions. Language and context follow the wait-what logic practically always: context first, simplified technical language with measurable rules, declared glossary, concepts one at a time. The visual layer follows the show-me logic almost always: the smallest view that makes the point clear, mandatory for architecture, flow, state and comparisons between systems, in the form your surface actually renders — a graphic element, table or text tree in chat, a rendered image in a document, Mermaid only where it renders — with a declared exception when a view is omitted — under the trigger the only exceptions are an explicit user request for text only or a surface that cannot carry any view, both declared. Before writing, the concept map is built: the mental model in one plain sentence, the concepts the explanation stands on in the order you meet them, base concepts re-presented briefly even when already known, one concrete case crossing the whole system, and the view decided.

Terminology follows a general procedure, never a word list: established technical terms stay in their established form and are explained plainly at first use, never translated literally into an everyday word; ordinary concepts use the plain native word; calques are rewritten; your own term wins, unless it is itself a literal translation of an established term, which is then kept and explained. Every theme gives meaning before technique: why it exists, what it means, a concrete example, then mechanism and verdict. Every abstract idea gets a concrete example. Sentences tend to stay under 25 words, one new concept per sentence, one word per concept: attention thresholds, not caps, so a long sentence is split or justified and never compressed. A scheduled or delegated report reaches you without recompression, glossary, examples and view intact.

The sister skills `wait-what` and `show-me` are declared external optional enhancers, with origin, licence and installation in the catalog and in [the external tools guide](../../docs/external-tools.md). When one is visible in the agent's skill list, by canonical name or register-matched alias, and model-invocable under the confirmed adaptation recorded in the register, it is opened and used directly for its layer, this contract prevailing in conflict. A visible original without that adaptation stays user-invoked and is not opened by the model; this skill's preventive fallback governs, equally rigorous and not a summary, declared once per conversation or run only when configuration says it is installed but invisible, or the user asks. Nothing of theirs is copied into this package.

Language follows your explicit request, then your local configuration, then the conversation. B2 English, clear correct Italian, plain native wording in any language. A final pass checks for calques.

Documents follow a format contract. Unwrapped paragraphs, one top-level heading, a map above 300 lines, appendices as separate linked files, readable on a phone. The bundled warning checker runs on every delivered unit, document files together, and warnings are grouped by class and file with complete counts and at most two examples per cluster, a sample and not the full list, and every cluster is dispositioned with a declared reason — fixed, declared evidence appendix, verified description of the analysed system, or faithful quotation — a mixed cluster split by reason in the disposition record, with zero undispositioned; delegated notes are normalised by whoever signs the delivery, never pasted as returned. A rich analysis is read by an independent fresh reader under a shipped rubric, or that absence is declared with its reason. And every promised object is delivered in its native, openable form — document as attachment, Space as working object, link verified, copy-ready text ready to copy — checked before sending; a raw path in chat is not delivery, and on any surface you can open a deliverable is cited only with its openable object present there, delivered or labelled draft under review, or not cited at all.

When you cannot evaluate a choice yourself, Muse investigates autonomously. It recommends the best, cleanest and most general solution, with the evidence for it.

## Data levels

This skill needs no personal data at any level.

| Field | Class | Without it |
| --- | --- | --- |
| Topic and material you provide | Necessary, not stored | Nothing to explain. |
| Learned style rules and approved examples | Optional, stored locally | Defaults apply. |
| Anything else about you | Never requested | — |

## Portability

Portability: **portable**. This is a plain-text method. It works in Muse and in any assistant that reads skill instructions. No connectors, no scheduled jobs, no device access. Prerequisites: Python 3, optional, only for the bundled warning checker `scripts/check_explanation.py`, which warns about long sentences, cap formulations, recompression wording, diagram code on a non-rendering surface and a missing view in a substantive explanation or under the trigger. Warnings are attention signals, never a gate and never a CI check; comprehension is judged by a fresh reader. The checker ships with this skill only: items installed without explain-clearly carry the core self-check and no automatic warning.

## Example

You ask: "Should I use a queue or call the service directly?" You get the one-line answer first, then the logic of each option with an example from your own system, the technical difference that matters, a verdict, and the one decision that remains yours. A small comparison table sits beside the explanation in chat. The full evidence table lives in the document.
