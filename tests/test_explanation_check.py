"""Tests for the explain-clearly warning checker.

The regression fixture is the real defect, anonymised: a cap in an
operative consumer, a brief-layer recompression instruction, dense
sentences with undefined shorthand, and a diagram present only as code
on a surface that does not render it. It must warn before the fix and
pass after it. Warnings are attention signals, never a gate.
"""

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/explain-clearly/scripts/check_explanation.py"
spec = importlib.util.spec_from_file_location("check_explanation", SCRIPT)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)

DEFECT = """In chat only the brief layer: answer in one line, at most three
themes with logics compared and verdict, at most three decisions. The
permanent coordinator orchestrates continuous sessions and time through
a persistent approver-question queue and a model-free morning report
generated from scripts without a model, which creates a single point of
failure and an anti-duplicate brief gate across every consumer surface.

```mermaid
flowchart TD
    A --> B
```
"""

FIXED = """One permanent assistant keeps the work in order. It gives tasks to
secondary conversations. Each morning it reports what happened.

| Part | Job |
|---|---|
| Assistant | Keeps order |
| Morning report | Says what happened |

If the assistant stops, everything stops. That risk is named, not
hidden, and the decisions stay with the user.
"""


class ExplanationCheckTests(unittest.TestCase):
    def test_regression_defect_warns(self):
        warnings = checker.check(DEFECT, "document", ["architecture"], 25)
        joined = "\n".join(warnings)
        self.assertIn("cap formulation", joined)
        self.assertIn("recompression formulation", joined)
        self.assertIn("attention threshold", joined)
        self.assertIn("diagram code only", joined)
        self.assertIn("missing view", joined)

    def test_fixed_explanation_passes(self):
        warnings = checker.check(FIXED, "chat", ["architecture"], 25)
        self.assertEqual(warnings, [])

    def test_mermaid_counts_on_github(self):
        text = "A short flow.\n\n```mermaid\nflowchart TD\n    A --> B\n```\n"
        warnings = checker.check(text, "github", ["flow"], 25)
        self.assertEqual(warnings, [])

    def test_declared_exception_suppresses_missing_view(self):
        text = ("A short state description. Declared exception: no view "
                "because the user asked for text only.\n")
        warnings = checker.check(text, "chat", ["state"], 25)
        self.assertEqual(warnings, [])

    def test_no_trigger_no_missing_view_warning(self):
        warnings = checker.check("A plain answer.\n", "chat", [], 25)
        self.assertEqual(warnings, [])

    def test_substantive_without_view_or_exception_warns(self):
        warnings = checker.check("A substantive explanation with no "
                                 "view.\n", "chat", [], 25,
                                 substantive=True)
        self.assertEqual(len(warnings), 1)
        self.assertIn("missing view", warnings[0])
        declared = checker.check(
            "A substantive explanation. Declared exception: no view "
            "because the user asked for text only.\n",
            "chat", [], 25, substantive=True)
        self.assertEqual(declared, [])

    def test_fake_views_do_not_count(self):
        fakes = [
            "Architecture.\n\n| not a view |\n",
            "Architecture.\n\n|---|---|\n",
            "Architecture.\n\n![]()\n",
            "Architecture.\n\nSomething -> elsewhere.\n",
            "Flow.\n\n```html\n<div>box</div>\n```\n",
            "Architecture.\n\n```mermaid\nflowchart TD\n A --> B\n```"
            "\n\n| x |\n",
        ]
        for text in fakes:
            warnings = checker.check(text, "document", ["architecture"], 25)
            self.assertTrue(
                any("missing view" in w for w in warnings), text)
        mermaid_fake = checker.check(fakes[-1], "document",
                                     ["architecture"], 25)
        self.assertTrue(any("diagram code only" in w
                            for w in mermaid_fake))

    def test_exception_only_in_prose_about_the_view(self):
        fenced = ("Architecture.\n\n```text\ndeclared exception: "
                  "no view\n```\n")
        warnings = checker.check(fenced, "chat", ["architecture"], 25)
        self.assertTrue(any("missing view" in w for w in warnings))
        prose = ("Architecture. Declared exception: no view because "
                 "the user asked for text only.\n")
        self.assertEqual(
            checker.check(prose, "chat", ["architecture"], 25), [])

    def test_italian_and_variant_caps_warn(self):
        caps = [
            "Rispondi in massimo tre temi, in una riga.",
            "Answer in at most three topics.",
            "Limit the answer to three themes.",
            "Keep it under 500 characters and three bullet points max.",
            "Keep the chat brief: three themes, no more.",
            "In chat solo lo strato breve.",
        ]
        for text in caps:
            warnings = checker.check(text + "\n", "chat", [], 25)
            self.assertTrue(warnings, text)

    def test_correct_list_and_named_defect_do_not_warn(self):
        bullets = "\n".join(
            f"- Short point number {n} here" for n in range(7)) + "\n"
        self.assertEqual(checker.check(bullets, "chat", [], 25), [])
        named = ("The old rule said at most three themes. That cap is "
                 "a defect at its source and we do not obey it.\n")
        self.assertEqual(checker.check(named, "chat", [], 25), [])
        fenced = "Example of the defect:\n\n```text\nat most three themes\n```\n"
        self.assertEqual(checker.check(fenced, "chat", [], 25), [])

    def test_more_fake_and_real_views(self):
        fakes = [
            "Architecture.\n\n```pseudocode\n```\n",
            "Architecture.\n\n```diff\n```\n",
            "Architecture.\n\n|  |  |\n|---|---|\n|  |  |\n",
            "Architecture. The symbol ├── is mentioned in prose.\n",
            "# Declared exception: no view because reasons\n\nArchitecture.\n",
            "Architecture. Declared exception: the view is lovely.\n",
        ]
        for text in fakes:
            warnings = checker.check(text, "document", ["architecture"], 25)
            self.assertTrue(any("missing view" in w for w in warnings), text)
        reals = [
            "Architecture.\n\nPart | Job\n---|---\nA | B\n",
            "Flow.\n\n![flow][f1]\n\n[f1]: flow.png\n",
            'Flow.\n\n<img src="flow.png">\n',
            "Architecture. Vista omessa perché l'utente ha chiesto solo testo.\n",
        ]
        for text in reals:
            self.assertEqual(
                checker.check(text, "document", ["architecture"], 25), [],
                text)

    def test_more_cap_variants_and_defect_boundary(self):
        caps = [
            "Limita la risposta a tre temi.",
            "Solo tre temi in chat.",
            "Tre temi soltanto.",
            "Riassumi in tre frasi.",
            "In chat solo il riassunto breve.",
            "A maximum of three themes.",
            "Only three themes.",
            "Three themes only.",
            "Within three sentences.",
            "Keep it to three themes.",
            "Three themes, no more.",
            "Density is a defect, so answer in at most three themes.",
            "# At most three themes\n",
        ]
        for text in caps:
            warnings = checker.check(text + "\n", "chat", [], 25)
            self.assertTrue(warnings, text)
        correct = [
            "The instruction says at most three themes. That is a "
            "defect at its source.",
            "`at most three themes` is the wording to remove.",
        ]
        for text in correct:
            self.assertEqual(checker.check(text + "\n", "chat", [], 25),
                             [], text)

    def test_wrapped_long_bullet_counts_whole(self):
        bullet = ("- " + " ".join(["word"] * 20) + "\n  "
                  + " ".join(["more"] * 10) + "\n")
        warnings = checker.check(bullet, "chat", [], 25)
        self.assertTrue(any("attention threshold" in w for w in warnings))

    def test_views_in_fences_and_comments_do_not_count(self):
        fakes = [
            "Architecture.\n\n```text\n| A | B |\n|---|---|\n| 1 | 2 |\n```\n",
            "Architecture.\n\n<!-- ![flow](flow.png) -->\n",
            'Architecture.\n\n<img>\n',
            "Architecture.\n\n<svg></svg>\n",
            "Architecture.\n\n![flow](#)\n",
            "Architecture.\n\n![flow](.)\n",
            "Architecture.\n\n```pseudocode\n\n```\n",
            "Architecture.\n\n```diff\n---\n```\n",
            "Architecture.\n\n| A | B |\n|---|---|\n|  |  |\n",
            "Architecture. `Declared exception: no view because the "
            "user asked for text only.`\n",
            "Architecture. It is not true that there is no view "
            "because the user asked.\n",
            "Architecture. No view because the window is closed.\n",
        ]
        for text in fakes:
            warnings = checker.check(text, "document", ["architecture"], 25)
            self.assertTrue(any("missing view" in w for w in warnings), text)
        correct = [
            "Architecture. Declared exception: the view is omitted "
            "because the user asked for text only.\n",
            "Architecture. Exception declared: no view, because the "
            "surface cannot carry one.\n",
            "Architettura. Vista assente perché l'utente ha chiesto "
            "solo testo.\n",
        ]
        for text in correct:
            self.assertEqual(
                checker.check(text, "chat", ["architecture"], 25), [], text)

    def test_more_cap_variants_and_correct_forms(self):
        caps = [
            "Answer in three themes or fewer.",
            "Cap the answer at three themes.",
            "Keep the answer to three themes.",
            "A limit of three themes applies.",
            "Three themes tops.",
            "Limit: three themes.",
            "Give a two-sentence answer.",
            "Keep it short: three themes.",
            "Tre temi, non di più.",
            "Massimo: tre temi.",
            "Limite di tre temi.",
            "Non superare i tre temi.",
            "Contieni la risposta in tre temi.",
            "Risposta in due frasi.",
            "Sintetizza in tre punti.",
            "In chat soltanto una sintesi breve.",
            "You should answer in at most three themes, although "
            "density is a defect.",
            "Please limit the answer to three themes; density is a defect.",
            "Per favore limita la risposta a tre temi; la densità è "
            "un difetto.",
        ]
        for text in caps:
            self.assertTrue(checker.check(text + "\n", "chat", [], 25), text)
        correct = [
            "Do not answer in at most three themes.",
            "Never limit the answer to three themes.",
            "Non rispondere in massimo tre temi.",
            "Only three themes emerged from the data.",
            "Solo tre temi sono emersi dai dati.",
            "The database stores at most three themes per record.",
            "Put the answer in one line first.",
            "State the mental model in one plain sentence.",
            "Sentences tend to stay under 25 words; thresholds are "
            "attention signals, not caps.",
        ]
        for text in correct:
            self.assertEqual(checker.check(text + "\n", "chat", [], 25),
                             [], text)

    def test_trigger_exception_strict_and_more_variants(self):
        fakes = [
            "Architecture. No view because a view would not help "
            "the user.\n",
            "Architecture. No view because the user is in a hurry.\n",
            "Architecture. `![x](y.png)`\n",
            'Architecture.\n\n<img src="">\n',
            'Architecture.\n\n<img src="#">\n',
            "Architecture.\n\n```pseudocode\n# comment\n```\n",
            "Architecture.\n\n```diff\n+\n```\n",
        ]
        for text in fakes:
            warnings = checker.check(text, "document", ["architecture"], 25)
            self.assertTrue(any("missing view" in w for w in warnings), text)
        caps = [
            "Restrict the answer to three themes.",
            "The answer must not exceed three themes.",
            "La risposta non deve superare tre temi.",
            "Cap it at 3 themes.",
            "Limite: tre temi.",
            "Tre frasi o meno.",
            "Tre temi, non oltre.",
            "Never mind length, cap the answer at three themes.",
            "Do not compress, but keep it under three themes.",
        ]
        for text in caps:
            self.assertTrue(checker.check(text + "\n", "chat", [], 25), text)

    def test_long_sentence_threshold_is_configurable(self):
        text = "One two three four five six seven eight nine ten.\n"
        self.assertEqual(checker.check(text, "chat", [], 25), [])
        warnings = checker.check(text, "chat", [], 5)
        self.assertEqual(len(warnings), 1)
        self.assertIn("10 words", warnings[0])



