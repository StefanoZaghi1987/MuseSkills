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



class ParkingEquivalenceTests(unittest.TestCase):
    """Equivalence cases derived from the local instance, fictional data.

    Each defect here was an error for the mature local validator and a
    valid file for the released one before the recovery.
    """

    def example(self):
        return json.loads(
            (
                ROOT
                / "skills/parking-and-walking-route/examples/example-case.json"
            ).read_text(encoding="utf-8")
        )

    def test_example_with_new_fields_validates_clean(self):
        errors, warnings = validate_case.validate_with_warnings(self.example())
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_caption_over_90_characters_rejected(self):
        case = self.example()
        case["routes"][0]["legs"][0]["caption"] = "x" * 91
        errors = validate_case.validate(case)
        self.assertTrue(any("caption" in e and "91" in e for e in errors))

    def test_single_nearby_reference_rejected(self):
        case = self.example()
        case["car_parks"][0]["nearby_references"] = ["only one reference"]
        errors = validate_case.validate(case)
        self.assertTrue(any("nearby_references" in e for e in errors))

    def test_placeholder_coordinates_rejected(self):
        case = self.example()
        case["car_parks"][0]["coordinates"] = {"lat": 0, "lon": 0}
        errors = validate_case.validate(case)
        self.assertTrue(any("0,0" in e for e in errors))

    def test_empty_required_fields_rejected(self):
        case = self.example()
        case["case"]["title"] = ""
        case["car_parks"][0]["name"] = "  "
        case["car_parks"][0]["main_warning"] = ""
        errors = validate_case.validate(case)
        self.assertGreaterEqual(
            sum("missing or empty" in e for e in errors), 3
        )

    def test_outward_only_routes_rejected_for_any_car_park(self):
        case = self.example()
        extra = json.loads(json.dumps(case["routes"][0]))
        extra["id"] = "central-paid-outward"
        extra["car_park_id"] = "central-paid"
        case["routes"].append(extra)
        errors = validate_case.validate(case)
        self.assertTrue(any("central-paid" in e and "return" in e for e in errors))

    def test_bad_reliability_phone_and_hours_rejected(self):
        case = self.example()
        case["car_parks"][0]["reliability"] = "certain"
        case["case"]["destination"]["phones"] = ["call me maybe"]
        case["case"]["destination"]["opening_hours"]["per_source"] = []
        errors = validate_case.validate(case)
        self.assertTrue(any("reliability" in e for e in errors))
        self.assertTrue(any("phone" in e for e in errors))
        self.assertTrue(any("per_source" in e for e in errors))

    def test_typed_plan_b_cross_checked(self):
        case = self.example()
        case["plan_b"][0]["type"] = "helicopter"
        case["plan_b"][0]["coordinates"] = {"lat": 0, "lon": 0}
        case["plan_b"][0]["source_ids"] = ["no-such-source"]
        errors = validate_case.validate(case)
        self.assertTrue(any("plan B" in e and "type" in e for e in errors))
        self.assertTrue(any("0,0" in e for e in errors))
        self.assertTrue(any("unknown source" in e for e in errors))

    def test_distance_interval_validated(self):
        case = self.example()
        case["car_parks"][0]["walking_distance_metres"] = [600, 500]
        errors = validate_case.validate(case)
        self.assertTrue(any("walking_distance_metres" in e for e in errors))

    def test_configured_walking_speed_works_end_to_end(self):
        case = self.example()
        case["case"]["walking_speed_m_per_min"] = 50
        case["routes"][0]["distance_metres"] = 500
        case["routes"][0]["walking_minutes"] = 10
        case["routes"][1]["walking_minutes"] = 12
        case["car_parks"][0]["walking_minutes"] = 11
        errors, _warnings = validate_case.validate_with_warnings(case)
        self.assertEqual(
            [e for e in errors if "walking" in e], []
        )
        # The same minutes under the 75 m/min default disagree.
        del case["case"]["walking_speed_m_per_min"]
        case["routes"][0]["walking_minutes"] = 20
        errors = validate_case.validate(case)
        self.assertTrue(any("75 m/min" in e for e in errors))

    def test_old_case_without_new_fields_warns_not_fails(self):
        case = self.example()
        del case["schema_version"]
        for park in case["car_parks"]:
            park.pop("nearby_references", None)
        for route in case["routes"]:
            for leg in route["legs"]:
                leg.pop("caption", None)
        errors, warnings = validate_case.validate_with_warnings(case)
        self.assertEqual(errors, [])
        self.assertTrue(any("schema_version" in w for w in warnings))
        self.assertTrue(any("caption" in w for w in warnings))



    def test_unhashable_ids_report_not_crash(self):
        mutations = [
            lambda c: c["sources"][0].update(id=["x"]),
            lambda c: c["car_parks"][0].update(id=["x"]),
            lambda c: c["routes"][0].update(car_park_id=["x"]),
            lambda c: c["case"]["verdict"].update(
                recommended_car_park_id=["x"]
            ),
            lambda c: c["plan_b"][0].update(id=["x"]),
            lambda c: c["case"]["destination"]["opening_hours"][
                "per_source"
            ][0].update(source_id=["x"]),
            lambda c: c["case"]["verdict"].update(outward_route_id=["x"]),
        ]
        for mutate in mutations:
            case = self.example()
            mutate(case)
            errors = validate_case.validate(case)  # must not raise
            self.assertTrue(
                any("string id" in e for e in errors), errors
            )

    def test_source_ids_string_is_type_error_not_characters(self):
        case = self.example()
        case["car_parks"][0]["source_ids"] = "example-municipality"
        errors = validate_case.validate(case)
        self.assertTrue(
            any("source_ids must be a list" in e for e in errors), errors
        )
        self.assertFalse(any("unknown source id e" in e for e in errors))

    def test_verdict_routes_must_match_direction_and_car_park(self):
        case = self.example()
        verdict = case["case"]["verdict"]
        verdict["outward_route_id"] = "north-field-return"
        verdict["return_route_id"] = "north-field-outward"
        errors = validate_case.validate(case)
        self.assertTrue(any("outward_route_id" in e for e in errors), errors)
        self.assertTrue(any("return_route_id" in e for e in errors), errors)
        case = self.example()
        extra = json.loads(json.dumps(case["routes"][0]))
        extra["id"] = "central-outward"
        extra["car_park_id"] = "central-paid"
        case["routes"].append(extra)
        case["case"]["verdict"]["outward_route_id"] = "central-outward"
        errors = validate_case.validate(case)
        self.assertTrue(
            any("not the recommended" in e for e in errors), errors
        )

    def test_absence_of_strict_fields_warns_each_one(self):
        case = self.example()
        del case["schema_version"]
        for park in case["car_parks"]:
            park.pop("nearby_references", None)
            park.pop("walking_distance_metres", None)
            park.pop("walking_minutes", None)
        for route in case["routes"]:
            route.pop("name", None)
            route.pop("letter", None)
            for leg in route["legs"]:
                leg.pop("caption", None)
                leg.pop("kind", None)
        for entry in case["plan_b"]:
            entry.pop("id", None)
            entry.pop("type", None)
        errors, warnings = validate_case.validate_with_warnings(case)
        self.assertEqual(errors, [])
        for needle in (
            "schema_version absent",
            "nearby_references absent",
            "walking_distance_metres absent",
            "walking_minutes absent",
            "route name absent",
            "route letter absent",
            "essential caption absent",
            "leg kind absent",
            "plan B id absent",
            "plan B type absent",
        ):
            self.assertTrue(
                any(needle in w for w in warnings), (needle, warnings)
            )

    def test_entrances_list_form_accepted(self):
        case = self.example()
        case["car_parks"][0]["entrances"] = ["north gate", "river gate"]
        errors, _warnings = validate_case.validate_with_warnings(case)
        self.assertEqual(errors, [])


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
