#!/usr/bin/env python3
"""Upgrade an existing voice-note register to the current schema.

Usage:
  migrate_register.py <register.json> [--backup <path>] [--mapping <file>]
  migrate_register.py --check <register.json> [--mapping <file>]

Schema 0 is declared as the Italian legacy localisation. A register
localised differently migrates only with a validated ``--mapping`` file
(status_map, urgency_map, provisional_senders, fields; see
register_schema.validate_mapping); without one, unknown values abort
safely instead of being guessed.

The whole transformation is validated in memory first, before any lock
is taken. Only an actual migration takes the write lock (POSIX flock,
lock-file fallback elsewhere), re-reads and re-validates under it,
writes a dated backup of the original and verifies it by hash, then
replaces the register atomically. Output is counts only — card
contents, senders, draft texts, unknown raw values and the backup file
name never reach stdout or stderr; unknown values are counted in an
``unknown`` bucket, and an abort prints the sanitised counts with the
error kind. An unknown schema, status or urgency aborts before anything
is written, backup and lock file included. Running it on a current
register changes nothing and writes no backup or lock.

``--check`` writes nothing: exit 0 when the register is current, exit 3
when a known previous schema needs migration, exit 1 when unknown.
"""

import hashlib
import os
import sys
import tempfile
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from register_schema import (  # noqa: E402
    CURRENT_SCHEMA_VERSION, SchemaError, counts, detect_schema,
    dumps_strict, migrate_data, parse_json_strict, validate_mapping,
    write_lock,
)


def _atomic_write(path, payload):
    directory = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".register-",
                               suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, 0o600)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def _write_verified_backup(path, original_bytes):
    """Write the backup once, then prove it equals the original by hash."""
    if os.path.islink(path) or os.path.exists(path):
        raise SchemaError("backup path already exists; refusing to "
                          "overwrite it", kind="backup_exists")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(original_bytes)
            handle.flush()
            os.fsync(handle.fileno())
    except BaseException:
        if os.path.exists(path):
            os.unlink(path)
        raise
    with open(path, "rb") as handle:
        written = handle.read()
    if hashlib.sha256(written).digest() \
            != hashlib.sha256(original_bytes).digest():
        os.unlink(path)
        raise SchemaError("backup verification failed; register untouched",
                          kind="backup_verification_failed")


def _load(register, mapping):
    with open(register, "rb") as handle:
        original_bytes = handle.read()
    data = parse_json_strict(original_bytes)
    version = detect_schema(data, mapping)
    before = counts(data["notes"], mapping)
    migrated, _, report = migrate_data(data, mapping)
    return original_bytes, version, before, migrated, report


def _abort(exc, data_counts=None):
    payload = {"aborted": True, "error_kind": getattr(exc, "kind",
                                                      "schema_error"),
               "error": str(exc), "written": False}
    if data_counts is not None:
        payload["counts"] = data_counts
    print(dumps_strict(payload), file=sys.stderr)
    return 1


def run(register, check_only, backup_path, mapping):
    if os.path.islink(register):
        print(dumps_strict({"aborted": True,
                            "error_kind": "symlink_refused",
                            "error": "register is a symlink; refusing to "
                                     "follow it", "written": False}),
              file=sys.stderr)
        return 1
    if not os.path.exists(register):
        print(dumps_strict({"aborted": True, "error_kind": "not_found",
                            "error": "register does not exist; nothing to "
                                     "migrate", "written": False}),
              file=sys.stderr)
        return 1
    # Validate fully in memory before any lock: check, idempotent and
    # aborting runs create nothing, lock file included.
    try:
        _, version, before, migrated, report = _load(register, mapping)
    except SchemaError as exc:
        sanitised = None
        try:
            with open(register, "rb") as handle:
                raw = parse_json_strict(handle.read())
            if isinstance(raw, dict) and isinstance(raw.get("notes"), list):
                notes = [n for n in raw["notes"] if isinstance(n, dict)]
                sanitised = counts(notes, mapping)
        except (OSError, ValueError):
            sanitised = None
        return _abort(exc, sanitised)
    except (UnicodeDecodeError, ValueError):
        return _abort(SchemaError("register is not valid JSON",
                                  kind="malformed_json"))
    after = counts(migrated["notes"], mapping)
    if check_only:
        state = "ok" if version == CURRENT_SCHEMA_VERSION \
            else "migration_needed"
        print(dumps_strict({"check": state, "schema_from": version,
                            "schema_to": CURRENT_SCHEMA_VERSION,
                            **before, "report": report}))
        return 0 if version == CURRENT_SCHEMA_VERSION else 3
    if version == CURRENT_SCHEMA_VERSION:
        print(dumps_strict({"migrated": False, "reason": "already current",
                            "schema_from": version,
                            "schema_to": CURRENT_SCHEMA_VERSION,
                            "before": before, "after": after,
                            "report": report, "backup_written": False}))
        return 0
    explicit_backup = backup_path is not None
    if backup_path is None:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup_path = f"{register}.backup-{stamp}"
    try:
        with write_lock(register):
            # Re-read under the lock: another writer may have migrated.
            original_bytes, version, before, migrated, report = _load(
                register, mapping)
            if version == CURRENT_SCHEMA_VERSION:
                after = counts(migrated["notes"], mapping)
                print(dumps_strict(
                    {"migrated": False, "reason": "already current",
                     "schema_from": version,
                     "schema_to": CURRENT_SCHEMA_VERSION,
                     "before": before, "after": after, "report": report,
                     "backup_written": False}))
                return 0
            _write_verified_backup(backup_path, original_bytes)
            payload = (dumps_strict(migrated, ensure_ascii=False, indent=2)
                       + "\n").encode("utf-8")
            _atomic_write(register, payload)
    except SchemaError as exc:
        return _abort(exc, before)
    except OSError:
        return _abort(SchemaError("migration aborted before replacement",
                                  kind="write_failed"), before)
    after = counts(migrated["notes"], mapping)
    print(dumps_strict({"migrated": True, "schema_from": version,
                        "schema_to": CURRENT_SCHEMA_VERSION,
                        "before": before, "after": after, "report": report,
                        "backup_written": True,
                        "backup_location": "explicit_path"
                        if explicit_backup else "beside_register"}))
    return 0


def main(argv):
    args = argv[1:]
    check_only = "--check" in args
    args = [a for a in args if a != "--check"]
    backup_path = mapping_path = None
    for flag in ("--backup", "--mapping"):
        if flag in args:
            index = args.index(flag)
            if index + 1 >= len(args):
                print(__doc__, file=sys.stderr)
                return 2
            if flag == "--backup":
                backup_path = args[index + 1]
            else:
                mapping_path = args[index + 1]
            args = args[:index] + args[index + 2:]
    if len(args) != 1 or (check_only and backup_path):
        print(__doc__, file=sys.stderr)
        return 2
    mapping = None
    if mapping_path is not None:
        try:
            with open(mapping_path, encoding="utf-8") as handle:
                mapping = validate_mapping(parse_json_strict(handle.read()))
        except SchemaError as exc:
            return _abort(exc)
        except (OSError, ValueError):
            return _abort(SchemaError("mapping file is unreadable or not "
                                      "valid JSON", kind="invalid_mapping"))
    return run(args[0], check_only, backup_path, mapping)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
