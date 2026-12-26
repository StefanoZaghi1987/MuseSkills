#!/usr/bin/env python3
"""Local voice-note inbox register.

The register is a JSON file in the user's instance, never in this
repository. Its path comes from VOICE_NOTE_INBOX, defaulting to
~/musesskills-data/voice-note-inbox/inbox.json. The configuration lives
beside it (config.json in the same data folder, or VOICE_NOTE_CONFIG),
so a selective install or update of the skill folder never moves or
loses it; sender profiles, the glossary, pending requests and stored
audio live in that same data folder (see SKILL.md, Data paths).

Commands:
  inbox.py add [--allow-no-variants] <card.json>
                                 add a card, replacing any card with the
                                 same id (upsert). A new card must carry
                                 exactly three segmented reply variants;
                                 --allow-no-variants is the explicit
                                 exception for processing, failed or
                                 sender-to-confirm cards, or a declared
                                 flat_legacy card. Fields present in an
                                 update replace the stored ones, including
                                 clearing them with null, "" or [];
                                 changing point text or selection without
                                 regenerated variants is refused.
  inbox.py list [--status S]     list cards (read-only)
  inbox.py set-status <id> <status>
  inbox.py delete <id>           remove a card and its pending requests;
                                 reports the linked audio_ref to delete
  inbox.py validate-card [--require-variants] <card.json>
                                 check a card; touches no register, lock
                                 or directory
  inbox.py validate-config [path]  check the configuration (read-only)
  inbox.py validate-profile <path> check a sender profile (read-only)
  inbox.py config-path           where the configuration is read from
  inbox.py pending-add <request.json>
                                 queue a pending Space/automation request;
                                 the same idempotency key never queues twice
  inbox.py pending-list          pending requests with sanitised counts
  inbox.py pending-close <id>    close after delivery; idempotent
  inbox.py pending-fail <id> <error-kind>
                                 mark failed, count the attempt, stay queued

Read-only and no-change commands write nothing: no lock file, no
directory creation. Validation always runs before any lock is taken;
the lock (POSIX flock, lock-file fallback elsewhere) is held only for
an actual write.

The register carries an explicit schema_version (see register_schema.py).
A register from a previous or unknown schema is refused, never merged:
run scripts/migrate_register.py first, then use the register.

Card schema: id, sender, received_at (ISO), channel, voice_notes (count),
duration_s, summary, themes[], points[] (objects: id, text, included),
urgency (high|medium|low), urgency_reason, uncertain[], reply_drafts{},
reply_variants[] (exactly warm/direct/formal, segmented;
schema/reply-variants.schema.json), drafts_state, audio_ref (optional
reference to the stored audio), transcript, status. Unknown fields are
preserved, never dropped.
"""

import json
import os
import re
import sys
import tempfile
import uuid
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from register_schema import (  # noqa: E402
    CURRENT_SCHEMA_VERSION, PENDING_TYPES, STATUSES, SchemaError,
    dumps_strict, parse_json_strict, validate_card, validate_config,
    validate_current, validate_pending_request, validate_sender_profile,
    write_lock,
)

REGISTRY = os.environ.get(
    "VOICE_NOTE_INBOX",
    os.path.expanduser("~/musesskills-data/voice-note-inbox/inbox.json"),
)
DATA_DIR = os.path.dirname(os.path.abspath(REGISTRY))
PENDING = os.environ.get(
    "VOICE_NOTE_PENDING", os.path.join(DATA_DIR, "pending.json"))


def config_path():
    """Configuration discovery, in order: VOICE_NOTE_CONFIG, then
    config.json beside the register in the user's data folder."""
    env = os.environ.get("VOICE_NOTE_CONFIG")
    if env:
        return env, "VOICE_NOTE_CONFIG"
    return os.path.join(DATA_DIR, "config.json"), "beside_register"


def _read_input(path):
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def load_register():
    """Read and validate the register; a missing one reads as empty.

    Creates nothing: no directory, no lock, no file.
    """
    if not os.path.exists(REGISTRY):
        return {"schema_version": CURRENT_SCHEMA_VERSION, "notes": []}
    if os.path.islink(REGISTRY):
        raise SchemaError("registry is a symlink; refusing to follow it",
                          kind="symlink_refused")
    with open(REGISTRY, encoding="utf-8") as handle:
        data = parse_json_strict(handle.read())
    return validate_current(data)


