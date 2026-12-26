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

    def good_skill(self) -> dict[str, str]:
        return {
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
        return {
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


if __name__ == "__main__":
    unittest.main()
