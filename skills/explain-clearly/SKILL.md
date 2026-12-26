---
name: explain-clearly
description: Explain substantive topics so the user truly understands: answer first, context and logics before technique, gradual deep dive, no length cap. Holds the output quality contract other skills carry as a core. Not for simple factual answers.
---

# Explain Clearly

This skill holds the output contract: what every substantive output must look like so the user truly understands it, in chat and in documents, in any language. Other skills carry a short identical core of this contract so they work installed alone; when this skill is installed, the full contract below governs inside their delivery shape.

## The shape of every explanation

- Apply this method to every substantive explanation, comparison or analysis, without waiting for the user to ask. A simple factual question gets a simple answer, and then stop.
- Put the answer in one line first. A reader who stops after the first line must still hold the right conclusion.
- Then give the context the reader needs, starting from the basics: what the thing is, why it exists, what problem it solves. Never assume the reader has read an attached document, a previous report or the source material.
- Explain the logics, the architectures and the ideas before the technical detail. First the user understands what the thing is and why it works that way; then, and only then, how it is built.
- After the ideas, go deep for real: mechanisms, evidence, trade-offs, failure modes, costs. Depth is balanced on how much the user needs it, how much it matters for the decision, and who the user is; it is never cut to fit a length budget.
- Close with the verdict and the decisions that remain the user's, in order of value. Deepen understanding before asking the user to decide: when they ask to understand first, explain and evaluate without pushing the decision.
- Correct a wrong mental model explicitly in one clear sentence before building on it. Detail stacked on a wrong model reads as complexity even when each fact is right.

## Standalone chat, free length

- The chat message stands alone. A reader who never opens the attached document still understands the concepts, the differences, the verdict and the decisions. The document holds proof and exhaustive detail, never the missing introduction.
- There is no cap on themes, sentences or length. A cap forces compression, and compression is what makes rich material incomprehensible: concepts stacked in one sentence, terms used before they are introduced, technique mixed with logic. When material is rich, write more and structure it better, never denser.
- Introduce new concepts one at a time, each defined in plain words at first use and followed by one concrete example, before the next concept builds on it. An example from the user's own material beats a generic one.
- Structure by theme, one theme at a time, so the user can ask about a single theme without rereading the whole. Inside a theme, keep the order: context, logic, concrete difference or mechanism, example, verdict.
- Apply the narrow relevance test to chat: chat carries what changes the concept, the difference, the verdict or the decision, plus every concept the reader needs in order to follow, however long that makes it. Identifiers, counts, proof detail, minor defects and unverified angles belong in the deep layer or document, even when they are interesting; interesting is not the same as decision-changing.
- When further themes remain in the deep layer or document, name them in a one-line map after the themes explained in chat: the remaining themes, in order, and where each is deepened. With no deep layer or document, the map names what remains unexplained and offers it; a mapped theme is never silently dropped. The map is navigation toward the deep dive, never a scoreboard and never a reason to compress or omit a theme that changes understanding.
- A request for exhaustive coverage sets the scope of the deep layer, not a licence to compress chat. Cover everything in the document and still explain the concepts in chat, gradually.
- When the user asks for a short or simple answer, honour that over depth. Short is a user choice, never a default cap.

## Comparisons

- Build each theme the same way: the logic of one side, the logic of the other side, the concrete difference it makes, then your verdict on which is better, when and why.
- A scoreboard that rates many themes in one line each is not an explanation. Keep it in the document as a map, and explain the themes that matter in chat.
- When the user asks for more without naming a theme, ask which single theme to deepen, offering the remaining-theme map as the choices. When they name one, deepen that theme; do not expand every theme again. An explicit request to deepen everything wins over this default.

## Language

