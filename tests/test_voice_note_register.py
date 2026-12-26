"""Voice-note register: schema migration, refusal to mix, segments.

Equivalence cases derived from the local instance's migration procedure,
with fictional data only: backup verified, counts-only output, atomic
replacement, abort without writing, idempotence, and the gate that keeps
new cards out of a previous-schema register.
"""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills/voice-note-inbox"
INBOX = str(SKILL / "scripts/inbox.py")
MIGRATE = str(SKILL / "scripts/migrate_register.py")


def three_variants(points=()):
    variants = []
    for style in ("warm", "direct", "formal"):
        segments = [{"kind": "opening", "text": f"Hi ({style})."}]
        segments += [{"kind": "point", "point_id": pid,
                      "text": f"Point {pid} ({style})."} for pid in points]
        segments.append({"kind": "closing", "text": f"Bye ({style})."})
        variants.append({"style": style, "segments": segments})
    return variants


def legacy_register():
    return {"notes": [
        {"id": 7, "sender": "Alex Fictional", "status": "da_rispondere",
         "urgency": "alta", "questions": ["Lunch on Saturday?"],
         "reply_short": "Short fictional draft",
         "reply_full": "Full fictional draft", "custom_field": "kept"},
        {"id": "b", "sender": "Mittente da confermare",
         "status": "da_rispondere", "urgency": "media"},
        {"id": "c", "sender": "Blair Fictional", "status": "risposto",
         "urgency": "bassa"},
        {"id": "d", "sender": "Casey Fictional", "status": "archiviato"},
    ]}