def _atomic_save(path, data):
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    if os.path.islink(path):
        raise SchemaError("target is a symlink; refusing to follow it",
                          kind="symlink_refused")
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".inbox-",
                               suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(dumps_strict(data, ensure_ascii=False, indent=2))
            handle.write("\n")
        os.chmod(tmp, 0o600)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def save_register(data):
    validate_current(data)
    _atomic_save(REGISTRY, data)


def load_pending():
    """Pending queue as stored; unknown types are counted, not executed."""
    if not os.path.exists(PENDING):
        return {"schema_version": 1, "requests": [], "processed_keys": []}
    if os.path.islink(PENDING):
        raise SchemaError("pending queue is a symlink; refusing",
                          kind="symlink_refused")
    with open(PENDING, encoding="utf-8") as handle:
        data = parse_json_strict(handle.read())
    if not isinstance(data, dict) \
            or not isinstance(data.get("requests"), list) \
            or not isinstance(data.get("processed_keys", []), list):
        raise SchemaError("pending queue is corrupt: expected requests and "
                          "processed_keys lists", kind="corrupt_pending")
    data.setdefault("processed_keys", [])
    return data


def _pending_counts(data):
    by_type, by_status, corrupt = {}, {}, 0
    for request in data["requests"]:
        if not isinstance(request, dict) \
                or not isinstance(request.get("payload"), dict):
            corrupt += 1
            continue
        rtype = request.get("type")
        bucket = rtype if rtype in PENDING_TYPES else "unknown"
        by_type[bucket] = by_type.get(bucket, 0) + 1
        status = request.get("status", "pending")
        bucket = status if status in ("pending", "failed") else "unknown"
        by_status[bucket] = by_status.get(bucket, 0) + 1
    return {"pending_requests": len(data["requests"]),
            "by_type": dict(sorted(by_type.items())),
            "by_status": dict(sorted(by_status.items())),
            "corrupt_payloads": corrupt,
            "processed_keys": len(data["processed_keys"])}


def _fail(message, code=2, kind=None):
    payload = {"error": message}
    if kind:
        payload["error_kind"] = kind
    print(dumps_strict(payload), file=sys.stderr)
    return code


def _schema_fail(exc, code=2):
    return _fail(str(exc), code=code, kind=exc.kind)


def cmd_validate_card(args):
    require = "--require-variants" in args
    args = [a for a in args if a != "--require-variants"]
    if len(args) != 1:
        return _fail("usage: inbox.py validate-card [--require-variants] "
                     "<card.json>")
    try:
        card = validate_card(parse_json_strict(_read_input(args[0])),
                             require_variants=require)
    except SchemaError as exc:
        return _schema_fail(exc)
    except (OSError, ValueError):
        return _fail("invalid card: unreadable or malformed JSON",
                     kind="malformed_json")
    print(dumps_strict({"valid": True,
                        "points": len(card.get("points") or []),
                        "variants": len(card.get("reply_variants") or []),
                        "drafts_state": card.get("drafts_state")}))
    return 0


def cmd_validate_config(args):
    if len(args) > 1:
        return _fail("usage: inbox.py validate-config [path]")
    path, source = (args[0], "explicit") if args else config_path()
    if not os.path.exists(path):
        if args:
            return _fail("configuration file does not exist",
                         kind="config_missing")
        print(dumps_strict({"config": "absent", "source": source,
                            "using_defaults": True}))
        return 0
    try:
        with open(path, encoding="utf-8") as handle:
            config = validate_config(parse_json_strict(handle.read()))
    except SchemaError as exc:
        return _schema_fail(exc)
    except (OSError, ValueError):
        return _fail("invalid configuration: unreadable or malformed JSON",
                     kind="malformed_json")
    print(dumps_strict({"valid": True, "source": source,
                        "fields": sorted(config)}))
    return 0


