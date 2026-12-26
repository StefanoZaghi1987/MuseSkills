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
                variants = [
                    {"style": style, "segments": [
                        {"kind": "opening", "text": "Hi."},
                        {"kind": "closing", "text": "Bye."}]}
                    for style in ("warm", "direct", "formal")]
                card = json.dumps({"sender": f"Sender {index}",
                                   "summary": "x",
                                   "reply_variants": variants})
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


check_sources = load_module(
    "check_sources", "skills/driving-listening-queue/scripts/check_sources.py"
)


class DrivingEquivalenceTests(unittest.TestCase):
    """Equivalence cases derived from the local instance, fictional data."""

    def config(self, **overrides):
        config = {
            "drive_minutes": 45, "speed": 1.5, "fallback_speed": 1.25,
            "ad_margin_min": 5, "reserve_count": 2, "language": "en",
            "sources": [
                {"name": "shorts", "platform": "youtube", "channel_id": "UC_A",
                 "handle": "@a", "kind": "shorts", "priority": 1, "plan": "free"},
                {"name": "long", "platform": "youtube", "channel_id": "UC_B",
                 "handle": "@b", "kind": "long", "priority": 2, "plan": "free",
                 "topic_include": ["ai"], "backlog_from": "2026-01-10"},
            ],
        }
        config.update(overrides)
        return config

    def item(self, **overrides):
        item = {"id": "x", "source": "shorts", "title": "Item",
                "date": "2026-02-01", "duration_min": 10, "is_short": True}
        item.update(overrides)
        return item

    def test_filters_duplicates_and_report_counts(self):
        result = build_queue.build_queue(self.config(), [
            self.item(id="new", title="AI news"),
            self.item(id="dup", title="AI news", date="2026-01-20"),
            self.item(id="wrong-kind", title="Long", is_short=False),
            self.item(id="wrong-lang", title="Autre", language="fr"),
            self.item(id="off-topic", source="long", title="Cooking",
                      is_short=False),
            self.item(id="old-backlog", source="long", title="AI old",
                      is_short=False, date="2026-01-01"),
            self.item(id="unknown-kind", title="Mystery", is_short=None),
        ])
        self.assertEqual([i["id"] for i in result["queue"]], ["new"])
        self.assertEqual([i["id"] for i in result["duplicates"]], ["dup"])
        report = result["per_source"]
        self.assertEqual(report["shorts"]["duplicates"], 1)
        self.assertEqual(report["shorts"]["filtered_kind"], 1)
        self.assertEqual(report["shorts"]["filtered_language"], 1)
        self.assertEqual(report["shorts"]["filtered_unknown_kind"], 1)
        self.assertEqual(report["long"]["filtered_topic"], 1)
        self.assertEqual(report["long"]["filtered_backlog"], 1)

    def test_unknown_date_duration_partial_not_failure(self):
        result = build_queue.build_queue(self.config(), [
            self.item(id="dated", duration_min=30),
            self.item(id="undated", title="Fallback item", date=None,
                      age_text="2 days ago", duration_min=None,
                      provenance="channel_tabs_fallback"),
        ], {"shorts": {"ok": True, "provenance": "channel_tabs_fallback",
                       "primary_error": "feed down"}})
        self.assertEqual(result["coverage"], "partial_unknown_duration")
        self.assertEqual(result["unknown_duration_queued"], 1)
        self.assertEqual(result["per_source"]["shorts"]["unknown_date"], 1)
        self.assertIn("recovered by fallback",
                      result["per_source"]["shorts"]["errors"][0])

    def test_mixing_weights_interleave_priorities(self):
        candidates = [
            self.item(id=f"p1-{i}", title=f"A{i}", date=f"2026-02-0{i+1}",
                      duration_min=5)
            for i in range(4)
        ] + [
            self.item(id=f"p2-{i}", source="long", title=f"AI B{i}",
                      date=f"2026-02-0{i+1}", duration_min=5, is_short=False)
            for i in range(2)
        ]
        result = build_queue.build_queue(
            self.config(mixing={"1": 2, "2": 1}, drive_minutes=60), candidates)
        priorities = [i["priority"] for i in result["queue"]]
        self.assertEqual(priorities[:3].count(1), 2)
        self.assertEqual(priorities[:3].count(2), 1)

    def test_playlist_link_never_exceeds_cap(self):
        link = build_queue.build_youtube_playlist_link(
            [f"v{i}" for i in range(62)], cap=50)
        self.assertEqual(len(link["included_ids"]), 50)
        self.assertEqual(len(link["omitted_ids"]), 12)
        link = build_queue.build_youtube_playlist_link(
            [f"v{i}" for i in range(62)], cap=500)
        self.assertEqual(len(link["included_ids"]), 50)

    def test_playlist_verification_uses_redirect(self):
        class Response:
            status = 303
            headers = {"Location": "https://www.youtube.com/watch?v=v0&list=PLx"}
            def getcode(self):
                return 303
            def geturl(self):
                return ""
        outcome = build_queue.verify_playlist_link(
            "https://www.youtube.com/watch_videos?video_ids=v0",
            opener=lambda req, timeout: Response())
        self.assertTrue(outcome["verified"])
        outcome = build_queue.verify_playlist_link(
            "https://example.invalid/x",
            opener=lambda req, timeout: (_ for _ in ()).throw(OSError("down")))
        self.assertFalse(outcome["verified"])

    def test_trip_filling_episode_alone(self):
        config = self.config(sources=[
            {"name": "pod", "platform": "spotify", "show_uri": "spotify:show:X",
             "kind": "episodes", "priority": 1, "plan": "free"},
            {"name": "shorts", "platform": "youtube", "channel_id": "UC_A",
             "kind": "shorts", "priority": 2, "plan": "free"},
        ])
        result = build_queue.build_queue(config, [
            {"id": "ep", "source": "pod", "title": "Episode",
             "date": "2026-02-01", "duration_min": 70},
            self.item(id="s", duration_min=5),
        ])
        self.assertTrue(result["trip_filling"])
        self.assertEqual([i["id"] for i in result["queue"]], ["ep"])
        self.assertEqual(result["reserves"], [])

    def test_fallback_speed_and_free_plan_checklist(self):
        result = build_queue.build_queue(self.config(), [self.item()])
        checklist = " ".join(result["delivery"]["checklist"])
        self.assertIn("1.25x", checklist)
        self.assertIn("advertisements", checklist)
        self.assertIn("background", checklist)
        self.assertTrue(result["delivery"]["remote_start"]["requires_active_device"])

    def test_feed_failure_recovers_through_fallback(self):
        source = self.config()["sources"][0]
        original_rss = check_sources.youtube_rss
        original_tabs = check_sources.youtube_tabs
        original_meta = check_sources.video_meta
        try:
            check_sources.youtube_rss = lambda cid, language=None: {"error": "feed down"}
            check_sources.youtube_tabs = lambda handle, kind=None, language=None: ([
                {"date": None, "age_text": "1 day ago", "video_id": "v1",
                 "title": "Recovered", "is_short": True}], [])
            check_sources.video_meta = lambda vid, language=None: {
                "video_id": vid, "duration_sec": 60, "is_short": True}
            result = check_sources.youtube_source(source, self.config())
        finally:
            check_sources.youtube_rss = original_rss
            check_sources.youtube_tabs = original_tabs
            check_sources.video_meta = original_meta
        self.assertTrue(result["ok"])
        self.assertEqual(result["provenance"], "channel_tabs_fallback")
        self.assertEqual(result["primary_error"], "feed down")
        candidate = result["candidates"][0]
        self.assertIsNone(candidate["date"])
        self.assertEqual(candidate["age_text"], "1 day ago")

    def test_fallback_failure_declares_both_errors(self):
        source = self.config()["sources"][0]
        original_rss = check_sources.youtube_rss
        original_tabs = check_sources.youtube_tabs
        try:
            check_sources.youtube_rss = lambda cid, language=None: {"error": "feed down"}
            def boom(handle, kind=None, language=None):
                raise RuntimeError("tabs down")
            check_sources.youtube_tabs = boom
            result = check_sources.youtube_source(source, self.config())
        finally:
            check_sources.youtube_rss = original_rss
            check_sources.youtube_tabs = original_tabs
        self.assertFalse(result["ok"])
        self.assertEqual(result["error"], "feed down")
        self.assertIn("tabs down", result["fallback_error"])

    def test_language_propagates_to_headers_and_binary_discovery(self):
        headers = check_sources._headers("it")
        self.assertIn("it", headers["Accept-Language"])
        found = check_sources.discover_spotify_binary(
            {"spotify_api_bin": "/declared/helper"}, {})
        self.assertEqual(found, "/declared/helper")