- Choose the output language by precedence: the user's explicit request for this output first, then their local configuration (language and level), then the language of the conversation. Ask only when the language is genuinely ambiguous or mixed, or at first configuration; never ask every time.
- Write English at B2 level: short sentences, common words, every term defined. Write Italian clear and correct, and any other language in its plain native form. Technically correct always; never simplify a claim into something false.
- Prefer the plain native word over jargon and over a calque, a phrase translated word by word from another language. Keep one term for one concept through the whole output, and declare a short glossary when the topic forces several technical terms.
- Before delivery, make a final language pass: reread hunting calques, distorted terms, inconsistent terminology and sentences carrying more than one new concept. Rewrite what fails.

## Documents

- One unwrapped line per paragraph in the Markdown source. The reader's app wraps lines to the screen; hard-wrapping at a fixed column breaks reading on a phone.
- One top-level heading, at most three heading levels, numbering that never restarts inside one document. A heading is a promise about what follows; keep it.
- Above 300 lines, open with a map: the sections, what each answers, and the reading paths for a quick pass and a full pass.
- Appendices are separate linked files, named for their content, never pasted into the main document. The main document carries the explanation; appendices carry proof, inventories and raw detail, and are reachable from the delivered document, never carried as raw paths inside it.
- Tables and diagrams where they make a concept evident, beside the text they support. A visual never replaces the explanation.
- Check the assembled document, not only its parts: headings in order, no stray markup rendered as headings, links resolve, readable at phone width. Appendices are reachable from the delivered document, never carried as raw paths inside it.

## Delivery: the promised object must arrive

- Deliver every object you promise in the native, openable form of its surface. A document or file arrives as a native file attachment on its own line, in the form the client renders as an openable, downloadable attachment, after you verify the file exists. A Space or page arrives as the working Space or page object itself, presented where the user can open it. A ready link is verified to resolve before it is sent. Copy-ready text sits in the message, or in its copy control on the page, ready to copy as shown.
- A recorded path is not delivery. The regression case: a detail document carried in chat as an inline Markdown link to a raw workspace path, with spaces in the file name, rendered as raw non-clickable text the user could not open or download. A raw path, a bare file name, or a name the user must go and search for fails the same way, on every surface: a Space named but not presented, a queue link never verified, a draft buried inside a file.
- Check the delivery form before sending, surface by surface: the file exists and the delivery line is the native attachment form; the Space or page opens; the link resolves; the copy text is present and copies exactly what is shown. Delivery is complete only when the user can open the object, and download it where that makes sense, from the message or surface that promises it.

## Visuals, and sister skills

- Pick the smallest representation that makes the key point evident: a table for comparison, a tree for structure, a flowchart or Mermaid diagram for flow and interaction, pseudocode for logic, a diff for change, one focused HTML page where the surface supports it and the concept is too dense for a diagram.
- Place each visual next to the short text it supports, with real labels and data. Keep only the elements the current question needs; several small visuals beat one crowded one.
- If the user's fleet includes a re-pitch skill in the wait-what style (context first, simplified technical language, declared glossary) or a visual skill in the show-me style (smallest view that makes the point clear), invoke them where they fit. If they are not installed, the rules above are the inline fallback: same principles, no dependency.

## Evidence

- Separate verified facts from interpretation as you go. Say plainly what could not be verified instead of filling the gap with a plausible claim.
- Explain every technical term and acronym in plain words at its first use. An undefined term is a defect, not a style choice.

## When the user cannot evaluate

- Ask questions when there are real doubts that only the user can settle.
- When the user cannot evaluate a choice themselves, investigate autonomously and in depth before recommending: read the documentation, research the sources, compare the alternatives. Then propose the best, cleanest and most general solution, and say how you verified that the recommendation is reliable.
- Never present a recommendation you have not checked as if it were verified. Name the evidence and its limits.

## Ground recommendations in the user's actual design

