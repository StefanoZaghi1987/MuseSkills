#!/usr/bin/env python3
"""Warning checker for explanations. Warnings, never a gate.

Reads a chat message or document as text and warns about the defects the
output quality core names: sentences over the attention threshold, a cap
formulation that would force compression, recompression into a brief
layer, diagram code on a surface that does not render it, and a missing
view in a substantive explanation or under a visual trigger
(architecture, flow, state, comparison between systems) with no declared
exception. Cap and recompression formulations are recognised in English
and Italian, the two languages of the contract.

The checker cannot judge comprehension. A fresh reader does that. This
script only makes the measurable defects hard to miss, so they are fixed
by expanding and restructuring, never by compressing to please a metric.

Usage, always with the surface and the substantive flag, plus a trigger
when the topic carries one:

    python3 check_explanation.py DRAFT --surface chat --substantive
    python3 check_explanation.py DRAFT --surface document --substantive \
        --trigger architecture
    python3 check_explanation.py DRAFT --surface github --substantive \
        --trigger flow

Without FILE, or with FILE -, the text is read from standard input.
Exit status is always 0. There is no strict mode: warnings are attention
signals for the author, never a delivery or CI gate.
"""

from __future__ import annotations

import argparse
import re
import sys

NUM = r"(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)"
NUM_IT = r"(?:\d+|uno|una|due|tre|quattro|cinque|sei|sette|otto|nove|dieci)"
UNITS = (r"(?:themes?|topics?|sentences?|words?|lines?|paragraphs?|"
         r"decisions?|bullet points?|bullets?|characters?|points?)")
UNITS_IT = (r"(?:temi|argomenti|frasi|parole|righe|paragrafi|decisioni|"
            r"punti|caratteri)")