class DrivingReviewBlockerTests(unittest.TestCase):
    def config(self, **overrides):
        config = {
            "drive_minutes": 45, "speed": 1.5, "ad_margin_min": 5,
            "reserve_count": 2, "language": "en",
            "sources": [
                {"name": "shorts", "platform": "youtube", "channel_id": "UC_A",
                 "handle": "@a", "kind": "shorts", "priority": 1, "plan": "free"},
                {"name": "pod", "platform": "spotify", "show_uri": "spotify:show:X",
                 "kind": "episodes", "priority": 2, "plan": "free"},
            ],
        }
        config.update(overrides)
        return config

    def item(self, **overrides):
        item = {"id": "x", "source": "shorts", "title": "Item",
                "date": "2026-02-01", "duration_min": 10, "is_short": True}
        item.update(overrides)
        return item

    def test_confirmed_states_excluded_and_string_bool_not_confirmed(self):
        result = build_queue.build_queue(self.config(), [
            self.item(id="a", title="A", state="Completed"),
            self.item(id="b", title="B", state="listened"),
            self.item(id="c", title="C", confirmed=True),
            self.item(id="d", title="D", confirmed="false"),
        ])
        self.assertEqual([i["id"] for i in result["queue"]], ["d"])
        self.assertEqual(result["per_source"]["shorts"]["confirmed_excluded"], 3)

    def test_backlog_days_without_reference_date_filters(self):
        config = self.config()
        config["sources"][0]["backlog_days"] = 14
        result = build_queue.build_queue(config, [
            self.item(id="ancient", date="2020-01-01")])
        self.assertEqual(result["queue"], [])
        self.assertEqual(result["per_source"]["shorts"]["filtered_backlog"], 1)

    def test_other_platform_counted_and_report_initialised(self):
        result = build_queue.build_queue(self.config(), [
            self.item(id="s", duration_min=60),
            {"id": "ep", "source": "pod", "title": "Episode",
             "date": "2026-02-01", "duration_min": 60},
        ])
        self.assertIn("pod", result["per_source"])
        self.assertEqual(result["per_source"]["pod"]["other_platform"], 1)
        for entry in result["per_source"].values():
            accounted = sum(entry[k] for k in (
                "confirmed_excluded", "filtered_kind", "filtered_language",
                "filtered_topic", "filtered_backlog", "filtered_unknown_kind",
                "duplicates", "queued", "reserves", "remaining_backlog",
                "other_platform"))
            self.assertEqual(accounted, entry["candidates"])

    def test_semantic_topic_filter_not_executed_as_terms(self):
        config = self.config()
        config["sources"][0]["topic_filter"] = (
            "artificial intelligence, programming and relevant science")
        result = build_queue.build_queue(config, [
            self.item(id="keep", title="AI agents in practice"),
            self.item(id="drop", title="Cooking", topic_match=False),
        ])
        self.assertEqual([i["id"] for i in result["queue"]], ["keep"])
        self.assertEqual(result["per_source"]["shorts"]["filtered_topic"], 1)

    def test_mixing_trip_filling_and_multiplatform_checklist(self):
        result = build_queue.build_queue(
            self.config(mixing={"1": 1, "2": 1}), [
                self.item(id="big", duration_min=70),
                {"id": "ep", "source": "pod", "title": "Episode",
                 "date": "2026-02-01", "duration_min": 10},
            ])
        self.assertTrue(result["trip_filling"])
        self.assertEqual(result["reserves"], [])
        result = build_queue.build_queue(
            self.config(one_platform_per_drive=False, drive_minutes=60), [
                self.item(id="s", duration_min=20),
                {"id": "ep", "source": "pod", "title": "Episode",
                 "date": "2026-02-01", "duration_min": 20},
            ])
        self.assertIn("switch platform only while parked",
                      " ".join(result["delivery"]["checklist"]))

    def test_reserve_cap_unknown_date_order_and_state_precedence(self):
        candidates = [
            self.item(id="undated", title="U", date=None, duration_min=30),
            self.item(id="old-progress", title="O", date="2026-01-01",
                      duration_min=30, state="in_progress"),
            self.item(id="new", title="N", date="2026-02-10", duration_min=30),
            self.item(id="extra", title="E", date="2025-12-01", duration_min=30),
        ]
        result = build_queue.build_queue(
            self.config(reserve_count=1), candidates)
        self.assertEqual(result["queue"][0]["id"], "new")
        self.assertEqual(len(result["reserves"]), 1)
        ordered = [i["id"] for i in result["queue"] + result["reserves"]]
        self.assertLess(ordered.index("old-progress"), ordered.index("undated")
                        if "undated" in ordered else 99)

    def test_verify_link_rejects_foreign_host_and_no_list(self):
        class Response:
            status = 404
            headers = {"Location": "https://example.invalid/watch?list=x"}
            def getcode(self):
                return 404
            def geturl(self):
                return ""
        outcome = build_queue.verify_playlist_link(
            "https://www.youtube.com/watch_videos?video_ids=v0",
            opener=lambda req, timeout: Response())
        self.assertFalse(outcome["verified"])
        outcome = build_queue.verify_playlist_link("file:///etc/passwd")
        self.assertFalse(outcome["verified"])

    def test_partial_tab_fallback_declared(self):
        source = self.config()["sources"][0]
        original = (check_sources.youtube_rss, check_sources.youtube_tabs,
                    check_sources.video_meta)
        try:
            check_sources.youtube_rss = lambda cid, language=None: {"error": "down"}
            check_sources.youtube_tabs = lambda handle, kind=None, language=None: (
                [{"date": None, "age_text": None, "video_id": "v1",
                  "title": "Long", "is_short": False}],
                ["shorts: RuntimeError: tab down"])
            check_sources.video_meta = lambda vid, language=None: {
                "video_id": vid, "duration_sec": 600, "is_short": False}
            result = check_sources.youtube_source(source, self.config())
        finally:
            (check_sources.youtube_rss, check_sources.youtube_tabs,
             check_sources.video_meta) = original
        self.assertTrue(result["ok"])
        self.assertIn("shorts", result["tab_errors"][0])
        self.assertTrue(result["warnings"])
        self.assertIsNone(result["candidates"][0]["language"])
        self.assertEqual(result["candidates"][0]["kind"], "long")