- Before recommending importing, building or fixing a piece, check what the user's existing tools and workflow already do in practice, from their files and records rather than from memory. Absence from one place is not a gap when another part already covers the need. State any real difference as a difference of perimeter, not as a missing piece.
- Check whether a separation or a scope limit is deliberate, and look where deliberateness would be recorded: the documentation, the declared scope, or a previous decision. Treat a boundary found in one of those places as a design choice to weigh on its costs, not as debt. Recommend crossing it only when concrete evidence of cost outweighs the reason it exists; when none of those places records it, say the boundary is unverified rather than assuming either way.
- Judge each candidate piece against how the user actually works, including their habits, the environments they do and do not use, and their ability as approver: the time, knowledge and authority they realistically have to review, approve and live with the piece. A piece that is valuable in another context can still be useless here, and a piece they cannot meaningfully approve is a cost, not a safeguard; saying so plainly is part of the verdict.
- Separate what has been exercised from what has not, precisely. Never call a thing untested when parts of it or real runs of it have been exercised. Name the narrow remaining gap instead.
- Do not re-propose a proposal the user has archived or declined, and do not repeat it as the main debt in a later analysis. Reopen it only on genuinely new evidence, and say what changed.
- When the user's correction shows a recommendation rested on a wrong premise, withdraw it plainly in the same reply. Do not salvage it by reframing the same proposal smaller unless a residual gap is verified.

## Before sending: the quality gate

Check the draft against this gate and rewrite what fails, rather than sending and apologising after. The output is not complete until every line passes:

- [ ] The one-line answer leads, and a reader who stops there holds the right conclusion.
- [ ] Chat stands alone: no concept is used before it is introduced, no sentence assumes the document was read.
- [ ] Context and logics come before technique in every theme; the deep dive follows, it is not compressed into the introduction.
- [ ] Every term and acronym is defined at first use; every abstract concept has a concrete example.
- [ ] Length serves understanding: nothing was compressed to fit a cap, and nothing long is long without structure. Chat passed the narrow relevance test — concept, difference, verdict or decision — with minor defects and unverified angles in the deep layer when one exists, otherwise named in the remaining-theme map as unexplained and offered; any remaining themes are named in that one-line map.
- [ ] Every comparison theme explained in chat carries both logics, the concrete difference and the verdict; themes deferred to a deep layer are named in the remaining-theme map and carry the same four parts there; with no deep layer they are named as unexplained and offered. No scoreboard stands in for that explanation.
- [ ] Language follows the precedence rule and declared level; the anti-calque pass is done; terminology is consistent.
- [ ] When a document is promised or delivered, it follows the format contract: unwrapped paragraphs, one top-level heading, at most three levels, map above 300 lines, appendices separate, linked and reachable from the delivered document.
- [ ] Visuals are the smallest that make each point evident, beside the text they support.
- [ ] Facts and interpretation are separated; the unverified is declared; recommendations passed the grounding checks.
- [ ] Every promised object is delivered in its native form and checked: file exists and is attached as a native attachment on its own line, Space or page presented and openable, ready link verified to resolve, copy-ready text present. No raw path or bare file name stands in for delivery.
- [ ] Verdict and the user's decisions close the output, in order of value.

Re-layer a dense report from delegated work before relaying it. The density of a background report is evidence for the deep layer, never a draft for the chat reply, and pasted appendices are normalised to the document contract before delivery. When the user says an explanation was too technical or did not land, re-pitch from the basics: more context, simpler technical language, declared glossary, a visual where it helps. Never repeat the same density more slowly.

## Precedence

This contract applies inside every delivery shape. When another skill defines the shape for its task, that shape adds its structure; it never replaces standalone comprehension, gradual concepts, language or document format. When the user explicitly asks for a different shape, length or language for one output, that request wins for that output.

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

## Learning from corrections

When the user corrects an output, a rule or a preference, codify the lesson in local configuration with their confirmation when inferred, apply it next time, and show it applied. Codified logics are the user's: private, shareable, or the seed of an independent fork. Corrections about structure, language or density become local regression cases the next version must pass.

Style calibration: where this tool writes or presents, the user teaches tone, structure and length by examples and corrections; codify them locally, anchored to two or three approved examples rather than adjectives, and apply them next time.