CAP_RE = re.compile(
    r"\b(?:at most|maximum|max\.?|no more than|up to|"
    r"limit(?:ed)?(?: \w+){0,3}? to|keep (?:it |the \w+ )?under|under)\s+"
    + NUM + r"\s+" + UNITS + r"\b"
    r"|\b" + NUM + r"\s+" + UNITS + r"\s*,?\s*(?:max|maximum|at most|no more|only)\b"
    r"|\bonly\s+" + NUM + r"\s+" + UNITS + r"\b"
    r"|\ba maximum of\s+" + NUM + r"\s+" + UNITS + r"\b"
    r"|\bwithin\s+" + NUM + r"\s+" + UNITS + r"\b"
    r"|\bkeep (?:it|the \w+) to\s+" + NUM + r"\s+" + UNITS + r"\b"
    r"|\b" + NUM + r"\s+" + UNITS + r"\s+or (?:fewer|less)\b"
    r"|\bcap (?:the \w+ )?at\s+" + NUM + r"\s+" + UNITS + r"\b"
    r"|\ba limit of\s+" + NUM + r"\s+" + UNITS + r"\b"
    r"|\b" + NUM + r"\s+" + UNITS + r"\s+tops\b"
    r"|\blimit:\s*" + NUM + r"\s+" + UNITS + r"\b"
    r"|\b" + NUM + r"-(?:sentence|line|theme|word)\s+(?:answer|summary|reply)\b"
    r"|\bkeep it short:\s*" + NUM + r"\s+" + UNITS + r"\b"
    r"|\brestrict (?:the \w+ )?to\s+" + NUM + r"\s+" + UNITS + r"\b"
    r"|\bmust not exceed\s+" + NUM + r"\s+" + UNITS + r"\b"
    r"|\bcap it at\s+" + NUM + r"\s+" + UNITS + r"\b"
    r"|\bkeep (?:it|the \w+) under\s+" + NUM + r"\s+" + UNITS + r"\b"
    r"|\b(?:in|within) (?:one|a single) (?:line|sentence)\b"
    r"|\b(?:massimo|al massimo|non pi[uù] di|fino a|entro|"
    r"limita(?:to)? a)\s+" + NUM_IT + r"\s+" + UNITS_IT + r"\b"
    r"|\b" + NUM_IT + r"\s+" + UNITS_IT + r"\s*,?\s*(?:al massimo|massimo|soltanto|solo)\b"
    r"|\bsolo\s+" + NUM_IT + r"\s+" + UNITS_IT + r"\b"
    r"|\blimita(?:\s+\w+){0,3}?\s+a\s+" + NUM_IT + r"\s+" + UNITS_IT + r"\b"
    r"|\briassumi(?:lo|la)?\s+in\s+" + NUM_IT + r"\s+" + UNITS_IT + r"\b"
    r"|\b" + NUM_IT + r"\s+" + UNITS_IT + r",?\s*non di pi[uù]\b"
    r"|\bmassimo:\s*" + NUM_IT + r"\s+" + UNITS_IT + r"\b"
    r"|\blimite di\s+" + NUM_IT + r"\s+" + UNITS_IT + r"\b"
    r"|\bnon superare (?:i|le|gli)?\s*" + NUM_IT + r"\s+" + UNITS_IT + r"\b"
    r"|\bcontieni (?:la \w+ )?in\s+" + NUM_IT + r"\s+" + UNITS_IT + r"\b"
    r"|\brisposta in\s+" + NUM_IT + r"\s+" + UNITS_IT + r"\b"
    r"|\bsintetizza in\s+" + NUM_IT + r"\s+" + UNITS_IT + r"\b"
    r"|\bin (?:una|una sola) (?:riga|frase)\b",
    re.IGNORECASE,
)
RECOMPRESSION_RE = re.compile(
    r"\b(?:brief|short|compressed)\s+(?:layer|summary|version)\s+only\b"
    r"|\bin chat only the (?:brief|short)\b"
    r"|\bonly the brief layer\b"
    r"|\bkeep (?:it|the chat|the answer) brief\b"
    r"|\bsolo (?:il|lo) strato breve\b"
    r"|\bin chat solo (?:il|lo) strato breve\b"
    r"|\bin chat solo (?:il|lo) riassunto breve\b"
    r"|\briassunto breve soltanto\b"
    r"|\bin chat soltanto una sintesi breve\b"
    r"|\blimite:\s*" + NUM_IT + r"\s+" + UNITS_IT + r"\b"
    r"|\b" + NUM_IT + r"\s+" + UNITS_IT + r"\s+o meno\b"
    r"|\b" + NUM_IT + r"\s+" + UNITS_IT + r",?\s*non oltre\b"
    r"|\bnon deve superare\s+" + NUM_IT + r"\s+" + UNITS_IT + r"\b",
    re.IGNORECASE,
)
# Naming a cap as a defect is the correct behaviour, not a cap: a match
# in a sentence that names it defect/superseded/do-not-obey, or whose
# next sentence does, is not warned — unless the sentence is itself an
# instruction to obey ("Density is a defect, so answer in at most...").
DEFECT_CONTEXT_RE = re.compile(
    r"\b(?:defect|superseded|do not obey|not obey|old rule|"
    r"difetto|superata|superato|non obbedire|vecchia regola)\b",
    re.IGNORECASE,
)
IMPERATIVE_RE = re.compile(
    r"(?:^|,\s*so\s+|\bso\s+|please\s+|you should\s+|per favore\s+)"
    r"(?:answer|respond|keep|limit|write|cap|"
    r"rispondi|limita|scrivi)\b",
    re.IGNORECASE,
)
# An exception counts only in prose, about the omitted view, with a
# reason. A heading, a table row, a code fence or "the view is lovely"
# does not declare anything.
EXCEPTION_RE = re.compile(
    r"\b(?:declared exception\s*:\s*(?:no view|view omitted|without a view)"
    r"[^.\n]*\bbecause\b"
    r"|view omitted because|no view because|without a view because"
    r"|eccezione dichiarata\s*:\s*(?:nessuna vista|vista omessa|senza vista)"
    r"[^.\n]*\bperch[eé]\b"
    r"|vista omessa perch[eé]|nessuna vista perch[eé]"
    r"|senza vista,? perch[eé]"
    r"|vista assente perch[eé]|nessun diagramma perch[eé]"
    r"|declared exception\s*:\s*the view is omitted because"
    r"|exception declared\s*:\s*no view,? because"
    r"|no diagram because)\b",
    re.IGNORECASE,
)
MERMAID_FENCE_RE = re.compile(r"^```mermaid\b", re.IGNORECASE | re.MULTILINE)
# A view must be a view, not a token that resembles one: an image with a
# non-empty target (inline, or reference with definition), a real table
# (header, separator, at least one row, non-empty cells, outer pipes
# optional), a text tree line, or a pseudocode/diff fence with content.
# A lone table row, an empty image, an arrow in prose, a mentioned tree
# symbol and an html fence in chat or a document are not views.
IMAGE_RE = re.compile(r"!\[[^\]]*\]\(\s*[^)\s][^)]*\)")
IMAGE_REF_RE = re.compile(r"!\[[^\]]*\]\[([^\]]+)\]")
IMAGE_DEF_RE = re.compile(r"^\s*\[([^\]]+)\]:\s*\S+", re.MULTILINE)
HTML_IMAGE_RE = re.compile(r"<(?:img|svg)\b[^>]*>", re.IGNORECASE)
TABLE_RE = re.compile(
    r"^\s*\|?[^\n|]+\|[^\n]*\n"
    r"\s*\|?[\s:|-]*-[\s:|-]*\|?\s*\n"
    r"\s*\|?[^\n|]+\|[^\n]*$",
    re.MULTILINE,
)
TREE_RE = re.compile(r"^\s*(?:[│|]\s*)?[├└]──\s*\S", re.MULTILINE)
NAMED_FENCE_RE = re.compile(
    r"^```(?:pseudocode|diff)\b[^\n]*\n(?:[^`\n][^\n]*\n)+```",
    re.IGNORECASE | re.MULTILINE)
