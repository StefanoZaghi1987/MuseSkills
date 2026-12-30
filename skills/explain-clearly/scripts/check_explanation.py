#!/usr/bin/env python3
"""Warning checker for explanations. Warnings, never a gate.

Reads a chat message or document as text and warns about the defects the
output quality core names: sentences over the attention threshold, a cap
formulation that would force compression, recompression into a brief
layer, diagram code on a surface that does not render it, a missing
view in a substantive explanation or under a visual trigger
(architecture, flow, state, comparison between systems) with no declared
exception, and deterministic document-format defects: hard-wrapped
paragraphs, heading defects, a missing map in a long document,
internal-note markers (private local paths, delegated-note
references to another agent) and table rows too wide for a phone. Several document
files of one delivery may be passed together; links between them are
then checked for resolution. The checker cannot judge terminology, a term used before its
definition, a duplicated view, an undeclared relation in the concrete
case, stale statements or whether a view carries its point: those are
declared semantic residuals and a fresh reader does that. Output is
aggregated by warning class and file, with complete counts and at most
two examples per cluster: the examples are a sample, not the full list,
so a distinct defect inside a large cluster can hide behind them until
the file is read. A cluster is dispositioned with a declared reason,
and a mixed cluster is split by reason in the disposition record, each
part carrying one declared reason; aggregation is presentation only and
no pattern is widened to silence a cluster. Cap and recompression formulations are recognised in English
and Italian, the two languages of the contract.

The checker cannot judge comprehension. A fresh reader does that. This
script only makes the measurable defects hard to miss, so they are fixed
by expanding and restructuring, never by compressing to please a metric.

Usage, always with the surface and the substantive flag, plus a trigger
when the topic carries one:

    python3 check_explanation.py DRAFT --surface chat --substantive
    python3 check_explanation.py MAIN.md APPENDIX.md --surface document \
        --substantive --trigger comparison
    python3 check_explanation.py DRAFT --surface document --substantive \
        --trigger architecture
    python3 check_explanation.py DRAFT --surface github --substantive \
        --trigger flow

Without FILE, or with FILE -, the text is read from standard input.
Warnings never change the exit status: it is 0 when the check ran.
There is no strict mode: warnings are attention signals for the
author, never a delivery or CI gate.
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
        if stripped.startswith(("#", "|", "<!--", "[^")) or \
                ("|" in stripped and stripped.count("|") >= 2):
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


HEADING_RE = re.compile(r"^(#{1,6})\s+\S")
MAP_HEADING_RE = re.compile(
    r"^#{1,3}\s+.*\b(?:map|contents|index|reading paths?|"
    r"mappa|indice|sommario|contenuti|panoramica|percorsi di lettura|guida alla lettura)\b", re.IGNORECASE | re.MULTILINE)
PRIVATE_PATH_RE = re.compile(
    r"(?:/h[o]me/[^\s)\]]+|/Users/[^\s)\]]+|~[/][^\s)\]]+|"
    r"/tmp/[^\s)\]]+|/opt/[^\s)\]]+|/var/folders/[^\s)\]]+|"
    r"[A-Za-z]:\\[^\s)\]]+|\\\\[^\s)\]]+|sandbox://[^\s)\]]+)")
# Narrow on purpose, validated on real documents: generic words such as
# "subagent" or "worker chat" are legitimate subjects in documents about
# agents and warned everywhere, which teaches authors to ignore the
# checker. Only the delegated-note voice — another agent did or is doing
# part of this work — is a marker.
# Delegated-note tripwire, deliberately narrow. Owner decision
# 2026-12-28 after nine fresh review rounds: a deterministic checker
# cannot recognise delegated-note voice in natural language, and
# widening the grammar produced both silent ordinary forms and false
# positives on legitimate documents every round. This marker is a
# high-precision tripwire on the canonical forms of the field defect
# only: a composed agent or chat subject immediately followed by one
# of the listed auxiliary or verb forms. Everything else is a
# declared residual owned by delegated-note normalisation and the
# fresh reader, which judge meaning. Do not widen this pattern into a
# grammar; widen the rubric instead.
_AGENT_SUBJECT = (
    r"(?:(?:the|a|an|il|lo|la|un|una|gli|le)\s+)?"
    r"(?:(?:other|second|delegated|altro|altra|altri|altre|secondo|"
    r"seconda|delegato|delegata|delegati|delegate)\s+)?"
    r"(?:agents?|workers?|sub-?agents?|worker chats?|chats?|agente|"
    r"agenti|lavoratore|lavoratori|lavoratrice|lavoratrici|"
    r"subagente|subagenti|chat di lavoro|chat)"
    r"(?:\s+(?:delegato|delegati|delegata|delegate))?")
AGENT_MARKER_RE = re.compile(
    r"\b" + _AGENT_SUBJECT + r"\b\s+(?:"
    r"is (?:still )?(?:checking|verifying|working|writing|reviewing)|"
    r"are (?:still )?(?:checking|verifying|working|writing|reviewing)|"
    r"was (?:checking|verifying|working|writing|reviewing)|"
    r"will (?:check|verify|return|report|review)|"
    r"has (?:checked|verified|returned|reported|said)|"
    r"have (?:checked|verified|returned|reported|said)|"
    r"said|returned|reported|checked|verified|"
    r"sta (?:ancora )?(?:verificando|controllando|lavorando|scrivendo)|"
    r"stanno (?:ancora )?(?:verificando|controllando|lavorando)|"
    r"stava (?:verificando|controllando|lavorando)|"
    r"ha (?:verificato|controllato|detto|scritto)|"
    r"hanno (?:verificato|controllato|detto)|"
    r"è tornat[oa]|sono tornat[ie]|"
    r"verificherà|verificheranno|tornerà|torneranno|controllerà)"
    r"\b",
    re.IGNORECASE)
MD_LINK_RE = re.compile(
    r"\[[^\]]*\]\(\s*(<[^>]+>|[^\s)]+)(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)")


def _is_prose_line(line: str) -> bool:
    stripped = line.strip()
    if not stripped or line.endswith("  "):
        return False
    if stripped.startswith(("#", "|", ">", "<", "```", "---", "***")):
        return False
    if "|" in stripped or stripped.startswith("[^"):
        return False
    if line[:1] in (" ", "\t") and len(line) - len(line.lstrip()) >= 2:
        return False
    if re.match(r"(?:[-*+]|\d+[.)])\s+", stripped):
        return False
    if re.fullmatch(r"\[[^\]]+\]:\s*\S+", stripped):
        return False
    return True


def check_format(text: str, surface: str) -> list[str]:
    """Deterministic document-format warnings. Document surfaces only:
    chat text is not Markdown source the reader's app reflows the same
    way, and short wrapped chat drafts are the author's own layout."""
    if surface not in ("document", "github"):
        prose = re.sub(r"`[^`]*`", "", FENCE_RE.sub("", text))
        out = []
        if PRIVATE_PATH_RE.search(prose):
            out.append("internal-note marker: private local path in a "
                       "delivered message; a raw local path is not "
                       "delivery")
        if AGENT_MARKER_RE.search(prose):
            out.append("internal-note marker: delegated-note reference "
                       "to another agent in a delivered message; "
                       "normalise for the reader; a reference kept as the "
                       "verified subject is dispositioned as a verified "
                       "description of the analysed system")
        return out
    warnings: list[str] = []
    visible = FENCE_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    visible = re.sub(r"\A---\n.*?\n---\n",
                     lambda m: "\n" * m.group(0).count("\n"),
                     visible, flags=re.DOTALL)
    lines = visible.splitlines()

    headings = [(i + 1, len(m.group(1)))
                for i, line in enumerate(lines)
                if (m := HEADING_RE.match(line))]
    for i in range(1, len(lines)):
        if lines[i-1].strip() and re.fullmatch(r"=+", lines[i].strip()):
            headings.append((i, 1))
        elif lines[i-1].strip() and re.fullmatch(r"-{3,}", lines[i].strip()) \
                and not lines[i-1].strip().startswith(("|", "-", "#")):
            headings.append((i, 2))
    for i, line in enumerate(lines, 1):
        for m in re.finditer(r"<h([1-6])\b", line, re.IGNORECASE):
            headings.append((i, int(m.group(1))))
    headings.sort()
    if headings and not any(level == 1 for _, level in headings):
        warnings.append(
            "heading defect: no top-level heading; one top-level "
            "heading per document")
    h1 = [n for n, level in headings if level == 1]
    if len(h1) > 1:
        warnings.append(
            f"heading defect: {len(h1)} top-level headings "
            f"(lines {', '.join(map(str, h1))}); one top-level heading "
            "per document")
    deep = [(n, level) for n, level in headings if level > 3]
    if deep:
        warnings.append(
            "heading defect: level deeper than three at "
            + ", ".join(f"line {n} (level {level})" for n, level in deep)
            + "; at most three heading levels")
    previous = 0
    for number, level in headings:
        if previous and level > previous + 1:
            warnings.append(
                f"heading defect: level jumps from {previous} to "
                f"{level} at line {number}; levels never skip")
        previous = level
    map_match = MAP_HEADING_RE.search(visible)
    map_opens = bool(map_match) and visible[:map_match.start()].count("\n") < 60
    if len(lines) > 300 and not map_opens:
        warnings.append(
            f"missing map: {len(lines)} lines with no map heading; "
            "above 300 lines a document opens with a map of sections "
            "and reading paths")

    run: list[int] = []
    def flush(run: list[int]) -> None:
        if len(run) >= 3 or (len(run) == 2 and not lines[run[0]-1]
                             .rstrip().endswith((".", "!", "?", ":", ";"))):
            warnings.append(
                f"hard-wrapped paragraph: {len(run)} consecutive prose "
                f"lines of fixed-column width from line {run[0]}; one "
                "unwrapped line per paragraph, the reader's app wraps "
                "to the screen")
    for i, line in enumerate(lines, 1):
        if _is_prose_line(line) and len(line.strip()) >= 35:
            run.append(i)
        else:
            flush(run); run = []
    flush(run)

    prose = re.sub(r"`[^`]*`", "", visible)
    paths = PRIVATE_PATH_RE.findall(prose)
    if paths:
        warnings.append(
            f"internal-note marker: {len(paths)} private local path(s) "
            f"in a delivered document, first {paths[0]!r}; deliver "
            "reachable linked files, never raw local paths")
    markers = AGENT_MARKER_RE.findall(prose)
    if markers:
        warnings.append(
            f"internal-note marker: {len(markers)} delegated-note "
            "reference(s) to another agent in a delivered document; "
            "delegated notes are normalised for the reader before "
            "delivery; a reference kept as the verified subject "
            "is dispositioned as a verified description of the "
            "analysed system")
    wide = [i for i, line in enumerate(lines, 1)
            if line.count("|") >= 2 and len(line) > 160]
    if wide:
        warnings.append(
            f"{len(wide)} table row(s) over 160 characters, first at "
            f"line {wide[0]}: too wide to read on a phone; split the "
            "table or move detail into prose")
    return warnings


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
                if re.search(r"\b(?:answer in one line|one-line answer|risposta in una riga|"
                             r"mental model in one (?:plain )?sentence|modello mentale in una frase)\b",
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
    warnings.extend(check_format(text, surface))
    return warnings


def warning_class(warning: str) -> str:
    """Deterministic class of one warning, for aggregated output.

    Presentation only: the class names the measurable defect the
    warning already states. It adds no detection and no exemption.
    """
    for prefix, label in (
            ("cap formulation", "cap formulation"),
            ("recompression formulation", "recompression formulation"),
            ("sentence of ", "long sentence"),
            ("diagram code only", "diagram code only"),
            ("missing view", "missing view"),
            ("heading defect", "heading defect"),
            ("missing map", "missing map"),
            ("hard-wrapped paragraph", "hard-wrapped paragraph"),
            ("internal-note marker", "internal-note marker"),
            ("unresolved link", "unresolved link")):
        if warning.startswith(prefix):
            return label
    if "table row(s) over" in warning:
        return "wide table row"
    return "other warning"


def aggregate_warnings(labelled: list[tuple[str, str]]) -> list[str]:
    """Group (file label, warning) pairs by file and class.

    Complete counts and up to two examples per cluster, in first-seen
    order. The examples are a sample, not the full list. Every warning
    is counted exactly once; nothing is dropped, so a cluster
    disposition still accounts for the whole total.
    """
    clusters: dict[tuple[str, str], list[str]] = {}
    for label, warning in labelled:
        clusters.setdefault((label, warning_class(warning)),
                            []).append(warning)
    lines = []
    for (label, label_class), items in clusters.items():
        lines.append(f"WARNING {label} — {label_class}: {len(items)}")
        for example in items[:2]:
            lines.append(f"  example: {example}")
        if len(items) > 2:
            lines.append(f"  (+{len(items) - 2} more in this cluster; "
                             "examples are a sample, not the full list)")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", default=["-"],
                        help="text files to check, or - for stdin; pass "
                             "every document file of one delivery "
                             "together so links between them resolve")
    parser.add_argument("--surface", choices=("chat", "document", "github"),
                        default=None,
                        help="default: document for .md files, chat "
                             "otherwise; a document checked as chat "
                             "would skip format checks in silence")
    parser.add_argument("--trigger", action="append", default=[],
                        choices=("architecture", "flow", "state",
                                 "comparison"),
                        help="visual trigger present in the topic; "
                             "repeatable")
    parser.add_argument("--max-words", type=int, default=25,
                        help="sentence attention threshold in words")
    parser.add_argument("--substantive", action="store_true",
                        default=None,
                        help="the text is a substantive explanation, so a "
                             "view or a declared exception is expected "
                             "even without a trigger")
    args = parser.parse_args(argv)
    if args.surface is None:
        args.surface = ("document" if any(
            f.lower().endswith((".md", ".markdown"))
            for f in args.files) else "chat")
    if args.substantive is None:
        args.substantive = args.surface in ("document", "github")

    import os
    from urllib.parse import unquote, urlparse
    warnings: list[tuple[str, str]] = []
    provided = {os.path.abspath(f) for f in args.files if f != "-"}
    for name in args.files:
        if name == "-":
            text = sys.stdin.read()
            label = "stdin"
        else:
            with open(name, encoding="utf-8") as handle:
                text = handle.read()
            label = name
        first = name == args.files[0]
        for warning in check(text, args.surface,
                             args.trigger if first else [],
                             args.max_words,
                             args.substantive and first):
            warnings.append((label, warning))
        if name != "-" and args.surface in ("document", "github"):
            base = os.path.dirname(os.path.abspath(name))
            link_text = re.sub(r"`[^`]*`", "", FENCE_RE.sub("", text))
            link_text = re.sub(r"<!--.*?-->", "", link_text,
                               flags=re.DOTALL)
            targets = [m.group(1) for m in MD_LINK_RE.finditer(link_text)]
            defs = dict(re.findall(
                r"^\s*\[([^\]]+)\]:\s*(\S+)", link_text, re.MULTILINE))
            for ref in re.findall(r"\[[^\]]*\]\[([^\]]+)\]", link_text):
                if ref in defs:
                    targets.append(defs[ref])
            for raw in targets:
                target = unquote(raw.strip("<>"))
                if urlparse(target).scheme or target.startswith("#"):
                    continue
                path = os.path.abspath(os.path.join(
                    base, target.split("#", 1)[0]))
                delivered = path in provided
                exists = os.path.exists(path)
                is_doc = path.lower().endswith((".md", ".markdown"))
                if (is_doc and not delivered) or \
                        (not is_doc and not exists and not delivered):
                    warnings.append((label,
                        f"unresolved link {target!r}; "
                        "appendices are reachable from the delivered "
                        "document and part of the delivered set, never "
                        "named, missing or left behind on disk"))
    for line in aggregate_warnings(warnings):
        print(line)
    if warnings:
        print(f"{len(warnings)} warning(s) in "
              f"{len({(label, warning_class(w)) for label, w in warnings})} "
              "cluster(s) by class and file. Warnings are attention "
              "signals, not a gate: fix by expanding and "
              "restructuring, never by compressing. Every cluster "
              "needs a disposition with a declared reason (a mixed "
              "cluster is split by reason in the disposition "
              "record, each part one declared reason): fixed, "
              "declared evidence appendix, verified description of "
              "the analysed system, or faithful quotation.")
    else:
        print("No warnings. Comprehension still needs a fresh reader.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
