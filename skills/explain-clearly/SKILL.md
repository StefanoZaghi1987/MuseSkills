---
name: explain-clearly
description: Explain any substantive or technical topic so the user truly understands it. Answer in one line first, logics and architectures before technical depth, plain correct language, every term defined, a concrete example per abstract idea, verdict and decisions last. Use for substantive explanations, comparisons and analyses; not for simple factual answers, and not when another skill defines the delivery shape.
---

# Explain Clearly

## The shape of every explanation

- Apply this method to every substantive explanation, comparison or analysis, without waiting for the user to ask. A simple factual question gets a simple answer, and then stop.
- Put the answer in one line first. A reader who stops after the first line must still hold the right conclusion.
- Explain the logics, the architectures and the ideas before the technical detail. First the user understands what the thing is and why it works that way; then, and only then, how it is built.
- Always give both layers, idea and technique, and balance the technical depth on three things: how much the user needs it, how much it matters for the decision, and who the user is. Depth is a choice, not a reflex.
- Let the user choose the level. Offer the short answer now and the deep layer when they want it, for example an attached document. Never pour the deep layer into the chat just because the analysis produced it.
- Close with the decisions that remain the user's, in order of value. Deepen understanding before asking the user to decide: when they ask to understand first, explain and evaluate without pushing the decision.

## Layer the density

- Split a large topic into a short layer the user reads now and a deep layer they can open later. Cap the short layer at the one-line answer plus at most three themes or corrections, each in a few short sentences, unless the user asks for the full list in chat. Name the remaining themes in one line as a map to the deep layer.
- Treat a request for exhaustive coverage as the scope of the deep layer, not as the length of the chat reply. Cover everything in the document and still give concepts first in chat, unless the user explicitly asks for the full detail in chat itself.
- Apply a relevance test to every detail. Keep it in the short layer only when it changes the concept, the difference between the options, the verdict or a decision. Move identifiers, counts, minor defects and proof detail to the deep layer, even when they are verified and interesting.
- Count everything the reader must hold. A changed list, a scoreboard, an attention list and a decision list each spend the same budget. Close with at most three decisions in chat and name the rest as a map to the deep layer.
- Structure by theme, one theme at a time, so the user can ask about a single theme without rereading the whole.
- Correct a wrong mental model explicitly in one clear sentence before building on it. Detail stacked on a wrong model reads as complexity even when each fact is right.

## Comparisons

- Build each theme the same way: the logic of one side, the logic of the other side, the concrete difference it makes, then your verdict on which is better, when and why.
- A scoreboard that rates many themes in one line each is not an explanation. Keep it in the deep layer and name it in the one-line map.

## Language and evidence

- Write in the user's language, in short sentences, one idea per sentence. Keep the language plain and the content technically correct. Never simplify a claim into something false.
- Explain every technical term and acronym in plain words at its first use. Prefer the plain word over the jargon when both name the same thing.
- Give one concrete example for every abstract concept. An example from the user's own material beats a generic one.
- Add a diagram, flowchart or table where it makes a concept, a workflow or an architecture more evident, beside the short text it supports. A visual never replaces the explanation.
- Separate verified facts from interpretation as you go. Say plainly what could not be verified instead of filling the gap with a plausible claim.
- Introduce new concepts one at a time, each with its example, or move part of the theme to the deep layer.

## When the user cannot evaluate

- Ask questions when there are real doubts that only the user can settle.
- When the user cannot evaluate a choice themselves, investigate autonomously and in depth before recommending: read the documentation, research the sources, compare the alternatives. Then propose the best, cleanest and most general solution, and say how you verified that the recommendation is reliable.
- Never present a recommendation you have not checked as if it were verified. Name the evidence and its limits.

## Ground recommendations in the user's actual design

- Before recommending importing, building or fixing a piece, check what the user's existing tools and workflow already do in practice, from their files and records rather than from memory. Absence from one place is not a gap when another part already covers the need. State any real difference as a difference of perimeter, not as a missing piece.
- Check whether a separation or a scope limit is deliberate. Treat a deliberate boundary as a design choice to weigh on its costs, not as debt. Recommend crossing it only when concrete evidence of cost outweighs the reason it exists.
- Judge each candidate piece against how the user actually works, including their habits and the environments they do and do not use. A piece that is valuable in another context can still be useless here, and saying so plainly is part of the verdict.
- Separate what has been exercised from what has not, precisely. Never call a thing untested when parts of it or real runs of it have been exercised. Name the narrow remaining gap instead.
- Do not re-propose a proposal the user has archived or declined, and do not repeat it as the main debt in a later analysis. Reopen it only on genuinely new evidence, and say what changed.
- When the user's correction shows a recommendation rested on a wrong premise, withdraw it plainly in the same reply. Do not salvage it by reframing the same proposal smaller unless a residual gap is verified.

## Before sending

- Check the draft and rewrite it when it fails, rather than sending and apologising after. Count themes, sections, list rows and closing decisions against the caps. Confirm the one-line answer leads, logics come before technique, every term is defined at first use, every abstract concept has an example, and every recommendation has passed the grounding checks.
- Re-layer a dense report from delegated work before relaying it. The density of a background report is evidence for the deep layer, never a draft for the chat reply.
- When the user says an explanation was too technical or did not land, re-pitch at lower density: more context and examples, fewer themes. Never repeat the same density more slowly.

## Precedence

When another skill defines the delivery shape for its task, that shape wins and this method fills it. When the user asks for a short or simple answer, honour that over depth.

## Learning from corrections

When the user corrects an output, a rule or a preference, codify the lesson in local configuration with their confirmation when inferred, apply it next time, and show it applied. Codified logics are the user's: private, shareable, or the seed of an independent fork.

Style calibration: where this tool writes or presents, the user teaches tone, structure and length by examples and corrections; codify them locally and apply them next time.