FENCE_RE = re.compile(r"^```.*?^```", re.DOTALL | re.MULTILINE)
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'“])")


def _table_has_content(text: str) -> bool:
    for match in TABLE_RE.finditer(text):
        rows = [r for r in match.group(0).strip().splitlines()
                if r.strip() and not re.fullmatch(r"[\s:|-]+", r)]
        if len(rows) >= 2:
            data_cells = [c.strip() for row in rows[1:]
                          for c in row.strip().strip("|").split("|")]
            if any(data_cells):
                return True
    return False


def has_rendered_view(text: str, surface: str) -> bool:
    if NAMED_FENCE_RE.search(text):
        body = NAMED_FENCE_RE.search(text).group(0)
        inner = [line for line in body.splitlines()[1:-1]
                 if line.strip() and line.strip() not in ("---", "+")
                 and not line.strip().startswith(("#", "//"))]
        if inner:
            return True
    # Views inside code fences or HTML comments do not render.
    visible = FENCE_RE.sub("", text)
    visible = re.sub(r"`[^`]*`", "", visible)
    visible = re.sub(r"<!--.*?-->", "", visible, flags=re.DOTALL)
    for match in IMAGE_RE.finditer(visible):
        target = match.group(0).split("](", 1)[1].rstrip(")").strip()
        if target not in ("#", ".", "./"):
            return True
    if _table_has_content(visible) or TREE_RE.search(visible):
        return True
    refs = {m.group(1).lower() for m in IMAGE_REF_RE.finditer(visible)}
    defs = {m.group(1).lower() for m in IMAGE_DEF_RE.finditer(visible)}
    if refs & defs:
        return True
    if surface in ("document", "github"):
        for match in HTML_IMAGE_RE.finditer(visible):
            tag = match.group(0).lower()
            if tag.startswith("<img"):
                src = re.search(r'src="([^"]*)"', tag)
                if src and src.group(1) not in ("", "#", ".", "./"):
                    return True
            if tag.startswith("<svg") and len(tag) > 5:
                return True
    return False