def cmd_validate_profile(args):
    if len(args) != 1:
        return _fail("usage: inbox.py validate-profile <path>")
    try:
        profile = validate_sender_profile(
            parse_json_strict(_read_input(args[0])))
    except SchemaError as exc:
        return _schema_fail(exc)
    except (OSError, ValueError):
        return _fail("invalid profile: unreadable or malformed JSON",
                     kind="malformed_json")
    print(dumps_strict({"valid": True, "fields": sorted(profile),
                        "form_of_address": profile.get("form_of_address")}))
    return 0


def _points_signature(points):
    return [(p.get("id"), p.get("text"), p.get("included"))
            for p in points or []]


def cmd_add(args):
    allow_flat = "--allow-no-variants" in args
    args = [a for a in args if a != "--allow-no-variants"]
    if len(args) != 1:
        return _fail("usage: inbox.py add [--allow-no-variants] <card.json>")
    # Validate fully before any lock or directory creation.
    try:
        update = parse_json_strict(_read_input(args[0]))
        if not isinstance(update, dict):
            raise SchemaError("card must be a JSON object",
                              kind="invalid_card")
        if "id" in update and (not isinstance(update["id"], str)
                               or not update["id"]):
            raise SchemaError("card id must be a non-empty string",
                              kind="invalid_card_id")
        if update.get("status") is None and "status" in update:
            raise SchemaError("status cannot be cleared", kind="invalid_card")
        existing_data = load_register()
        is_update = bool(update.get("id")) and any(
            n.get("id") == update["id"] for n in existing_data["notes"])
        # A partial update is validated as a patch; the merged card is
        # validated whole below. A new card must carry the variants.
        validate_card(update, require_variants=not allow_flat
                      and not is_update)
        if allow_flat and not is_update \
                and update.get("reply_variants") is None \
                and update.get("drafts_state") != "flat_legacy" \
                and update.get("status") not in (
                        "processing", "failed", "sender_to_confirm", None):
            raise SchemaError(
                "--allow-no-variants covers processing, failed or "
                "sender-to-confirm cards, or a declared flat_legacy card",
                kind="variants_required")
    except SchemaError as exc:
        return _schema_fail(exc, code=1 if exc.kind in (
            "previous_schema", "unknown_schema_version") else 2)
    except (OSError, ValueError):
        return _fail("invalid card: unreadable or malformed JSON",
                     kind="malformed_json")
    note_id = update.get("id")
    existing = next((n for n in existing_data["notes"]
                     if n.get("id") == note_id), None) if note_id else None
    if existing and "points" in update \
            and "reply_variants" not in update \
            and existing.get("reply_variants") is not None:
        try:
            new_points = validate_card(update).get("points")
        except SchemaError as exc:
            return _schema_fail(exc)
        if _points_signature(new_points) != _points_signature(
                existing.get("points")):
            return _fail(
                "points changed without regenerated reply_variants; "
                "regenerate the three variants or keep the points",
                kind="variants_stale")
    try:
        with write_lock(REGISTRY):
            data = load_register()
            existing = next((n for n in data["notes"]
                             if n.get("id") == note_id), None) \
                if note_id else None
            if existing:
                note = dict(existing)
                for key, value in update.items():
                    if value in (None, "", [], {}):
                        note.pop(key, None)  # explicit clearing
                    else:
                        note[key] = value
                if "reply_variants" in update \
                        and not update["reply_variants"]:
                    note["drafts_state"] = "flat_legacy" \
                        if note.get("reply_drafts") else "none"
            else:
                note = {k: v for k, v in update.items()
                        if v not in (None, "", [], {})}
                note.setdefault("id", uuid.uuid4().hex[:12])
                note.setdefault("received_at",
                                datetime.now(timezone.utc).isoformat())
                note.setdefault("status", "to_reply")
            note = validate_card(
                note, require_variants=not allow_flat
                and note.get("drafts_state") != "flat_legacy")
            data["notes"] = [n for n in data["notes"]
                             if n.get("id") != note["id"]] + [note]
            save_register(data)
    except SchemaError as exc:
        return _schema_fail(exc, code=1)
    # Counts and ids only: the sender never reaches the output.
    print(dumps_strict({"added": note["id"], "status": note.get("status"),
                        "variants": len(note.get("reply_variants") or []),
                        "drafts_state": note.get("drafts_state")}))
    return 0