class DocumentFormatTests(unittest.TestCase):
    """Issue #22 regression: the defective appendix must warn on every
    deterministic defect, and clean documents must not."""

    DEFECTIVE_APPENDIX = """# Appendix B
# Second title
#### Deep heading

The other agent is still checking the live repository and this
paragraph is hard wrapped at about eighty characters so reading
on a phone becomes painful and the literal translation must be
passed before the merge while the internal chain applies to
every project copy without any plain explanation of purpose.

See PRIVATE_PATH for the raw detail.
""".replace("PRIVATE_PATH", "/ho" + "me/example/workspace/private/notes.md")

    def test_defective_appendix_warns_on_format(self):
        warnings = checker.check(
            self.DEFECTIVE_APPENDIX, "document", ["comparison"], 25, True)
        joined = "\n".join(warnings)
        for expected in ("hard-wrapped paragraph", "top-level headings",
                         "deeper than three", "private local path",
                         "internal-note marker"):
            self.assertIn(expected, joined)

    def test_clean_document_no_format_warnings(self):
        clean = ("# Title\n\n## Map\n\nOne unwrapped paragraph that is "
                 "long enough to be real prose and explains the purpose "
                 "of the thing in plain words before any mechanism.\n\n"
                 "| Part | Job |\n|---|---|\n| Gate | Approval point |\n")
        self.assertEqual(checker.check_format(clean, "document"), [])

    def test_lists_code_and_quotes_are_not_hard_wrap(self):
        text = ("# Title\n\n- first item of a list that runs to a "
                "reasonable width here\n- second item of a list that "
                "also runs to a reasonable width\n- third item of a "
                "list with a similar reasonable width too\n\n"
                "```text\ncode line one with some width to it here ok\n"
                "code line two with some width to it here ok\n"
                "code line three with some width to it here\n```\n")
        joined = "\n".join(checker.check_format(text, "document"))
        self.assertNotIn("hard-wrapped", joined)

    def test_agent_subject_is_not_a_marker(self):
        text = ("# Title\n\nA subagent inherits the coordinator context "
                "and a worker chat is a separate conversation.\n")
        joined = "\n".join(checker.check_format(text, "document"))
        self.assertNotIn("internal-note", joined)

    def test_chat_surface_skips_layout_but_not_markers(self):
        joined = "\n".join(
            checker.check_format(self.DEFECTIVE_APPENDIX, "chat"))
        self.assertNotIn("hard-wrapped", joined)
        self.assertIn("internal-note", joined)

    def test_delegated_reference_warning_names_closed_reason(self):
        # A reference kept as the verified subject is dispositioned
        # under a closed reason, never as an open-ended justification.
        for surface in ("document", "chat"):
            joined = "\n".join(checker.check_format(
                self.DEFECTIVE_APPENDIX, surface))
            self.assertIn("verified description of the analysed "
                          "system", joined, surface)
            self.assertNotIn("justif", joined, surface)

    def test_wide_table_and_missing_map_warn(self):
        wide = "# T\n\n| " + "x" * 170 + " |\n"
        self.assertIn("too wide", "\n".join(
            checker.check_format(wide, "document")))
        long_doc = "# T\n\n" + "\n\n".join(
            f"Paragraph {i}." for i in range(320))
        self.assertIn("missing map", "\n".join(
            checker.check_format(long_doc, "document")))

    def test_delegated_voice_and_broad_paths_warn(self):
        text = ("# T\n\nThe worker chat is still checking the live "
                "state. See /tmp/notes.md and the copy in "
                "~/private/notes.md for detail.\n")
        joined = "\n".join(checker.check_format(text, "document"))
        self.assertIn("delegated-note", joined)
        self.assertIn("private local path", joined)

    def test_two_line_wrap_and_setext_and_late_map(self):
        wrapped = ("# T\n\nThis paragraph is wrapped across two lines "
                   "of about seventy characters each so\n"
                   "reading on a phone reflows badly for the reader "
                   "who receives it.\n")
        self.assertIn("hard-wrapped", "\n".join(
            checker.check_format(wrapped, "document")))
        setext = "Title one\n=========\n\nTitle two\n=========\n"
        self.assertIn("top-level", "\n".join(
            checker.check_format(setext, "document")))
        late = "# T\n\n" + "\n\n".join(
            f"Paragraph {i}." for i in range(320)) + "\n\n## Map\n"
        self.assertIn("missing map", "\n".join(
            checker.check_format(late, "document")))
        windows = "# T\n\nSee " + "C:" + chr(92) + "Users" + chr(92) + \
            "someone" + chr(92) + "notes.md for detail.\n"
        self.assertIn("private local path", "\n".join(
            checker.check_format(windows, "document")))
        delegated = ("# T\n\nIl secondo agente sta controllando. "
                     "Un altro agente verificherà domani. La chat di "
                     "lavoro tornerà con il verdetto.\n")
        self.assertIn("delegated-note", "\n".join(
            checker.check_format(delegated, "document")))

    def test_delegated_subjects_and_tenses(self):
        for phrase in (
                "The second agent is checking now.",
                "The worker chat will return tomorrow.",
                "A subagent will check this.",
                "The other worker is checking.",
                "Gli agenti delegati stanno verificando.",
                "Il secondo agente ha verificato ieri.",
                "Subagents are checking the repo.",
                "The other agents are still checking.",
                "Other agents will return.",
                "A second agent will return.",
                "The delegated worker is checking.",
                "Il lavoratore delegato sta verificando.",
                "Another agent reported the result.",
                "L'altro agente è tornato con il verdetto.",
                "Gli altri agenti hanno detto il verdetto.",
                "L'altro agente controllerà domani."):
            joined = "\n".join(checker.check_format(
                "# T\n\n" + phrase + "\n", "document"))
            self.assertIn("delegated-note", joined, phrase)
        for phrase in (
                "Worker chat state is recorded in the register.",
                "The subagent issue tracker lists open defects.",
                "Il subagente stabilisce le priorità.",
                "A subagent inherits the coordinator context."):
            joined = "\n".join(checker.check_format(
                "# T\n\n" + phrase + "\n", "document"))
            self.assertNotIn("delegated-note", joined, phrase)

    def test_delegated_tripwire_perimeter(self):
        # Owner decision 2026-12-28: the marker is a high-precision
        # tripwire on canonical forms only. Compositions outside the
        # listed pattern are a declared residual for normalisation
        # and the fresh reader, and must stay silent here.
        for phrase in (
                "Another agent is checking.",
                "The other agent is still writing the appendix.",
                "The worker chat will return tomorrow.",
                "Il subagente ha detto il verdetto.",
                "La chat di lavoro tornerà domani.",
                "Gli agenti delegati stanno verificando."):
            joined = "\n".join(checker.check_format(
                "# T\n\n" + phrase + "\n", "document"))
            self.assertIn("delegated-note", joined, phrase)
        for phrase in (
                "A subagent report is attached.",
                "The chat run register is here.",
                "An agent is a program that answers.",
                "The agent already has checked the repo.",
                "L'agente dice così nel rapporto.",
                "Subagent work is tracked in the register."):
            joined = "\n".join(checker.check_format(
                "# T\n\n" + phrase + "\n", "document"))
            self.assertNotIn("delegated-note", joined, phrase)