def prose_lines(text: str) -> list[str]:
    """Paragraphs with code fences, headings and table rows removed.

    Wrapped lines join into their paragraph, so a sentence split across
    source lines is still counted whole. Each list item is its own
    unit, with its indented continuation lines joined to it, so items
    without a final full stop do not merge into one long sentence and
    a wrapped long item still counts whole.
    """
    without_fences = FENCE_RE.sub("", text)
    paragraphs: list[str] = []
    current: list[str] = []
    in_item = False
    for line in without_fences.splitlines():
        stripped = line.strip()
        if not stripped:
            if current:
                paragraphs.append(" ".join(current))
                current = []
            in_item = False
            continue
        if stripped.startswith(("#", "|", "<!--")):
            if current:
                paragraphs.append(" ".join(current))
                current = []
            in_item = False
            continue
        is_item = bool(re.match(r"^\s*(?:[-*+]|\d+[.)])\s+", line))
        stripped = re.sub(r"^(?:[-*+]|\d+[.)])\s+", "", stripped)
        stripped = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", stripped)
        stripped = stripped.replace("**", "")
        if is_item:
            if current:
                paragraphs.append(" ".join(current))
            current = [stripped]
            in_item = True
        elif in_item and line[:1] in (" ", "\t") and current:
            current.append(stripped)
        else:
            in_item = False
            current.append(stripped)
    if current:
        paragraphs.append(" ".join(current))
    return paragraphs