class MigrationTests(unittest.TestCase):
    def run_migrate(self, register, *extra):
        return subprocess.run(
            [sys.executable, MIGRATE, *extra, str(register)],
            capture_output=True, text=True)

    def write(self, tmp, data, name="inbox.json"):
        path = Path(tmp) / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_legacy_migration_counts_reconcile_and_backup_verified(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = self.write(tmp, legacy_register())
            original = register.read_bytes()
            backup = Path(tmp) / "backup.json"
            proc = self.run_migrate(register, "--backup", str(backup))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual(report["schema_from"], 0)
            self.assertEqual(report["schema_to"], 2)
            self.assertEqual(report["before"]["cards"], 4)
            self.assertEqual(report["after"]["cards"], 4)
            self.assertEqual(report["before"]["by_status"],
                             {"archiviato": 1, "da_rispondere": 2, "risposto": 1})
            self.assertEqual(report["after"]["by_status"],
                             {"archived": 1, "replied": 1,
                              "sender_to_confirm": 1, "to_reply": 1})
            self.assertEqual(report["after"]["by_urgency"],
                             {"high": 1, "low": 1, "medium": 1,
                              "unspecified": 1})
            # Counts only: no sender or draft text in the output.
            self.assertNotIn("Alex", proc.stdout + proc.stderr)
            self.assertNotIn("fictional draft", proc.stdout + proc.stderr)
            self.assertEqual(hashlib.sha256(backup.read_bytes()).hexdigest(),
                             hashlib.sha256(original).hexdigest())
            migrated = json.loads(register.read_text(encoding="utf-8"))
            self.assertEqual(migrated["schema_version"], 2)
            first = migrated["notes"][0]
            self.assertEqual(first["id"], "7")
            self.assertEqual(first["points"], [
                {"id": "p1", "text": "Lunch on Saturday?", "included": True}])
            self.assertEqual(first["reply_drafts"],
                             {"short": "Short fictional draft",
                              "full": "Full fictional draft"})
            self.assertEqual(first["custom_field"], "kept")
            self.assertNotIn("questions", first)

    def test_first_released_schema_migrates(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = self.write(tmp, {"notes": [
                {"id": "a", "sender": "Alex", "status": "to_reply",
                 "urgency": "low", "points": ["One point"],
                 "reply_drafts": {"warm": "Hi"}}]})
            proc = self.run_migrate(register)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(json.loads(proc.stdout)["schema_from"], 1)
            note = json.loads(register.read_text())["notes"][0]
            self.assertEqual(note["points"][0]["id"], "p1")
            self.assertEqual(note["reply_drafts"], {"warm": "Hi"})

    def test_migration_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = self.write(tmp, legacy_register())
            self.assertEqual(self.run_migrate(register).returncode, 0)
            migrated_bytes = register.read_bytes()
            backups = sorted(Path(tmp).glob("*.backup-*"))
            proc = self.run_migrate(register)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertFalse(json.loads(proc.stdout)["migrated"])
            self.assertEqual(register.read_bytes(), migrated_bytes)
            self.assertEqual(sorted(Path(tmp).glob("*.backup-*")), backups)

    def test_unknown_status_aborts_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = legacy_register()
            data["notes"][0]["status"] = "in_attesa_strana"
            register = self.write(tmp, data)
            original = register.read_bytes()
            backup = Path(tmp) / "backup.json"
            proc = self.run_migrate(register, "--backup", str(backup))
            self.assertEqual(proc.returncode, 1)
            self.assertEqual(register.read_bytes(), original)
            self.assertFalse(backup.exists())

    def test_unknown_schema_version_aborts_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = self.write(tmp, {"schema_version": 99, "notes": []})
            original = register.read_bytes()
            proc = self.run_migrate(register)
            self.assertEqual(proc.returncode, 1)
            self.assertEqual(register.read_bytes(), original)
            self.assertEqual(list(Path(tmp).glob("*.backup-*")), [])

    def test_check_reports_migration_needed_then_ok(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = self.write(tmp, legacy_register())
            proc = self.run_migrate(register, "--check")
            self.assertEqual(proc.returncode, 3)
            self.assertEqual(json.loads(proc.stdout)["check"],
                             "migration_needed")
            self.assertEqual(self.run_migrate(register).returncode, 0)
            proc = self.run_migrate(register, "--check")
            self.assertEqual(proc.returncode, 0)
            self.assertEqual(json.loads(proc.stdout)["check"], "ok")


class RefusalToMixTests(unittest.TestCase):
    def run_inbox(self, register, *args, stdin=None):
        env = dict(os.environ, VOICE_NOTE_INBOX=str(register))
        return subprocess.run([sys.executable, INBOX, *args], input=stdin,
                              capture_output=True, text=True, env=env)

    def test_inbox_refuses_previous_schema_until_migrated(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = Path(tmp) / "inbox.json"
            register.write_text(json.dumps(legacy_register()))
            original = register.read_bytes()
            card = json.dumps({"id": "new", "sender": "Devon",
                               "status": "to_reply",
                               "reply_variants": three_variants()})
            proc = self.run_inbox(register, "add", "-", stdin=card)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("migrate_register.py", proc.stderr)
            self.assertEqual(register.read_bytes(), original)
            proc = self.run_inbox(register, "list")
            self.assertEqual(proc.returncode, 1)
            migrate = subprocess.run([sys.executable, MIGRATE, str(register)],
                                     capture_output=True, text=True)
            self.assertEqual(migrate.returncode, 0, migrate.stderr)
            proc = self.run_inbox(register, "add", "-", stdin=card)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(register.read_text())
            self.assertEqual(data["schema_version"], 2)
            self.assertEqual(len(data["notes"]), 5)

    def test_parallel_adds_lose_nothing_and_keep_schema(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = Path(tmp) / "inbox.json"
            env = dict(os.environ, VOICE_NOTE_INBOX=str(register))
            processes = []
            for index in range(20):
                card = json.dumps({"id": f"card-{index}",
                                   "sender": f"Sender {index}",
                                   "reply_variants": three_variants()})
                proc = subprocess.Popen(
                    [sys.executable, INBOX, "add", "-"],
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE, env=env, text=True)
                proc.stdin.write(card)
                proc.stdin.close()
                processes.append(proc)
            for proc in processes:
                proc.wait(timeout=30)
                self.assertEqual(proc.returncode, 0)
            data = json.loads(register.read_text())
            self.assertEqual(data["schema_version"], 2)
            self.assertEqual(len(data["notes"]), 20)


class SegmentedVariantTests(unittest.TestCase):
    def validate(self, card):
        return subprocess.run(
            [sys.executable, INBOX, "validate-card", "-"],
            input=json.dumps(card), capture_output=True, text=True)

    def example(self):
        return json.loads(
            (SKILL / "examples/reply-variants.example.json").read_text())

    def test_example_variants_are_valid(self):
        proc = self.validate(self.example())
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout),
                         {"valid": True, "points": 3, "variants": 3,
                          "drafts_state": "segmented"})

    def test_missing_included_point_rejected(self):
        card = self.example()
        card["reply_variants"][0]["segments"] = [
            s for s in card["reply_variants"][0]["segments"]
            if s.get("point_id") != "p2"]
        proc = self.validate(card)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("exactly once", proc.stderr)

    def test_excluded_point_segment_rejected(self):
        card = self.example()
        segments = card["reply_variants"][0]["segments"]
        segments.insert(-1, {"kind": "point", "point_id": "p3",
                             "text": "Excluded point sneaks back."})
        self.assertEqual(self.validate(card).returncode, 2)

    def test_unknown_segment_kind_rejected(self):
        card = self.example()
        card["reply_variants"][0]["segments"][0]["kind"] = "greeting"
        self.assertEqual(self.validate(card).returncode, 2)

    def test_config_example_declares_form_of_address(self):
        config = json.loads((SKILL / "config.example.json").read_text())
        schema = json.loads(
            (SKILL / "schema/config.schema.json").read_text())
        allowed = schema["properties"]["form_of_address"]["enum"]
        self.assertEqual(allowed, ["informal", "formal", "honorific",
                                   "auto", "custom"])
        self.assertNotIn("language", config)  # no forced language
        self.assertIn(config["form_of_address"], allowed)

    def test_skill_body_carries_interaction_rules(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for heading in ("## Autonomy and approvals", "## Configuration, language and form of address",
                        "## Existing register: schema gate and migration",
                        "## Regenerating drafts without cooling them",
                        "## Pending Space requests: manual recovery"):
            self.assertIn(heading, text)


if __name__ == "__main__":
    unittest.main()


class BlockerRegressionTests(unittest.TestCase):
    """Negative cases for the fresh-review blockers, fictional data only."""

    def run_migrate(self, register, *extra):
        return subprocess.run([sys.executable, MIGRATE, *extra, str(register)],
                              capture_output=True, text=True)

    def run_inbox(self, register, *args, stdin=None, env_extra=None):
        env = dict(os.environ, VOICE_NOTE_INBOX=str(register))
        env.update(env_extra or {})
        return subprocess.run([sys.executable, INBOX, *args], input=stdin,
                              capture_output=True, text=True, env=env)

    def write(self, tmp, data, name="inbox.json"):
        path = Path(tmp) / name
        path.write_text(data if isinstance(data, str) else json.dumps(data),
                        encoding="utf-8")
        return path

    # 1 counts-only / privacy
    def test_unknown_values_bucketed_never_printed(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = legacy_register()
            data["notes"][0]["status"] = "segreto_personale_xyz"
            data["notes"][0]["urgency"] = "urgente_xyz"
            register = self.write(tmp, data)
            proc = self.run_migrate(register)
            self.assertEqual(proc.returncode, 1)
            self.assertNotIn("segreto_personale_xyz", proc.stdout + proc.stderr)
            self.assertNotIn("urgente_xyz", proc.stdout + proc.stderr)
            self.assertNotIn("Alex", proc.stdout + proc.stderr)
            report = json.loads(proc.stderr)
            self.assertTrue(report["aborted"])
            self.assertEqual(report["counts"]["by_status"]["unknown"], 1)
            self.assertFalse(Path(str(register) + ".lock").exists())

    def test_migration_output_has_no_backup_basename(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = self.write(tmp, legacy_register())
            proc = self.run_migrate(register, "--backup",
                                    str(Path(tmp) / "my-secret-backup.json"))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertNotIn("my-secret-backup", proc.stdout)
            self.assertTrue(json.loads(proc.stdout)["backup_written"])

    def test_add_output_has_no_sender(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = Path(tmp) / "inbox.json"
            card = json.dumps({"id": "a", "sender": "Fictional Person",
                               "status": "to_reply",
                               "reply_variants": three_variants()})
            proc = self.run_inbox(register, "add", "-", stdin=card)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertNotIn("Fictional Person", proc.stdout + proc.stderr)

    # 3 migration preservation and strict types
    def test_duplicate_points_and_unknown_fields_preserved_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = self.write(tmp, {"legacy_top": 1, "notes": [
                {"id": "a", "status": "da_rispondere",
                 "questions": ["Same?", "Same?"],
                 "points": [{"id": "px", "text": "Other", "included": True,
                             "note_extra": "kept"}],
                 "mystery_field": "kept"}]})
            proc = self.run_migrate(register)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            report = json.loads(proc.stdout)["report"]
            self.assertEqual(report["duplicate_points_preserved"], 1)
            self.assertEqual(report["preserved_unknown_card_fields"], 1)
            self.assertEqual(report["preserved_unknown_top_level_fields"], 1)
            self.assertEqual(report["preserved_extra_point_keys"], 1)
            note = json.loads(register.read_text())["notes"][0]
            self.assertEqual(len(note["points"]), 3)
            self.assertEqual(len({p["id"] for p in note["points"]}), 3)
            self.assertEqual(note["mystery_field"], "kept")
            self.assertEqual(json.loads(register.read_text())["legacy_top"], 1)

    def test_missing_status_legacy_assumed_counted_current_aborts(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = self.write(tmp, {"notes": [
                {"id": "a", "status": "risposto"},
                {"id": "b", "urgency": "alta"}]})
            proc = self.run_migrate(register)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(json.loads(proc.stdout)["report"]
                             ["assumed_missing_status"], 1)
            notes = json.loads(register.read_text())["notes"]
            self.assertEqual(notes[1]["status"], "to_reply")
        with tempfile.TemporaryDirectory() as tmp:
            register = self.write(tmp, {"schema_version": 2, "notes": [
                {"id": "a"}]})
            proc = self.run_migrate(register, "--check")
            self.assertEqual(proc.returncode, 1)
            self.assertEqual(json.loads(proc.stderr)["error_kind"],
                             "unknown_status")

    def test_strict_id_nan_duplicate_keys_unhashable(self):
        cases = [
            {"notes": [{"id": 1.5, "status": "risposto"}]},
            {"notes": [{"id": ["x"], "status": "risposto"}]},
            {"notes": [{"id": True, "status": "risposto"}]},
            {"notes": [{"id": "a", "status": ["risposto"]}]},
            {"notes": [{"id": "a", "status": "risposto",
                        "duration_s": float("nan")}]},
        ]
        for data in cases:
            with tempfile.TemporaryDirectory() as tmp:
                register = self.write(tmp, json.dumps(data))
                proc = self.run_migrate(register)
                self.assertEqual(proc.returncode, 1, data)
                self.assertNotIn("Traceback", proc.stderr)
        with tempfile.TemporaryDirectory() as tmp:
            register = self.write(
                tmp, '{"notes": [], "notes": []}')
            proc = self.run_migrate(register)
            self.assertEqual(proc.returncode, 1)
            self.assertEqual(json.loads(proc.stderr)["error_kind"],
                             "duplicate_key")
        with tempfile.TemporaryDirectory() as tmp:
            register = self.write(
                tmp, '{"schema_version": 2, "notes": [{"id": "a",'
                     ' "status": "to_reply", "duration_s": 1e999}]}')
            proc = self.run_migrate(register, "--check")
            self.assertEqual(proc.returncode, 1)

    def test_mapping_file_for_other_localisation(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = self.write(tmp, {"notes": [
                {"id": "a", "status": "a_repondre", "urgency": "haute",
                 "questions": ["Lunch?"]}]})
            proc = self.run_migrate(register)
            self.assertEqual(proc.returncode, 1)  # not guessed
            mapping = self.write(tmp, {
                "status_map": {"a_repondre": "to_reply"},
                "urgency_map": {"haute": "high"}}, name="mapping.json")
            proc = self.run_migrate(register, "--mapping", str(mapping))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            note = json.loads(register.read_text())["notes"][0]
            self.assertEqual((note["status"], note["urgency"]),
                             ("to_reply", "high"))
            bad = self.write(tmp, {"status_map": {"x": "invented"}},
                             name="bad.json")
            register2 = self.write(tmp, legacy_register(), name="b.json")
            proc = self.run_migrate(register2, "--mapping", str(bad))
            self.assertEqual(proc.returncode, 1)

    # 4 no-write paths
    def test_check_idempotent_validate_create_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = self.write(tmp, legacy_register())
            self.assertEqual(self.run_migrate(register, "--check")
                             .returncode, 3)
            self.assertEqual(sorted(p.name for p in Path(tmp).iterdir()),
                             ["inbox.json"])
            self.assertEqual(self.run_migrate(register).returncode, 0)
            names = sorted(p.name for p in Path(tmp).iterdir())
            proc = self.run_migrate(register)  # idempotent
            self.assertEqual(proc.returncode, 0)
            self.assertEqual(sorted(p.name for p in Path(tmp).iterdir()),
                             names)
        with tempfile.TemporaryDirectory() as tmp:
            register = Path(tmp) / "sub" / "inbox.json"
            card = json.dumps({"id": "a", "status": "to_reply",
                               "reply_variants": three_variants()})
            proc = self.run_inbox(register, "validate-card",
                                  "--require-variants", "-", stdin=card)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(list(Path(tmp).iterdir()), [])
            proc = self.run_inbox(register, "list")
            self.assertEqual(proc.returncode, 0)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    # 5 config and address
    def test_config_validation_and_discovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = Path(tmp) / "inbox.json"
            proc = self.run_inbox(register, "validate-config")
            self.assertEqual(json.loads(proc.stdout)["using_defaults"], True)
            self.assertEqual(list(Path(tmp).iterdir()), [])
            config = self.write(tmp, {"form_of_address": "custom"},
                                name="config.json")
            proc = self.run_inbox(register, "validate-config")
            self.assertEqual(proc.returncode, 2)  # custom without its form
            config.write_text(json.dumps(
                {"form_of_address": "honorific",
                 "styles": ["warm", "direct"]}))
            self.assertEqual(self.run_inbox(register, "validate-config")
                             .returncode, 2)  # styles must be exactly three
            config.write_text(json.dumps({"form_of_address": "honorific"}))
            proc = self.run_inbox(register, "validate-config")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(json.loads(proc.stdout)["source"],
                             "beside_register")
            profile = self.write(tmp, {"form_of_address": "custom",
                                       "form_of_address_custom": "Mx"},
                                 name="profile.json")
            proc = self.run_inbox(register, "validate-profile", str(profile))
            self.assertEqual(proc.returncode, 0, proc.stderr)

    # 6 pending recovery
    def test_pending_idempotent_unknown_and_corrupt(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = Path(tmp) / "inbox.json"
            request = json.dumps({
                "id": "r1", "idempotency_key": "k1",
                "type": "regenerate_draft", "card_id": "a",
                "payload": {"style": "warm", "included": ["p1"]}})
            proc = self.run_inbox(register, "pending-add", "-",
                                  stdin=request)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            proc = self.run_inbox(register, "pending-add", "-",
                                  stdin=request)
            self.assertTrue(json.loads(proc.stdout)["duplicate"])
            bad = json.dumps({"id": "r2", "idempotency_key": "k2",
                              "type": "teleport", "card_id": "a",
                              "payload": {}})
            self.assertEqual(self.run_inbox(register, "pending-add", "-",
                                            stdin=bad).returncode, 2)
            # Unknown type and corrupt payload already in the queue file
            # are counted in buckets, never executed or printed raw.
            pending = Path(tmp) / "pending.json"
            data = json.loads(pending.read_text())
            data["requests"].append({"id": "r3", "idempotency_key": "k3",
                                     "type": "mystery_xyz", "card_id": "a",
                                     "payload": {}})
            data["requests"].append({"id": "r4", "payload": "broken"})
            pending.write_text(json.dumps(data))
            proc = self.run_inbox(register, "pending-list")
            counts = json.loads(proc.stdout)["counts"]
            self.assertEqual(counts["by_type"]["unknown"], 1)
            self.assertEqual(counts["corrupt_payloads"], 1)
            proc = self.run_inbox(register, "pending-fail", "r1",
                                  "space_unreachable")
            self.assertEqual(json.loads(proc.stdout)["attempts"], 1)
            proc = self.run_inbox(register, "pending-close", "r1")
            self.assertTrue(json.loads(proc.stdout)["closed"])
            proc = self.run_inbox(register, "pending-close", "r1")
            self.assertTrue(json.loads(proc.stdout)["already_closed"])
            proc = self.run_inbox(register, "pending-add", "-",
                                  stdin=request)
            self.assertTrue(json.loads(proc.stdout)["duplicate"])

    # 7 variants exactly three, flat legacy, upsert semantics
    def test_exactly_three_styles_and_extra_keys_rejected(self):
        example = json.loads(
            (SKILL / "examples/reply-variants.example.json").read_text())
        for mutate in (
                lambda c: c["reply_variants"].pop(),
                lambda c: c["reply_variants"][0].update(style="cosy"),
                lambda c: c["reply_variants"][0].update(extra=1),
                lambda c: c["reply_variants"][0]["segments"][0]
                .update(extra=1),
                lambda c: c["reply_variants"].append(
                    dict(c["reply_variants"][0]))):
            card = json.loads(json.dumps(example))
            mutate(card)
            proc = subprocess.run(
                [sys.executable, INBOX, "validate-card", "-"],
                input=json.dumps(card), capture_output=True, text=True)
            self.assertEqual(proc.returncode, 2, proc.stdout)

    def test_new_card_requires_variants_flat_legacy_legitimate(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = Path(tmp) / "inbox.json"
            flat = json.dumps({"id": "a", "status": "to_reply",
                               "reply_drafts": {"warm": "Hi"}})
            self.assertEqual(self.run_inbox(register, "add", "-",
                                            stdin=flat).returncode, 2)
            declared = json.dumps({"id": "a", "status": "to_reply",
                                   "reply_drafts": {"warm": "Hi"},
                                   "drafts_state": "flat_legacy"})
            self.assertEqual(self.run_inbox(
                register, "add", "--allow-no-variants", "-",
                stdin=declared).returncode, 0)
            failed = json.dumps({"id": "b", "status": "failed",
                                 "error": "engine missing"})
            self.assertEqual(self.run_inbox(
                register, "add", "--allow-no-variants", "-",
                stdin=failed).returncode, 0)

    def test_stored_points_strict_no_invented_normalisation(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = self.write(tmp, {"schema_version": 2, "notes": [
                {"id": "a", "status": "to_reply",
                 "points": [{"text": "No id or flag"}],
                 "reply_variants": three_variants(["p1"])}]})
            proc = self.run_inbox(register, "list")
            self.assertEqual(proc.returncode, 1)

    def test_upsert_clearing_and_stale_variants_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = Path(tmp) / "inbox.json"
            card = {"id": "a", "sender": "Alex", "status": "to_reply",
                    "summary": "Old summary",
                    "points": [{"id": "p1", "text": "Lunch?",
                                "included": True}],
                    "reply_variants": three_variants(["p1"])}
            proc = self.run_inbox(register, "add", "-",
                                  stdin=json.dumps(card))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            # Point text change without regenerated variants: refused.
            update = {"id": "a", "points": [
                {"id": "p1", "text": "Dinner instead?", "included": True}]}
            proc = self.run_inbox(register, "add", "-",
                                  stdin=json.dumps(update))
            self.assertEqual(proc.returncode, 2)
            self.assertIn("variants_stale", proc.stderr)
            # Clearing a field really clears it.
            proc = self.run_inbox(register, "add", "-",
                                  stdin=json.dumps({"id": "a",
                                                    "summary": ""}))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            note = json.loads(register.read_text())["notes"][0]
            self.assertNotIn("summary", note)
            # Points change with regenerated variants: accepted.
            update["reply_variants"] = three_variants(["p1"])
            proc = self.run_inbox(register, "add", "-",
                                  stdin=json.dumps(update))
            self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_delete_reports_audio_and_removes_pending(self):
        with tempfile.TemporaryDirectory() as tmp:
            register = Path(tmp) / "inbox.json"
            card = {"id": "a", "status": "to_reply",
                    "audio_ref": "audio/a.ogg",
                    "reply_variants": three_variants()}
            self.assertEqual(self.run_inbox(register, "add", "-",
                                            stdin=json.dumps(card))
                             .returncode, 0)
            request = json.dumps({"id": "r1", "idempotency_key": "k1",
                                  "type": "process_now", "card_id": "a",
                                  "payload": {}})
            self.assertEqual(self.run_inbox(register, "pending-add", "-",
                                            stdin=request).returncode, 0)
            proc = self.run_inbox(register, "delete", "a")
            out = json.loads(proc.stdout)
            self.assertEqual(out["audio_ref"], "audio/a.ogg")
            self.assertEqual(out["pending_requests_removed"], 1)
            proc = self.run_inbox(register, "delete", "a")
            self.assertEqual(proc.returncode, 1)