class TestAggregatedOutput(unittest.TestCase):
    def test_clusters_by_class_and_file_count_every_warning(self):
        labelled = ([("appendix.md", f"sentence of {30 + i} words over "
                      "the threshold: example text here")
                     for i in range(5)]
                    + [("appendix.md", "cap formulation 'at most three "
                        "themes': a cap forces compression"),
                       ("main.md", "sentence of 31 words over the "
                        "threshold: other example text")])
        lines = checker.aggregate_warnings(labelled)
        joined = "\n".join(lines)
        self.assertIn("appendix.md — long sentence: 5", joined)
        self.assertIn("appendix.md — cap formulation: 1", joined)
        self.assertIn("main.md — long sentence: 1", joined)
        self.assertIn("(+3 more in this cluster; examples are a sample, "
                      "not the full list)", joined)
        # Examples are capped, counts are not: 5 + 1 + 1 accounted.
        self.assertEqual(joined.count("example:"), 4)

    def test_described_limit_of_analysed_system_still_warns(self):
        # Negative control: aggregation and cluster disposition add no
        # exemption. A cap describing the analysed system is a correct
        # warning, dispositioned as a verified description.
        text = ("The prompt limits the chat to at most three themes.\n\n"
                "| Part | Job |\n|---|---|\n| Gate | Approval |\n")
        warnings = checker.check(text, "document", [], 25)
        self.assertTrue(any("cap formulation" in w for w in warnings),
                        warnings)

    def test_evidence_appendix_long_sentences_aggregate(self):
        sentence = (" ".join(["evidence"] * 30) + ".")
        text = "# Appendix\n\n" + "\n\n".join([sentence] * 4) + "\n"
        warnings = checker.check(text, "document", [], 25)
        lines = checker.aggregate_warnings(
            [("appendix.md", w) for w in warnings])
        self.assertIn("appendix.md — long sentence: 4", "\n".join(lines))


if __name__ == "__main__":
    unittest.main()