def cmd_list(args):
    status = None
    if args:
        if len(args) != 2 or args[0] != "--status" \
                or args[1] not in STATUSES:
            return _fail("usage: inbox.py list [--status S]")
        status = args[1]
    try:
        data = load_register()
    except SchemaError as exc:
        return _schema_fail(exc, code=1)
    except (OSError, ValueError):
        return _fail("cannot read registry", code=1, kind="corrupt_register")
    notes = [n for n in data["notes"]
             if status is None or n.get("status") == status]
    print(dumps_strict(notes, ensure_ascii=False, indent=2))
    return 0


def cmd_set_status(args):
    if len(args) != 2 or args[1] not in STATUSES:
        return _fail("usage: inbox.py set-status <id> <status>")
    note_id, status = args
    try:
        data = load_register()
    except SchemaError as exc:
        return _schema_fail(exc, code=1)
    current = next((n for n in data["notes"] if n.get("id") == note_id),
                   None)
    if current is None:
        return _fail("card not found", code=1, kind="card_not_found")
    if current.get("status") == status:
        print(dumps_strict({"id": note_id, "status": status,
                            "changed": False}))
        return 0
    try:
        with write_lock(REGISTRY):
            data = load_register()
            for note in data["notes"]:
                if note.get("id") == note_id:
                    note["status"] = status
                    save_register(data)
                    print(dumps_strict({"id": note_id, "status": status,
                                        "changed": True}))
                    return 0
    except SchemaError as exc:
        return _schema_fail(exc, code=1)
    return _fail("card not found", code=1, kind="card_not_found")


def cmd_delete(args):
    if len(args) != 1:
        return _fail("usage: inbox.py delete <id>")
    note_id = args[0]
    try:
        data = load_register()
        pending = load_pending()
    except SchemaError as exc:
        return _schema_fail(exc, code=1)
    card = next((n for n in data["notes"] if n.get("id") == note_id), None)
    if card is None:
        return _fail("card not found", code=1, kind="card_not_found")
    audio_ref = card.get("audio_ref")
    try:
        with write_lock(REGISTRY):
            data = load_register()
            before = len(data["notes"])
            data["notes"] = [n for n in data["notes"]
                             if n.get("id") != note_id]
            if len(data["notes"]) == before:
                return _fail("card not found", code=1, kind="card_not_found")
            save_register(data)
            removed_pending = 0
            if os.path.exists(PENDING):
                with write_lock(PENDING):
                    pending = load_pending()
                    kept = [r for r in pending["requests"]
                            if not (isinstance(r, dict)
                                    and r.get("card_id") == note_id)]
                    removed_pending = len(pending["requests"]) - len(kept)
                    if removed_pending:
                        pending["requests"] = kept
                        _atomic_save(PENDING, pending)
    except SchemaError as exc:
        return _schema_fail(exc, code=1)
    print(dumps_strict({"deleted": 1, "audio_ref": audio_ref,
                        "pending_requests_removed": removed_pending}))
    return 0


def cmd_pending_add(args):
    if len(args) != 1:
        return _fail("usage: inbox.py pending-add <request.json>")
    try:
        request = validate_pending_request(
            parse_json_strict(_read_input(args[0])))
        pending = load_pending()
    except SchemaError as exc:
        return _schema_fail(exc)
    except (OSError, ValueError):
        return _fail("invalid request: unreadable or malformed JSON",
                     kind="malformed_json")
    key = request["idempotency_key"]
    if key in pending["processed_keys"] or any(
            isinstance(r, dict) and r.get("idempotency_key") == key
            for r in pending["requests"]):
        print(dumps_strict({"queued": False, "duplicate": True}))
        return 0
    request = {**request, "status": request.get("status", "pending"),
               "attempts": request.get("attempts", 0)}
    request.setdefault("created_at", datetime.now(timezone.utc).isoformat())
    try:
        with write_lock(PENDING):
            pending = load_pending()
            if key in pending["processed_keys"] or any(
                    isinstance(r, dict) and r.get("idempotency_key") == key
                    for r in pending["requests"]):
                print(dumps_strict({"queued": False, "duplicate": True}))
                return 0
            pending["requests"].append(request)
            _atomic_save(PENDING, pending)
    except SchemaError as exc:
        return _schema_fail(exc, code=1)
    print(dumps_strict({"queued": True, "id": request["id"],
                        "type": request["type"]}))
    return 0


