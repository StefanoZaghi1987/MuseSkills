#!/usr/bin/env python3
"""Validate chat-register.json beside the run state; --gate blocks gates.

Fields per chat: seq, title, role, origin, return_to, expiry,
open_return, chat_id, state, completion_recorded, evidence.
Roles accept the title vocabulary and local role language.
"""
import argparse, datetime, json, sys

ROLE_MAP = {"coord": "coordination", "coordination": "coordination",
            "implement": "implementation", "implementation": "implementation",
            "implementa": "implementation", "review": "review",
            "reverify": "reverify", "fix": "fix",
            "analysis": "analysis", "analisi": "analysis"}
STATES = {"open", "deletable", "deleted"}
GATE_BLOCKING_OPEN = {"review", "reverify", "fix", "analysis"}

def _text(value):
    return isinstance(value, str) and bool(value.strip())

def check(data, gate=False):
    errors = []
    if not isinstance(data, dict):
        return ["register is not an object"]
    if not _text(data.get("run")):
        errors.append("run missing or not text")
    if not _text(data.get("coordination_chat")):
        errors.append("coordination_chat missing: single deletion owner unnamed")
    chats = data.get("chats")
    if not isinstance(chats, list):
        return errors + ["chats is not a list"]
    if gate and not chats:
        errors.append("empty register: gate cannot be verified")
    seen_seq, seen_ids = set(), set()
    for chat in chats:
        if not isinstance(chat, dict):
            errors.append("chat entry is not an object"); continue
        seq = chat.get("seq")
        if not isinstance(seq, int) or isinstance(seq, bool) or seq < 0:
            errors.append(f"chat seq invalid: {seq!r}"); continue
        if seq in seen_seq:
            errors.append(f"duplicate seq {seq}")
        seen_seq.add(seq)
        for field in ("title", "origin", "return_to", "expiry"):
            if not _text(chat.get(field)):
                errors.append(f"chat {seq}: {field} missing or not text")
        role = ROLE_MAP.get(chat.get("role")) if isinstance(chat.get("role"), str) else None
        if role is None:
            errors.append(f"chat {seq}: unknown role {chat.get('role')!r}")
        state = chat.get("state")
        if not isinstance(state, str) or state not in STATES:
            errors.append(f"chat {seq}: unknown state {state!r}")
        chat_id = chat.get("chat_id")
        if state in ("deletable", "deleted") and not _text(chat_id):
            errors.append(f"chat {seq}: chat_id missing for deterministic deletion")
        for date_field in ("expiry",):
            value = chat.get(date_field)
            if _text(value):
                try:
                    parsed = datetime.datetime.fromisoformat(value)
                    if parsed.tzinfo is None:
                        raise ValueError("no timezone")
                except ValueError:
                    errors.append(f"chat {seq}: {date_field} is not an ISO datetime with timezone")
        if "open_return" not in chat:
            errors.append(f"chat {seq}: open_return key required (null allowed)")
        open_return = chat.get("open_return")
        if open_return is not None and not _text(open_return):
            errors.append(f"chat {seq}: open_return must be null or non-empty text")
        if gate and not _text(chat_id):
            errors.append(f"chat {seq}: chat_id required at gate")
        if _text(chat_id):
            if chat_id in seen_ids:
                errors.append(f"chat {seq}: duplicate chat_id")
            seen_ids.add(chat_id)
        if state in ("deletable", "deleted"):
            if chat.get("completion_recorded") is not True:
                errors.append(f"chat {seq}: deletable/deleted without recorded completion")
            if not _text(chat.get("evidence")):
                errors.append(f"chat {seq}: deletable/deleted without evidence pointer")
            if chat.get("open_return"):
                errors.append(f"chat {seq}: deletable with open return referencing it")
        if role == "coordination" and state in ("deletable", "deleted") and gate:
            errors.append(f"chat {seq}: coordination is deleted at run end, never deletable or deleted at a gate")
        if gate:
            if state == "deletable":
                errors.append(f"chat {seq} deletable: gate not reached until coordination deletes it")
            expiry = chat.get("expiry")
            if state == "open" and _text(expiry):
                try:
                    parsed_expiry = datetime.datetime.fromisoformat(expiry)
                    if parsed_expiry.tzinfo is not None and parsed_expiry < datetime.datetime.now(datetime.timezone.utc):
                        errors.append(f"chat {seq} open past expiry: reconcile before gate")
                except (ValueError, TypeError):
                    pass
            if state == "open" and role in GATE_BLOCKING_OPEN:
                errors.append(f"chat {seq} open {role}: gate blocked until verdict recorded and chat deleted")
    if gate:
        live = data.get("live_verified_at")
        if not _text(live):
            errors.append("live_verified_at missing: live chat list not verified before gate")
        else:
            try:
                parsed = datetime.datetime.fromisoformat(live)
                if parsed.tzinfo is None or parsed > datetime.datetime.now(datetime.timezone.utc):
                    raise ValueError
            except ValueError:
                errors.append("live_verified_at is not a past ISO datetime with timezone")
    return errors

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("register")
    parser.add_argument("--gate", action="store_true")
    args = parser.parse_args(argv)
    try:
        with open(args.register, encoding="utf-8") as handle:
            text = handle.read()
        def no_dupes(pairs):
            obj = {}
            for key, value in pairs:
                if key in obj:
                    raise ValueError(f"duplicate key {key!r}")
                obj[key] = value
            return obj
        data = json.loads(text, object_pairs_hook=no_dupes)
    except (OSError, ValueError) as exc:
        print(f"ERROR: cannot read register: {exc}")
        return 1
    errors = check(data, gate=args.gate)
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        return 1
    print("Chat register valid" + ("; gate clear." if args.gate else "."))
    return 0

if __name__ == "__main__":
    sys.exit(main())
