"""Tests for build_skills.py, including the negative cases.

The validator must fail loudly on a malformed skill, on denylisted
personal data and on undeclared Muse capabilities. A validator that
only ever passes is decoration.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import build_skills  # noqa: E402


class FrontmatterTests(unittest.TestCase):
    def test_valid_frontmatter(self):
        data = build_skills.parse_frontmatter(
            "---\nname: demo-skill\ndescription: Does a thing.\n---\nBody.\n"
        )
        self.assertEqual(data["name"], "demo-skill")

    def test_unclosed_frontmatter(self):
        self.assertIsNone(build_skills.parse_frontmatter("---\nname: demo\n"))

    def test_missing_frontmatter(self):
        self.assertIsNone(build_skills.parse_frontmatter("No frontmatter.\n"))


class ValidatorEndToEndTests(unittest.TestCase):
    def run_validator(self, files: dict[str, str], denylist: str = "") -> int:
        tmp = Path(tempfile.mkdtemp())
        try:
            shutil.copy(ROOT / "build_skills.py", tmp / "build_skills.py")
            for rel, content in files.items():
                path = tmp / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            catalog_file = tmp / "catalog.json"
            if catalog_file.is_file():
                try:
                    catalog = json.loads(catalog_file.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    catalog = None
                if isinstance(catalog, dict):
                    for item in catalog.get("items", []):
                        folder = tmp / item.get("path", "")
                        if folder.is_dir() and "content_hash" not in item:
                            digest = hashlib.sha256()
                            for path in sorted(
                                p for p in folder.rglob("*") if p.is_file()
                            ):
                                rel = path.relative_to(folder).as_posix().encode()
                                data = path.read_bytes()
                                digest.update(len(rel).to_bytes(8, "big"))
                                digest.update(rel)
                                digest.update(len(data).to_bytes(8, "big"))
                                digest.update(data)
                            item["content_hash"] = "sha256:" + digest.hexdigest()
                    catalog_file.write_text(json.dumps(catalog), encoding="utf-8")
            env = dict(os.environ)
            if denylist:
                deny = tmp / "denylist.txt"
                deny.write_text(denylist, encoding="utf-8")
                env["MUSESKILLS_DENYLIST"] = str(deny)
            result = subprocess.run(
                [sys.executable, "build_skills.py", "--check"],
                cwd=tmp,
                env=env,
                capture_output=True,
                text=True,
            )
            return result.returncode
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


    def method_files(self, *skill_names: str) -> dict[str, str]:
        """Minimal codified generalisation method, as the validator requires."""
        files = {
            "README.md": "> Status: version 1.0.0 — demo.\n",
            "WORKFLOW.md": (
                "# Workflow\n\nClassified loss inventory, zero unclassified, "
                "equivalence evals, equivalence review, fresh-eyes, "
                "recreation from zero, closing gate.\n"
            ),
            ".github/pull_request_template.md": (
                "Classified loss inventory, unclassified: 0, equivalence "
                "evals, equivalence review, recreation from zero.\n"
            ),
        }
        for name in skill_names:
            files[f"provenance/{name}/README.md"] = (
                f"# Provenance: {name}\n\n## Generalisation inventory\n\n"
                "- Preserved with pointer: 1\n"
                "- Personal or platform, excluded: 0\n"
                "- Deliberate simplification, approved trade-off: 0\n"
                "- Obsolete, dropped: 0\n"
                "- General logic lost, still to recover: 0\n"
                "- Unclassified: 0\n"
                "- Recreation from zero: passed, 1 of 1 golden cases\n"
            )
        return files

    def good_skill(self) -> dict[str, str]:
        files = {
            "skills/demo-skill/SKILL.md": (
                "---\nname: demo-skill\ndescription: A demo.\n---\nDo the thing.\n"
            ),
            "skills/demo-skill/README.md": (
                "# Demo\n\nPortability: portable.\n\n"
                "Data levels: works with zero data.\n"
            ),
            "catalog.json": (
                '{"name": "Demo", "version": "1.0.0", "items": [{'
                '"id": "demo-skill", "type": "skill", '
                '"path": "skills/demo-skill", "version": "1.0.0", '
                '"portability": "portable", "depends_on": [], '
                '"prerequisites": []}]}'
            ),
        }
        files.update(self.method_files("demo-skill"))
        return files

    def test_good_skill_passes(self):
        files = self.good_skill()
        self.assertEqual(self.run_validator(files), 0)

    def test_allowlisted_line_still_checked(self):
        files = self.good_skill()
        files["README.md"] = "Contact StefanoZaghi1987 at secret.person" + "@example.com\n"
        self.assertEqual(self.run_validator(files), 1)

    def test_catalog_path_traversal_fails(self):
        files = self.good_skill()
        files["catalog.json"] = files["catalog.json"].replace(
            "skills/demo-skill", "skills/../skills/demo-skill"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_name_mismatch_fails(self):
        files = self.good_skill()
        files["skills/demo-skill/SKILL.md"] = files[
            "skills/demo-skill/SKILL.md"
        ].replace("demo-skill", "other-name")
        self.assertEqual(self.run_validator(files), 1)

    def test_denylisted_data_fails(self):
        files = self.good_skill()
        files["skills/demo-skill/README.md"] += "\nExample from SecretTown.\n"
        self.assertEqual(self.run_validator(files, denylist="SecretTown\n"), 1)

    def test_undeclared_capability_fails(self):
        files = self.good_skill()
        files["skills/demo-skill/SKILL.md"] += "\nForward it on WhatsApp.\n"
        self.assertEqual(self.run_validator(files), 1)

    def test_uncatalogued_skill_fails(self):
        files = self.good_skill()
        files["catalog.json"] = '{"name": "Demo", "version": "1.0.0", "items": []}'
        self.assertEqual(self.run_validator(files), 1)

    def test_invalid_json_fails(self):
        files = self.good_skill()
        files["skills/demo-skill/data.json"] = "{not json"
        self.assertEqual(self.run_validator(files), 1)

    def real_core(self) -> str:
        text = (ROOT / "skills/explain-clearly/SKILL.md").read_text(
            encoding="utf-8"
        )
        cores = build_skills.extract_output_cores(text)
        self.assertEqual(len(cores), 1)
        return cores[0]

    def files_with_core(self, demo_core: str) -> dict[str, str]:
        core = self.real_core()
        files = {
            "skills/explain-clearly/SKILL.md": (
                "---\nname: explain-clearly\ndescription: Explains.\n---\n" + core + "\n"
            ),
            "skills/explain-clearly/README.md": (
                "# Explain\n\nPortability: portable.\n\n"
                "Data levels: works with zero data.\n"
            ),
            "skills/demo-skill/SKILL.md": (
                "---\nname: demo-skill\ndescription: A demo.\n---\n"
                + demo_core + "\n"
            ),
            "skills/demo-skill/README.md": (
                "# Demo\n\nPortability: portable.\n\n"
                "Data levels: works with zero data.\n"
            ),
            "catalog.json": (
                '{"name": "Demo", "version": "1.0.0", "items": ['
                '{"id": "explain-clearly", "type": "skill", '
                '"path": "skills/explain-clearly", "version": "1.0.0", '
                '"portability": "portable", "depends_on": [], '
                '"prerequisites": []},'
                '{"id": "demo-skill", "type": "skill", '
                '"path": "skills/demo-skill", "version": "1.0.0", '
                '"portability": "portable", "depends_on": [], '
                '"enhanced_by": ["explain-clearly"], '
                '"prerequisites": []}]}'
            ),
        }
        files.update(self.method_files("explain-clearly", "demo-skill"))
        return files

    def test_identical_output_core_passes(self):
        self.assertEqual(
            self.run_validator(self.files_with_core(self.real_core())), 0
        )

    def test_second_divergent_core_fails(self):
        second = (
            "<!-- output-core:start -->\n## Output quality core\n\n"
            "Shorter is always better; full contract in explain-clearly.\n"
            "<!-- output-core:end -->"
        )
        files = self.files_with_core(self.real_core() + "\n" + second)
        self.assertEqual(self.run_validator(files), 1)

    def test_truncated_core_fails(self):
        truncated = (
            "<!-- output-core:start -->\nexplain-clearly\n"
            "<!-- output-core:end -->"
        )
        self.assertEqual(self.run_validator(self.files_with_core(truncated)), 1)

    def test_crlf_core_passes(self):
        crlf = self.real_core().replace("\n", "\r\n")
        self.assertEqual(self.run_validator(self.files_with_core(crlf)), 0)

    def test_missing_output_core_fails(self):
        self.assertEqual(
            self.run_validator(self.files_with_core("Do the thing.")), 1
        )

    def test_diverging_output_core_fails(self):
        core = (
            "<!-- output-core:start -->\n## Output quality core\n\n"
            "Shorter is always better; full contract in explain-clearly.\n"
            "<!-- output-core:end -->"
        )
        self.assertEqual(self.run_validator(self.files_with_core(core)), 1)

    def test_one_word_changed_in_core_copy_fails(self):
        changed = self.real_core().replace("native attachment", "native attachement", 1)
        self.assertNotEqual(changed, self.real_core())
        self.assertEqual(self.run_validator(self.files_with_core(changed)), 1)

    def test_core_without_delivery_rule_fails(self):
        stripped = "\n".join(
            line for line in self.real_core().splitlines()
            if not line.startswith("- Delivery:")
        )
        files = self.files_with_core(stripped)
        files["skills/explain-clearly/SKILL.md"] = (
            "---\nname: explain-clearly\ndescription: Explains.\n---\n"
            + stripped + "\n"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_core_delivery_rule_emptied_fails(self):
        # Markers kept as inert words, rule removed: must still fail.
        emptied = "\n".join(
            "- Delivery: native attachment, raw workspace path, "
            "is not delivery, working Space or page object."
            if line.startswith("- Delivery:") else line
            for line in self.real_core().splitlines()
        )
        files = self.files_with_core(emptied)
        files["skills/explain-clearly/SKILL.md"] = (
            "---\nname: explain-clearly\ndescription: Explains.\n---\n"
            + emptied + "\n"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_space_template_without_delivery_section_fails(self):
        files = self.good_skill()
        files["spaces/demo-space/README.md"] = (
            "# Demo space\n\nPortability: Muse only.\n"
        )
        catalog = json.loads(files["catalog.json"])
        catalog["items"].append({
            "id": "demo-space", "type": "space-template",
            "path": "spaces/demo-space", "version": "1.0.0",
            "portability": "Muse only", "depends_on": [],
            "prerequisites": [],
        })
        files["catalog.json"] = json.dumps(catalog)
        self.assertEqual(self.run_validator(files), 1)

    def test_unknown_enhanced_by_fails(self):
        files = self.good_skill()
        files["catalog.json"] = files["catalog.json"].replace(
            '"depends_on": []', '"depends_on": [], "enhanced_by": ["ghost"]'
        )
        self.assertEqual(self.run_validator(files), 1)



    def inventory_note(self, unclassified=0, lost=0, recreation=True):
        lines = [
            "# Provenance: demo-skill",
            "",
            "## Generalisation inventory",
            "",
            "- Preserved with pointer: 3",
            "- Personal or platform, excluded: 1",
            "- Deliberate simplification, approved trade-off: 1",
            "- Obsolete, dropped: 1",
            f"- General logic lost, still to recover: {lost}",
            f"- Unclassified: {unclassified}",
        ]
        if recreation:
            lines.append("- Recreation from zero: passed, 2 of 2 golden cases")
        return "\n".join(lines) + "\n"

    def test_recorded_inventory_passes(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note()
        self.assertEqual(self.run_validator(files), 0)

    def test_unclassified_units_fail(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note(
            unclassified=1
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_unrecovered_general_logic_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note(lost=2)
        self.assertEqual(self.run_validator(files), 1)

    def test_missing_recreation_outcome_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note(
            recreation=False
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_missing_provenance_inventory_fails(self):
        files = self.good_skill()
        del files["provenance/demo-skill/README.md"]
        self.assertEqual(self.run_validator(files), 1)

    def test_workflow_without_recreation_gate_fails(self):
        files = self.good_skill()
        files["WORKFLOW.md"] = files["WORKFLOW.md"].replace(
            "recreation from zero", "a final check"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_pr_template_without_inventory_gate_fails(self):
        files = self.good_skill()
        files[".github/pull_request_template.md"] = "## Checklist\n"
        self.assertEqual(self.run_validator(files), 1)



    def test_recreation_failed_or_not_run_fails(self):
        for outcome in ("failed, 0 of 2 golden cases", "not run", "x"):
            files = self.good_skill()
            files["provenance/demo-skill/README.md"] = (
                self.inventory_note().replace(
                    "passed, 2 of 2 golden cases", outcome
                )
            )
            self.assertEqual(self.run_validator(files), 1, outcome)

    def test_legacy_combined_with_counts_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = (
            self.inventory_note(unclassified=3)
            + "- Inventory status: legacy — not recorded.\n"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_legacy_not_allowlisted_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = (
            "# Provenance: demo-skill\n\n## Generalisation inventory\n\n"
            "- Inventory status: legacy — not recorded yet.\n"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_recovered_items_are_not_legacy_allowlisted(self):
        for item_id in (
            "explain-clearly",
            "repository-analysis",
            "repository-watch",
        ):
            self.assertNotIn(item_id, build_skills.LEGACY_INVENTORY_ITEMS)

    def test_missing_referenced_recreation_record_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note().replace(
            "passed, 2 of 2 golden cases",
            "passed, 2 of 2 golden cases "
            "(recorded in provenance/demo-skill/recreation-from-zero.md)",
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_readme_catalog_version_mismatch_fails(self):
        files = self.good_skill()
        files["README.md"] = "> Status: version 9.9.9 — demo.\n"
        self.assertEqual(self.run_validator(files), 1)

    def test_duplicate_eval_id_and_empty_expect_fail(self):
        files = self.good_skill()
        files["skills/demo-skill/evals/cases.json"] = json.dumps([
            {"id": "same", "prompt": "One?", "expect": ["answer"]},
            {"id": "same", "prompt": "Two?", "expect": []},
        ])
        self.assertEqual(self.run_validator(files), 1)

    def watch_files(self, config):
        files = self.good_skill()
        files["automations/repository-watch/README.md"] = "# Watch\n\nA raw path is not delivery.\n"
        files["automations/repository-watch/config.example.json"] = json.dumps(config)
        files["provenance/repository-watch/README.md"] = self.inventory_note()
        catalog = json.loads(files["catalog.json"])
        catalog["items"].append({
            "id": "repository-watch", "type": "automation",
            "portability": "portable", "prerequisites": [],
            "path": "automations/repository-watch", "version": "1.0.0",
            "depends_on": [],
        })
        files["catalog.json"] = json.dumps(catalog)
        return files

    def valid_watch_config(self):
        return {
            "repositories": [{"id": "a/b", "role": "focal", "owner_kind": "theirs"}],
            "proposal_recipients": ["a/b"],
            "budget": {"per_repository_commits": 50, "comments": {
                "max_per_repository": 200, "exclude_bots": False,
                "exclude_own_account": False}},
            "delivery": {"layers": "two"},
            "canonical_prompt": {"path": "prompt.txt", "read_each_run": True},
            "decided_boundaries_archive": {
                "path": "archive.md",
                "categories": ["deliberate_separations", "refused_feature_classes",
                               "declared_non_obligations",
                               "archived_proposals_with_date"],
                "entry_fields": ["category", "boundary_or_proposal", "decision",
                                 "reason", "date", "reopen_condition"],
            },
        }

    def test_valid_watch_config_passes(self):
        self.assertEqual(self.run_validator(self.watch_files(self.valid_watch_config())), 0)

    def test_watch_config_semantic_defects_fail(self):
        config = self.valid_watch_config()
        config["canonical_prompt"] = {"path": "/etc/passwd", "read_each_run": False}
        config["decided_boundaries_archive"]["path"] = "../archive.md"
        config["decided_boundaries_archive"]["categories"] = ["invented"]
        self.assertEqual(self.run_validator(self.watch_files(config)), 1)

    def test_watch_config_wrong_types_fail_cleanly(self):
        config = self.valid_watch_config()
        config["canonical_prompt"] = "oops"
        config["decided_boundaries_archive"] = {"path": "", "categories": []}
        self.assertEqual(self.run_validator(self.watch_files(config)), 1)

    def test_eval_expect_must_be_nonempty_string_list(self):
        for expect in ("answer", [""], []):
            files = self.good_skill()
            files["skills/demo-skill/evals/cases.json"] = json.dumps([
                {"id": "one", "prompt": "One?", "expect": expect},
            ])
            self.assertEqual(self.run_validator(files), 1, repr(expect))

    def test_readme_without_status_version_fails(self):
        files = self.good_skill()
        files["README.md"] = "# Demo\n"
        self.assertEqual(self.run_validator(files), 1)

    def test_item_version_above_package_fails(self):
        files = self.good_skill()
        files["catalog.json"] = files["catalog.json"].replace(
            '"path": "skills/demo-skill", "version": "1.0.0"',
            '"path": "skills/demo-skill", "version": "9.9.9"',
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_empty_referenced_recreation_record_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note().replace(
            "passed, 2 of 2 golden cases",
            "passed, 2 of 2 golden cases (recorded in recreation-from-zero.md)",
        )
        files["provenance/demo-skill/recreation-from-zero.md"] = "\n"
        self.assertEqual(self.run_validator(files), 1)

    def test_eval_hostile_types_fail_cleanly(self):
        for cases in ([], [{"id": ["x"], "prompt": "One?", "expect": ["a"]}],
                      [{"id": "", "prompt": 3, "expect": ["a"]}]):
            files = self.good_skill()
            files["skills/demo-skill/evals/cases.json"] = json.dumps(cases)
            self.assertEqual(self.run_validator(files), 1, repr(cases))

    def test_watch_config_top_level_and_paths_fail(self):
        for config in ([], "oops",
                       {"canonical_prompt": {"path": "C:\\Users\\p.txt",
                                             "read_each_run": True},
                        "decided_boundaries_archive": {"path": "a.md",
                                                       "categories": []}}):
            self.assertEqual(self.run_validator(self.watch_files(config)), 1, repr(config))

    def test_missing_root_readme_and_bad_package_version_fail(self):
        files = self.good_skill()
        del files["README.md"]
        files["catalog.json"] = files["catalog.json"].replace(
            '"version": "1.0.0", "items"', '"version": "banana", "items"')
        self.assertEqual(self.run_validator(files), 1)

    def test_recreation_record_wrong_item_or_count_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note().replace(
            "passed, 2 of 2 golden cases",
            "passed, 99 of 99 golden cases "
            "(recorded in provenance/other/recreation-from-zero.md)")
        self.assertEqual(self.run_validator(files), 1)
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note().replace(
            "passed, 2 of 2 golden cases",
            "passed, 2 of 2 golden cases "
            "(recorded in provenance/other/recreation-from-zero.md)")
        files["provenance/other/recreation-from-zero.md"] = (
            "| Case | Outcome |\n| --- | --- |\n"
            "| One | passed |\n| Two | passed |\n")
        self.assertEqual(self.run_validator(files), 1)

    def test_status_only_in_fence_fails(self):
        for fence in ("~~~", "```"):
            files = self.good_skill()
            files["README.md"] = f"# Demo\n\n{fence}\nStatus: version 1.0.0\n"
            self.assertEqual(self.run_validator(files), 1, fence)

    def test_status_after_closed_fence_passes(self):
        files = self.good_skill()
        files["README.md"] = "# Demo\n\n```mermaid\nflowchart TD\n```\n\nStatus: version 1.0.0\n"
        self.assertEqual(self.run_validator(files), 0)

    def test_inventory_inside_tilde_fence_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = "~~~\n" + self.inventory_note() + "~~~\n"
        self.assertEqual(self.run_validator(files), 1)

    def test_status_inside_long_fence_or_indented_code_fails(self):
        for readme in ("# Demo\n\n````\n```\nStatus: version 1.0.0\n```\n````\n",
                       "# Demo\n\n```\nStatus: version 1.0.0\n```info\n",
                       "# Demo\n\n    Status: version 1.0.0\n"):
            files = self.good_skill()
            files["README.md"] = readme
            self.assertEqual(self.run_validator(files), 1, readme)

    def test_incoherent_recreation_claim_without_reference_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = self.inventory_note().replace(
            "passed, 2 of 2 golden cases", "passed, 99 of 2 golden cases")
        self.assertEqual(self.run_validator(files), 1)

    def test_recreation_claim_variants_and_duplicates_fail(self):
        for note in (
            self.inventory_note().replace(
                "passed, 2 of 2 golden cases", "passed, checks 99 of 2"),
            self.inventory_note() + "- Recreation from zero: failed, 0 of 2\n",
            "<!--\n" + self.inventory_note() + "-->\n",
        ):
            files = self.good_skill()
            files["provenance/demo-skill/README.md"] = note
            self.assertEqual(self.run_validator(files), 1, note[:60])

    def test_negated_legacy_phrase_does_not_count(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = (
            "# Provenance: demo-skill\n\n## Generalisation inventory\n\n"
            "This item is not legacy and has no counts.\n"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_duplicate_inventory_count_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = (
            self.inventory_note() + "- Unclassified: 0\n"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_inventory_heading_in_code_block_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = (
            "# Provenance: demo-skill\n\n```\n"
            + self.inventory_note().split("\n", 2)[2]
            + "```\n"
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_counts_after_next_heading_do_not_count(self):
        files = self.good_skill()
        note = self.inventory_note()
        head, counts = note.split("- Preserved", 1)
        files["provenance/demo-skill/README.md"] = (
            head + "## Later section\n\n- Preserved" + counts
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_all_zero_inventory_fails(self):
        files = self.good_skill()
        files["provenance/demo-skill/README.md"] = (
            self.inventory_note().replace(
                "- Preserved with pointer: 3", "- Preserved with pointer: 0"
            )
        )
        self.assertEqual(self.run_validator(files), 1)

    def test_missing_space_provenance_fails(self):
        files = self.good_skill()
        files["spaces/demo-space/README.md"] = (
            "# Demo space\n\n## Delivery\n\n"
            "A raw path is not delivery.\n"
        )
        catalog = json.loads(files["catalog.json"])
        catalog["items"].append({
            "id": "demo-space", "type": "space-template",
            "path": "spaces/demo-space", "version": "1.0.0",
            "portability": "Muse only", "depends_on": [],
            "prerequisites": [],
        })
        files["catalog.json"] = json.dumps(catalog)
        self.assertEqual(self.run_validator(files), 1)


class ValidatorBlockerTests(unittest.TestCase):
    """Fresh-review blockers: silent-green denylist, symlink, empty catalog."""

    def test_empty_or_comments_only_denylist_fails(self):
        harness = ValidatorEndToEndTests()
        files = harness.good_skill()
        for denylist in ("# only a comment\n", "\n\n# nothing here\n"):
            self.assertEqual(
                harness.run_validator(files, denylist=denylist), 1)

    def test_symlink_inside_item_fails_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            item = root / "skills" / "demo-skill"
            item.mkdir(parents=True)
            (item / "SKILL.md").write_text("body", encoding="utf-8")
            (item / "linked.md").symlink_to(item / "SKILL.md")
            original = build_skills.ROOT
            build_skills.ROOT = root
            try:
                errors = []
                build_skills.check_symlinks(errors)
            finally:
                build_skills.ROOT = original
            self.assertEqual(len(errors), 1)
            self.assertIn("symlink", errors[0])

    def test_empty_catalog_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "catalog.json").write_text(
                '{"name": "Demo", "version": "1.0.0", "items": []}',
                encoding="utf-8")
            original = build_skills.ROOT
            build_skills.ROOT = root
            try:
                errors = []
                build_skills.check_catalog(errors)
            finally:
                build_skills.ROOT = original
            self.assertTrue(any("empty" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
