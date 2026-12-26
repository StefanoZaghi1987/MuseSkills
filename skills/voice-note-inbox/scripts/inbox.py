#!/usr/bin/env python3
"""Local voice-note inbox register.

The register is a JSON file in the user's instance, never in this
repository. Its path comes from VOICE_NOTE_INBOX, defaulting to
~/musesskills-data/voice-note-inbox/inbox.json.

Commands:
  inbox.py add <card.json>       add a card, replacing any card with the same id (upsert)
  inbox.py list [--status S]     list cards
  inbox.py set-status <id> <to_reply|replied|archived>
  inbox.py delete <id>           remove a card from the register

Card schema: id, sender, received_at (ISO), channel, voice_notes (count),
duration_s, summary, themes[], points[], urgency (high|medium|low),
urgency_reason, uncertain[], reply_drafts{}, transcript, status.
"""

import fcntl
import json
import os
import sys
import tempfile
import uuid
from datetime import datetime, timezone

REGISTRY = os.environ.get(
    "VOICE_NOTE_INBOX",
    os.path.expanduser("~/musesskills-data/voice-note-inbox/inbox.json"),
)
STATUSES = {"processing", "sender_to_confirm", "to_reply", "replied", "archived", "failed"}


def load():
    if os.path.exists(REGISTRY):
        with open(REGISTRY, encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict) or not isinstance(data.get("notes"), list):
            raise ValueError("registry is corrupt: expected an object with a notes list")
        return data
    return {"notes": []}


def save(data):
    directory = os.path.dirname(os.path.abspath(REGISTRY))
    os.makedirs(directory, exist_ok=True)
    if os.path.islink(REGISTRY):
        raise ValueError("registry is a symlink; refusing to follow it")
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".inbox-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.chmod(tmp, 0o600)
        os.replace(tmp, REGISTRY)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    directory = os.path.dirname(os.path.abspath(REGISTRY))
    os.makedirs(directory, exist_ok=True)
    if os.path.islink(REGISTRY + ".lock"):
        print("lock file is a symlink; refusing", file=sys.stderr)
        return 1
    lock_handle = open(REGISTRY + ".lock", "a", encoding="utf-8")
    fcntl.flock(lock_handle, fcntl.LOCK_EX)
    try:
        return run(argv)
    finally:
        fcntl.flock(lock_handle, fcntl.LOCK_UN)
        lock_handle.close()


def run(argv):
    cmd = argv[1]
    try:
        data = load()
    except (OSError, ValueError) as exc:
        print(f"cannot read registry: {exc}", file=sys.stderr)
        return 1
    if cmd == "add":
        if len(argv) < 3:
            print("usage: inbox.py add <card.json>", file=sys.stderr)
            return 2
        raw = sys.stdin.read() if argv[2] == "-" else open(argv[2], encoding="utf-8").read()
        try:
            note = json.loads(raw)
        except json.JSONDecodeError as exc:
            print(f"invalid JSON: {exc}", file=sys.stderr)
            return 2
        if not isinstance(note, dict):
            print("card must be a JSON object", file=sys.stderr)
            return 2
        if not isinstance(note.get("id", "x"), str) or not note.get("id", "x"):
            print("card id must be a non-empty string", file=sys.stderr)
            return 2
        note.setdefault("id", uuid.uuid4().hex[:12])
        explicit_status = note.get("status")
        if explicit_status is not None and explicit_status not in STATUSES:
            print(f"invalid status: {explicit_status}", file=sys.stderr)
            return 2
        existing = next((n for n in data["notes"] if n.get("id") == note["id"]), None)
        if existing:
            merged = {**existing, **{k: v for k, v in note.items() if v not in (None, "", [], {})}}
            note = merged
        note.setdefault("received_at", datetime.now(timezone.utc).isoformat())
        note.setdefault("status", "to_reply")
        data["notes"] = [n for n in data["notes"] if n.get("id") != note["id"]] + [note]
        save(data)
        print(json.dumps({"added": note["id"], "sender": note.get("sender")}, ensure_ascii=False))
    elif cmd == "list":
        if "--status" in argv and argv.index("--status") + 1 >= len(argv):
            print("usage: inbox.py list [--status S]", file=sys.stderr)
            return 2
        status = argv[argv.index("--status") + 1] if "--status" in argv else None
        if status is not None and status not in STATUSES:
            print(f"invalid status: {status}", file=sys.stderr)
            return 2
        notes = [n for n in data["notes"] if status is None or n.get("status") == status]
        print(json.dumps(notes, ensure_ascii=False, indent=2))
    elif cmd == "set-status":
        if len(argv) < 4:
            print("usage: inbox.py set-status <id> <status>", file=sys.stderr)
            return 2
        note_id, status = argv[2], argv[3]
        if status not in STATUSES:
            print(f"invalid status: {status}", file=sys.stderr)
            return 2
        for note in data["notes"]:
            if str(note["id"]) == note_id:
                note["status"] = status
                save(data)
                print(json.dumps({"id": note_id, "status": status}))
                return 0
        print(f"card not found: {note_id}", file=sys.stderr)
        return 1
    elif cmd == "delete":
        if len(argv) < 3:
            print("usage: inbox.py delete <id>", file=sys.stderr)
            return 2
        before = len(data["notes"])
        data["notes"] = [n for n in data["notes"] if str(n["id"]) != argv[2]]
        deleted = before - len(data["notes"])
        save(data)
        print(json.dumps({"deleted": deleted}))
        return 0 if deleted else 1
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