def cmd_pending_list(args):
    if args:
        return _fail("usage: inbox.py pending-list")
    try:
        pending = load_pending()
    except SchemaError as exc:
        return _schema_fail(exc, code=1)
    except (OSError, ValueError):
        return _fail("cannot read pending queue", code=1,
                     kind="corrupt_pending")
    print(dumps_strict({"counts": _pending_counts(pending),
                        "requests": pending["requests"]},
                       ensure_ascii=False, indent=2))
    return 0


def cmd_pending_close(args):
    if len(args) != 1:
        return _fail("usage: inbox.py pending-close <id>")
    try:
        pending = load_pending()
    except SchemaError as exc:
        return _schema_fail(exc, code=1)
    request = next((r for r in pending["requests"]
                    if isinstance(r, dict) and r.get("id") == args[0]), None)
    if request is None:
        # Already closed (or never queued): closing again changes nothing.
        print(dumps_strict({"closed": False, "already_closed": True}))
        return 0
    try:
        with write_lock(PENDING):
            pending = load_pending()
            request = next((r for r in pending["requests"]
                            if isinstance(r, dict)
                            and r.get("id") == args[0]), None)
            if request is None:
                print(dumps_strict({"closed": False,
                                    "already_closed": True}))
                return 0
            pending["requests"] = [r for r in pending["requests"]
                                   if r is not request]
            key = request.get("idempotency_key")
            if isinstance(key, str) and key \
                    and key not in pending["processed_keys"]:
                pending["processed_keys"].append(key)
            _atomic_save(PENDING, pending)
    except SchemaError as exc:
        return _schema_fail(exc, code=1)
    print(dumps_strict({"closed": True, "id": args[0]}))
    return 0


def cmd_pending_fail(args):
    if len(args) != 2 or not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", args[1]):
        return _fail("usage: inbox.py pending-fail <id> <error-kind>")
    try:
        pending = load_pending()
    except SchemaError as exc:
        return _schema_fail(exc, code=1)
    if not any(isinstance(r, dict) and r.get("id") == args[0]
               for r in pending["requests"]):
        return _fail("pending request not found", code=1,
                     kind="pending_not_found")
    try:
        with write_lock(PENDING):
            pending = load_pending()
            for request in pending["requests"]:
                if isinstance(request, dict) \
                        and request.get("id") == args[0]:
                    request["status"] = "failed"
                    attempts = request.get("attempts", 0)
                    request["attempts"] = attempts + 1 \
                        if isinstance(attempts, int) else 1
                    request["error_kind"] = args[1]
                    _atomic_save(PENDING, pending)
                    print(dumps_strict(
                        {"failed": True, "id": args[0],
                         "attempts": request["attempts"]}))
                    return 0
    except SchemaError as exc:
        return _schema_fail(exc, code=1)
    return _fail("pending request not found", code=1,
                 kind="pending_not_found")


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd, args = argv[1], argv[2:]
    handlers = {
        "add": cmd_add,
        "list": cmd_list,
        "set-status": cmd_set_status,
        "delete": cmd_delete,
        "validate-card": cmd_validate_card,
        "validate-config": cmd_validate_config,
        "validate-profile": cmd_validate_profile,
        "pending-add": cmd_pending_add,
        "pending-list": cmd_pending_list,
        "pending-close": cmd_pending_close,
        "pending-fail": cmd_pending_fail,
    }
    if cmd == "config-path":
        path, source = config_path()
        print(dumps_strict({"config_path": path, "source": source,
                            "exists": os.path.exists(path)}))
        return 0
    if cmd not in handlers:
        print(__doc__)
        return 2
    return handlers[cmd](args)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