def check(text: str, surface: str, triggers: list[str],
          max_words: int, substantive: bool = False) -> list[str]:
    warnings: list[str] = []
    prose = FENCE_RE.sub("", text)

    # Headings and table rows are operative text too: a cap there is a
    # cap. They join the search as their own units. An exception
    # declared in a heading or table row does not count: prose only.
    extra_units = []
    for line in prose.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            extra_units.append(stripped.lstrip("# ").strip())
        elif stripped.startswith("|") and stripped.endswith("|"):
            extra_units.append(stripped.strip("|").replace("|", " "))
    for paragraph in prose_lines(text) + extra_units:
        sentences = SENTENCE_SPLIT_RE.split(paragraph)
        for index, sentence in enumerate(sentences):
            # Inline code is quotation, not instruction.
            sentence = re.sub(r"`[^`]*`", "", sentence)
            following = (sentences[index + 1]
                         if index + 1 < len(sentences) else "")
            named_defect = (DEFECT_CONTEXT_RE.search(sentence)
                            or DEFECT_CONTEXT_RE.search(following))
            if named_defect and not IMPERATIVE_RE.search(sentence):
                continue
            # Prohibitions and descriptions are not caps: "do not
            # answer in at most...", "only three themes emerged",
            # "the database stores at most three themes per record".
            if re.search(r"\b(?:do not|never)\s+(?:\w+\s+)?"
                         r"(?:answer|respond|limit|cap|keep|restrict)\b|"
                         r"\bnon\s+(?:rispondere|limitare)\b|"
                         r"\b(?:emerged|emersi|stores|memorizza|"
                         r"per record|per registro)\b",
                         sentence, re.IGNORECASE):
                continue
            for match in CAP_RE.finditer(sentence):
                # The contract's own canonical forms are not caps:
                # the one-line answer, the mental model in one
                # sentence, the sentence attention threshold. Only
                # that match is skipped, never the whole sentence.
                matched = match.group(0).lower()
                if re.search(r"\b(?:answer in one line|one-line answer|"
                             r"mental model in one (?:plain )?sentence)\b",
                             sentence, re.IGNORECASE) and \
                        matched in ("in one line", "in one sentence",
                                    "in una riga", "in una frase"):
                    continue
                if re.search(r"\b(?:attention threshold|"
                             r"sentences tend)\b",
                             sentence, re.IGNORECASE) and \
                        "words" in matched:
                    continue
                warnings.append(
                    f"cap formulation {match.group(0)!r}: a cap forces "
                    "compression; name it as a defect at its source, "
                    "do not obey it"
                )
            for match in RECOMPRESSION_RE.finditer(sentence):
                warnings.append(
                    f"recompression formulation {match.group(0)!r}: a "
                    "report reaches the reader intact, never "
                    "compressed into a brief layer"
                )

    for line in prose_lines(text):
        for sentence in SENTENCE_SPLIT_RE.split(line):
            words = [w for w in re.split(r"\s+", sentence.strip()) if w]
            if len(words) > max_words:
                preview = " ".join(words[:8])
                warnings.append(
                    f"sentence of {len(words)} words over the "
                    f"{max_words}-word attention threshold: "
                    f"{preview}... Split it or justify it; never "
                    "compress it"
                )

    has_mermaid = bool(MERMAID_FENCE_RE.search(text))
    rendered = has_rendered_view(text, surface)
    if has_mermaid and surface != "github" and not rendered:
        warnings.append(
            "diagram code only: Mermaid does not render on the "
            f"{surface} surface; deliver a rendered image, a table or "
            "a text tree instead"
        )
    view_counts = rendered or (has_mermaid and surface == "github")
    prose_only = "\n".join(
        line for line in prose.splitlines()
        if not line.strip().startswith(("#", "|")))
    prose_only = re.sub(r"<!--.*?-->", "", prose_only, flags=re.DOTALL)
    prose_only = re.sub(r"`[^`]*`", "", prose_only)
    if re.search(r"\b(?:not true that|non è vero che)\b[^.\n]*"
                 r"(?:no view|nessuna vista)", prose_only, re.IGNORECASE):
        prose_only = EXCEPTION_RE.sub("", prose_only)
    # An exception reason must be about the view: user choice, surface,
    # or no view helping. "No view because the window is closed" is not.
    exception_ok = False
    for match in EXCEPTION_RE.finditer(prose_only):
        tail = prose_only[match.start():match.start() + 160].lower()
        if triggers:
            # Under the trigger only two exceptions count: explicit
            # text-only request, or a surface that cannot carry a view.
            if re.search(r"text only|solo testo|"
                         r"surface (?:that )?cannot carry|"
                         r"superficie (?:che )?non pu[oò]|"
                         r"cannot carry any view", tail):
                exception_ok = True
        elif re.search(r"text only|user|surface|cannot|helps|asked|"
                       r"solo testo|utente|superficie|aiuta|chiesto",
                       tail):
            exception_ok = True
    if (triggers or substantive) and not view_counts \
            and not exception_ok:
        reason = ("the topic triggers a view (" + ", ".join(triggers) + ")"
                  if triggers else
                  "a substantive explanation carries a view")
        warnings.append(
            f"missing view: {reason} and none renders on this "
            "surface, with no declared exception"
        )
    return warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", default="-",
                        help="text file to check, or - for stdin")
    parser.add_argument("--surface", choices=("chat", "document", "github"),
                        default="chat")
    parser.add_argument("--trigger", action="append", default=[],
                        choices=("architecture", "flow", "state",
                                 "comparison"),
                        help="visual trigger present in the topic; "
                             "repeatable")
    parser.add_argument("--max-words", type=int, default=25,
                        help="sentence attention threshold in words")
    parser.add_argument("--substantive", action="store_true",
                        help="the text is a substantive explanation, so a "
                             "view or a declared exception is expected "
                             "even without a trigger")
    args = parser.parse_args(argv)

    if args.file == "-":
        text = sys.stdin.read()
    else:
        with open(args.file, encoding="utf-8") as handle:
            text = handle.read()

    warnings = check(text, args.surface, args.trigger, args.max_words,
                     args.substantive)
    for warning in warnings:
        print(f"WARNING: {warning}")
    if warnings:
        print(f"{len(warnings)} warning(s). Warnings are attention "
              "signals, not a gate: fix by expanding and "
              "restructuring, never by compressing.")
    else:
        print("No warnings. Comprehension still needs a fresh reader.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
