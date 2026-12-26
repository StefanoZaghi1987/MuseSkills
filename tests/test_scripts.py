"""Tests for the skill scripts: the logic the audit found untested."""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_module(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


build_queue = load_module(
    "build_queue", "skills/driving-listening-queue/scripts/build_queue.py"
)
validate_case = load_module(
    "validate_case", "skills/parking-and-walking-route/scripts/validate_case.py"
)


def candidate(**overrides):
    item = {
        "id": "a",
        "source": "podcast",
        "priority": 1,
        "date": "2026-02-01",
        "duration_min": 30,
        "title": "Episode",
    }
    item.update(overrides)
    return item


class BuildQueueTests(unittest.TestCase):
    def test_newest_first_no_unfinished_precedence(self):
        result = build_queue.build_queue(
            {"drive_minutes": 45, "speed": 1.5},
            [
                candidate(id="old", date="2026-01-01", duration_min=70),
                candidate(id="new", date="2026-02-01", duration_min=70),
            ],
        )
        self.assertEqual(result["queue"][0]["id"], "new")

    def test_duplicate_of_confirmed_is_excluded(self):
        result = build_queue.build_queue(
            {},
            [
                candidate(id="orig", confirmed=True),
                candidate(id="dup", duplicate_of="orig"),
            ],
        )
        self.assertEqual(result["queue"], [])

    def test_invalid_values_rejected(self):
        with self.assertRaises(ValueError):
            build_queue.build_queue({"speed": 0}, [candidate()])
        with self.assertRaises(ValueError):
            build_queue.build_queue({}, [candidate(duration_min=-5)])
        with self.assertRaises(ValueError):
            build_queue.build_queue({}, [{"id": "x"}])


class ValidateCaseTests(unittest.TestCase):
    def test_wrong_types_report_not_crash(self):
        errors = validate_case.validate(
            {"case": {}, "car_parks": "x", "routes": [], "sources": []}
        )
        self.assertTrue(any("must be a list" in e for e in errors))

    def test_absurd_values_rejected(self):
        case = json.loads(
            (
                ROOT
                / "skills/parking-and-walking-route/examples/example-case.json"
            ).read_text(encoding="utf-8")
        )
        case["routes"][0]["direction"] = "sideways"
        case["routes"][0]["distance_metres"] = -750
        errors = validate_case.validate(case)
        self.assertTrue(any("direction" in e for e in errors))
        self.assertTrue(any("distance_metres" in e for e in errors))


class InboxConcurrencyTests(unittest.TestCase):
    def test_parallel_adds_lose_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = str(Path(tmp) / "inbox.json")
            env = dict(os.environ, VOICE_NOTE_INBOX=registry)
            script = str(ROOT / "skills/voice-note-inbox/scripts/inbox.py")
            processes = []
            for index in range(20):
                card = json.dumps({"sender": f"Sender {index}", "summary": "x"})
                processes.append(
                    subprocess.Popen(
                        [sys.executable, script, "add", "-"],
                        stdin=subprocess.PIPE,
                        stdout=subprocess.PIPE,
                        env=env,
                        text=True,
                    )
                )
                processes[-1].stdin.write(card)
                processes[-1].stdin.close()
            for process in processes:
                process.wait(timeout=30)
                self.assertEqual(process.returncode, 0)
            notes = json.loads(Path(registry).read_text(encoding="utf-8"))["notes"]
            self.assertEqual(len(notes), 20)


if __name__ == "__main__":
    unittest.main()


class QueuePriorityTest(unittest.TestCase):
    def test_priority_beats_recency(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "bq", ROOT / "skills/driving-listening-queue/scripts/build_queue.py")
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        config = {"drive_minutes": 30, "speed": 1.0, "ad_margin_min": 0, "reserve_count": 0}
        candidates = [
            {"id": "new-low", "source": "s", "title": "N", "priority": 2, "date": "2026-12-26", "duration_min": 20},
            {"id": "old-high", "source": "s", "title": "O", "priority": 1, "date": "2026-01-01", "duration_min": 20},
        ]
        result = module.build_queue(config, candidates)
        queue = result.get("queue", result.get("items", []))
        ids = [item["id"] if isinstance(item, dict) else item for item in queue]
        self.assertEqual(ids[0], "old-high")


class MutationGuardTest(unittest.TestCase):
    def test_ad_margin_changes_budget(self):
        config = {"drive_minutes": 30, "speed": 1.0, "ad_margin_min": 25, "reserve_count": 0}
        result = build_queue.build_queue(config, [candidate(duration_min=20)])
        self.assertEqual(result["budget_min"], 5.0)

    def test_inbox_rejects_invalid_status(self):
        import subprocess as sp
        env = dict(os.environ, VOICE_NOTE_INBOX="/tmp/ms-test-inbox.json")
        proc = sp.run([sys.executable, str(ROOT / "skills/voice-note-inbox/scripts/inbox.py"),
                       "list", "--status", "bogus"], capture_output=True, text=True, env=env)
        self.assertEqual(proc.returncode, 2)


class FifthReviewGuardTest(unittest.TestCase):
    def test_unfinished_gets_no_precedence(self):
        config = {"drive_minutes": 30, "speed": 1.0, "ad_margin_min": 0, "reserve_count": 0}
        candidates = [
            candidate(id="unfinished-old", priority=1, date="2026-01-01", duration_min=20, unfinished=True),
            candidate(id="fresh-new", priority=1, date="2026-12-26", duration_min=20),
        ]
        result = build_queue.build_queue(config, candidates)
        self.assertEqual(result["queue"][0]["id"], "fresh-new")

    def test_inbox_add_rejects_invalid_status(self):
        import subprocess as sp
        env = dict(os.environ, VOICE_NOTE_INBOX="/tmp/ms-test-inbox2.json")
        proc = sp.run([sys.executable, str(ROOT / "skills/voice-note-inbox/scripts/inbox.py"), "add", "-"],
                      input='{"id":"x","status":"bogus"}', capture_output=True, text=True, env=env)
        self.assertEqual(proc.returncode, 2)


class PriorityInversionGuardTest(unittest.TestCase):
    def test_no_priority_inversion(self):
        config = {"drive_minutes": 60, "speed": 1.0, "ad_margin_min": 0, "reserve_count": 2}
        candidates = [
            candidate(id="p1a", priority=1, date="2026-12-26", duration_min=50),
            candidate(id="p1b", priority=1, date="2026-12-25", duration_min=20),
            candidate(id="p2", priority=2, date="2026-12-26", duration_min=10),
        ]
        result = build_queue.build_queue(config, candidates)
        self.assertEqual([i["id"] for i in result["queue"]], ["p1a"])
        self.assertEqual([i["id"] for i in result["reserves"]], ["p1b", "p2"])
