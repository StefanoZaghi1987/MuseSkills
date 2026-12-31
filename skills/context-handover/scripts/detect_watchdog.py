#!/usr/bin/env python3
"""Decide whether an open expected return must wake coordination.

This is the deterministic decision core of the watchdog. A platform
adapter (a periodic local check, or a single scheduled wake as the
declared reserve) runs it; the decision logic lives here, where tests
can prove it, not in adapter configuration no test can execute.

It reads the expected-returns register (schema_version 2; schema 1 is
accepted only with no open returns), the current time (injectable with
--now for tests) and the returns folder holding worker evidence files.
It writes nothing: not the register, not the state, not a claim.

Three wake reasons, all independent of the return message itself:

- wake-evidence: an open, unclaimed return whose evidence file exists
  and whose claim file does not;
- wake-due: an expected, unclaimed return whose check_at is reached;
- wake-claimed-unreconciled: an open return with a valid claim (the
  claim file, or the claim reflected in the register) still not
  reconciled when expiry_at is reached, so a claimant who died before
  reconciling cannot stall the chain in silence. Reconciliation is
  idempotent, so this wake never breaks exactly-once taking charge.

Every other case is silent. The claim file ``returns/<id>.claim``,
created exclusively by whoever takes charge, suppresses the evidence
and due wakes: a second arrival reads the existing claim and stops.

Malformed entries refuse in plain words instead of deciding silent.
The detector proves exactly these relations, no wider claim: unique
ids in the one id grammar and unique idempotency keys, known kind
and status, the complete temporal order created_at <= expected_by
<= expiry_at with last_checked_at no earlier than created_at,
check_at present while expected and inside expected_by..expiry_at
whenever present (so a check_at after expiry_at refuses instead of
silencing the final wake), attempts inside its declared cap,
evidence_path canonical or null as the kind allows, a register
claim only from received onward and then exactly the claim shape
with claimed_at no earlier than created_at and the entry's
idempotency key, and, for an open return, a claim file that is
exactly the three recorded lines with a coherent key and a
claimed_at between created_at and the injected now. The boundary
is declared: everything else is the state validator's proof, not
the detector's -- the exact formula value of check_at (from this
same module, never duplicated here), received_at and evidence
relations by status, last_checked_at against expiry_at and against
the formula, a register claim's claimed_at against now, and the
text fields (origin, return_to, next_action_on_expiry, updated_at)
with their placeholder rules. An entry malformed only in those
validator-proved fields still wakes at its recorded check_at, or
at expiry_at when claimed, never silently past expiry.

Output is one JSON object on stdout:
``{"decision": "silent"|"wake-evidence"|"wake-due"|
"wake-claimed-unreconciled", "returns": [{"id": ..., "reason":
"evidence"|"due"|"claimed-unreconciled", "check_at": ...,
"evidence_path": ...}]}`` with waking returns in register order;
evidence outranks due, and due outranks claimed-unreconciled, for
the headline decision when several occur.

Exit codes: 0 silent, 10 wake (either reason), 2 malformed input,
reported as a plain ``error: ...`` line on stderr, never a traceback.

Timing formula, coded here once and used by the state validator:
the expected duration is expected_by minus created_at; grace is
10 percent of it, minimum 5 minutes, maximum 30; the first check_at
is expected_by plus grace, capped at expiry_at so the final wake
lands on the expiry. After a check that finds the work alive,
attempts increments and the next check is 15, then 30, then 60, then
60 minutes repeated, again capped at expiry_at.
"""

import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

OPEN_STATUSES = ("expected", "received")
RETURN_KINDS = (
    "chat-report", "subagent-report", "review-verdict",
    "scheduled-run", "external-reply", "approval",
)
EVIDENCE_FILE_KINDS = ("chat-report", "subagent-report", "review-verdict")
CLAIM_FIELDS = {"by", "claimed_at", "idempotency_key"}
# The one id grammar, shared with the state validator, which loads it
# from this sibling: an id names files inside returns/, so it can
# never carry a path separator or a parent reference.
ID_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9._-]*$"
_ID_RE = re.compile(ID_PATTERN)


def is_valid_id(value):
    """True when ``value`` is an id in the one grammar, ``..`` refused."""
    return (
        isinstance(value, str)
        and ".." not in value
        and _ID_RE.fullmatch(value) is not None
    )
RETURN_FIELDS_V2 = {
    "id", "kind", "origin", "return_to", "created_at", "expected_by",
    "expiry_at", "status", "last_checked_at", "received_at", "evidence",
    "next_action_on_expiry", "idempotency_key", "check_at",
    "evidence_path", "attempts", "claim",
}
REARM_MINUTES = (15, 30, 60)
# Attempts counts due checks at least 15 minutes apart, so this cap
# is over 100 days of checks: beyond any armed window, a larger
# count is corruption, and refusing it keeps validation bounded.
# The state validator loads the same cap from this module.
MAX_ATTEMPTS = 10000


def grace(created_at, expected_by):
    """Grace after expected_by: 10 percent, clamped to 5..30 minutes."""
    duration = expected_by - created_at
    return min(max(duration / 10, timedelta(minutes=5)),
               timedelta(minutes=30))


def first_check_at(created_at, expected_by, expiry_at):
    """First check: expected_by plus grace, capped at expiry_at."""
    return min(expected_by + grace(created_at, expected_by), expiry_at)


def rearm_interval(attempts):
    """Interval after check number ``attempts`` (1-based): 15/30/60/60."""
    if attempts < 1:
        raise ValueError("attempts counts checks already made, from 1")
    return timedelta(minutes=REARM_MINUTES[min(attempts, 3) - 1])


def next_check_at(last_checked_at, attempts, expiry_at):
    """Next check after a live-work check, capped at expiry_at."""
    return min(last_checked_at + rearm_interval(attempts), expiry_at)


def wake_budget(first_wake_at, expiry_at):
    """Repeat-wake instants while a wake stays unclaimed.

    Every 5 minutes up to 12 wakes in the first hour, then hourly,
    with a final wake at expiry_at. After that the watchdog disarms
    and the gap is recorded; this function only enumerates the budget.
    A first wake at or after expiry_at is itself the final wake: the
    budget never schedules an instant in the past. Cursor additions
    clamp at expiry_at, so a first wake minutes before the maximum
    representable datetime enumerates instead of overflowing.
    """
    if first_wake_at >= expiry_at:
        return [first_wake_at]

    def _clamped(moment, delta):
        try:
            return min(moment + delta, expiry_at)
        except OverflowError:
            return expiry_at

    instants = []
    cursor = first_wake_at
    hourly_from = _clamped(first_wake_at, timedelta(hours=1))
    while cursor < expiry_at and len(instants) < 12:
        instants.append(cursor)
        cursor = _clamped(cursor, timedelta(minutes=5))
    cursor = max(cursor, hourly_from)
    while cursor < expiry_at:
        instants.append(cursor)
        cursor = _clamped(cursor, timedelta(hours=1))
    instants.append(expiry_at)
    return instants


def _parse_datetime(value):
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else None


def _strict_json_loads(text):
    def _no_duplicate_keys(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError(f"duplicate JSON key {key!r}")
            obj[key] = value
        return obj

    def _reject_constant(name):
        raise ValueError(f"non-standard JSON constant {name}")

    return json.loads(
        text,
        object_pairs_hook=_no_duplicate_keys,
        parse_constant=_reject_constant,
    )


def _validate_entry(entry, label):
    """Refuse a malformed schema-2 entry in plain words.

    The relations the module docstring lists, for the fields the
    wake decision rests on: a register corrupted after validation,
    or written by a path that skipped it, must wake coordination
    through the adapter's exit-2 contract, never silence the
    watchdog. Returns (check_at, expiry_at, created_at) parsed.
    """
    if entry["kind"] not in RETURN_KINDS:
        raise ValueError(f"{label}: unknown kind {entry['kind']!r}")
    canonical_path = f"returns/{entry['id']}.md"
    evidence_path = entry["evidence_path"]
    if entry["kind"] in EVIDENCE_FILE_KINDS:
        if evidence_path != canonical_path:
            raise ValueError(
                f"{label}: evidence_path must be {canonical_path!r}")
    elif evidence_path is not None and evidence_path != canonical_path:
        raise ValueError(
            f"{label}: evidence_path must be null or {canonical_path!r}")
    times = {}
    for field in ("created_at", "expected_by", "expiry_at",
                  "last_checked_at"):
        times[field] = _parse_datetime(entry[field])
        if times[field] is None:
            raise ValueError(
                f"{label}: {field} is not an ISO datetime with timezone")
    if times["expected_by"] < times["created_at"]:
        raise ValueError(
            f"{label}: expected_by is before created_at")
    if times["expiry_at"] < times["expected_by"]:
        raise ValueError(
            f"{label}: expiry_at is before expected_by")
    if times["last_checked_at"] < times["created_at"]:
        raise ValueError(
            f"{label}: last_checked_at is before created_at")
    check_at = None
    if entry["check_at"] is not None:
        check_at = _parse_datetime(entry["check_at"])
        if check_at is None:
            raise ValueError(
                f"{label}: check_at is not an ISO datetime with timezone")
        if check_at > times["expiry_at"]:
            raise ValueError(
                f"{label}: check_at is after expiry_at; the due "
                "check would land past the final wake and silence "
                "the watchdog")
        if check_at < times["expected_by"]:
            raise ValueError(
                f"{label}: check_at is before expected_by")
    if entry["status"] == "expected" and check_at is None:
        raise ValueError(
            f"{label}: expected return needs check_at, the due check "
            "the watchdog wakes on")
    claim = entry["claim"]
    if entry["status"] in ("received", "reconciled"):
        if not isinstance(claim, dict) or set(claim) != CLAIM_FIELDS:
            raise ValueError(
                f"{label}: {entry['status']} return needs the claim "
                "reflected from its claim file, exactly by, "
                "claimed_at and idempotency_key")
        if not isinstance(claim["by"], str) or not claim["by"].strip():
            raise ValueError(f"{label}: claim by is empty")
        claimed_at = _parse_datetime(claim["claimed_at"])
        if claimed_at is None:
            raise ValueError(
                f"{label}: claim claimed_at is not an ISO datetime "
                "with timezone")
        if claimed_at < times["created_at"]:
            raise ValueError(
                f"{label}: claim claimed_at is before created_at")
        if claim["idempotency_key"] != entry["idempotency_key"]:
            raise ValueError(
                f"{label}: claim idempotency_key disagrees with the "
                "entry idempotency_key")
    elif claim is not None:
        raise ValueError(
            f"{label}: claim is reflected only from received "
            "onward; an unreceived return is unclaimed in the "
            "register, however its claim file stands")
    return check_at, times["expiry_at"], times["created_at"]


def _claim_file_claimed(entry, label, returns_dir, created_at, now):
    """True when a coherent claim file exists; refuse a broken one.

    The claim file is exactly three lines, in order:
    ``claimed_by=<who>``, ``claimed_at=<ISO datetime with
    timezone>``, ``idempotency_key=<the entry key>``, with
    claimed_at between the entry's created_at and now: a claim
    dated before the return existed, or in the future, is not a
    claim anyone won. An empty, unreadable or incoherent claim
    file refuses in plain words instead of suppressing the wake:
    a stray file must not be indistinguishable from a won claim.
    """
    path = Path(returns_dir) / f"{entry['id']}.claim"
    if not path.exists():
        return False
    if not path.is_file():
        raise ValueError(
            f"{label}: claim path exists but is not a file")
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raise ValueError(
            f"{label}: claim file cannot be read as UTF-8 text")
    lines = text.strip().splitlines()
    fields = {}
    for line in lines:
        key, separator, value = line.partition("=")
        if not separator or key in fields:
            raise ValueError(
                f"{label}: claim file must be exactly claimed_by, "
                "claimed_at and idempotency_key lines")
        fields[key] = value.strip()
    if list(fields) != ["claimed_by", "claimed_at", "idempotency_key"]:
        raise ValueError(
            f"{label}: claim file must be exactly claimed_by, "
            "claimed_at and idempotency_key lines, in that order")
    if not fields["claimed_by"]:
        raise ValueError(f"{label}: claim file claimed_by is empty")
    claimed_at = _parse_datetime(fields["claimed_at"])
    if claimed_at is None:
        raise ValueError(
            f"{label}: claim file claimed_at is not an ISO "
            "datetime with timezone")
    if claimed_at < created_at:
        raise ValueError(
            f"{label}: claim file claimed_at is before created_at")
    if claimed_at > now:
        raise ValueError(
            f"{label}: claim file claimed_at is in the future")
    if fields["idempotency_key"] != entry["idempotency_key"]:
        raise ValueError(
            f"{label}: claim file idempotency_key disagrees with "
            "the entry idempotency_key")
    return True


def decide(register, now, returns_dir):
    """Return (decision, waking) or raise ValueError with a plain reason.

    ``register`` is the parsed register object, ``now`` an aware
    datetime, ``returns_dir`` the folder holding evidence and claim
    files. Pure apart from existence checks in that folder.
    """
    if not isinstance(register, dict):
        raise ValueError("expected returns register must be a JSON object")
    if set(register) != {"schema_version", "run_id", "updated_at", "entries"}:
        raise ValueError(
            "expected returns register fields must be exactly "
            "schema_version, run_id, updated_at and entries")
    version = register["schema_version"]
    if type(version) is not int or version not in (1, 2):
        raise ValueError("expected returns schema_version must be 1 or 2")
    if not is_valid_id(register["run_id"]):
        raise ValueError(
            "expected returns run_id is outside the id grammar "
            f"{ID_PATTERN} with '..' refused")
    entries = register["entries"]
    if not isinstance(entries, list):
        raise ValueError("expected returns entries must be a list")
    waking = []
    seen_ids = set()
    seen_keys = set()
    for index, entry in enumerate(entries):
        label = f"expected return entry {index + 1}"
        if not isinstance(entry, dict):
            raise ValueError(f"{label}: must be an object")
        status = entry.get("status")
        if version == 1:
            if status in OPEN_STATUSES:
                raise ValueError(
                    f"{label}: schema_version 1 with an open return; "
                    "migrate the register to schema_version 2 so the "
                    "watchdog can watch it")
            continue
        if set(entry) != RETURN_FIELDS_V2:
            raise ValueError(
                f"{label}: fields must be exactly "
                f"{sorted(RETURN_FIELDS_V2)!r}")
        entry_id = entry["id"]
        if not is_valid_id(entry_id):
            raise ValueError(
                f"{label}: id {entry_id!r} is outside the id grammar "
                f"{ID_PATTERN} with '..' refused; an id names files "
                "inside returns/ and cannot escape it")
        if entry_id in seen_ids:
            raise ValueError(f"{label}: duplicate id {entry_id!r}")
        seen_ids.add(entry_id)
        label = f"expected return {entry_id!r}"
        if status not in OPEN_STATUSES + ("reconciled", "expired",
                                          "cancelled"):
            raise ValueError(f"{label}: unknown status {status!r}")
        key = entry["idempotency_key"]
        if not isinstance(key, str) or not key.strip() or \
                any(char.isspace() for char in key):
            raise ValueError(
                f"{label}: idempotency_key is empty or contains "
                "whitespace")
        if key in seen_keys:
            raise ValueError(
                f"{label}: duplicate idempotency_key {key!r}")
        seen_keys.add(key)
        if type(entry["attempts"]) is not int or \
                not 0 <= entry["attempts"] <= MAX_ATTEMPTS:
            raise ValueError(
                f"{label}: attempts must be an integer between 0 "
                f"and {MAX_ATTEMPTS}")
        check_at, expiry_at, created_at = _validate_entry(entry, label)
        if status not in OPEN_STATUSES:
            continue
        evidence_path = entry["evidence_path"]
        # A reflected claim does not excuse a broken claim file
        # beside it: the file is validated whenever it exists.
        claimed = _claim_file_claimed(
            entry, label, returns_dir, created_at, now) or \
            entry["claim"] is not None
        if claimed:
            # Exactly-once taking charge already happened; the only
            # remaining silence to break is a claim never reconciled
            # into state by expiry. Reconciliation is idempotent.
            if now >= expiry_at:
                waking.append({
                    "id": entry_id,
                    "reason": "claimed-unreconciled",
                    "check_at": entry["check_at"],
                    "evidence_path": evidence_path,
                })
            continue
        evidence_file = None
        if evidence_path:
            evidence_file = Path(returns_dir) / f"{entry_id}.md"
        if evidence_file is not None and evidence_file.is_file():
            waking.append({
                "id": entry_id,
                "reason": "evidence",
                "check_at": entry["check_at"],
                "evidence_path": evidence_path,
            })
        elif status == "expected" and now >= check_at:
            waking.append({
                "id": entry_id,
                "reason": "due",
                "check_at": entry["check_at"],
                "evidence_path": evidence_path,
            })
    reasons = {item["reason"] for item in waking}
    if "evidence" in reasons:
        return "wake-evidence", waking
    if "due" in reasons:
        return "wake-due", waking
    if waking:
        return "wake-claimed-unreconciled", waking
    return "silent", waking

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("register", help="expected-returns.json to read")
    parser.add_argument(
        "--now",
        help="current time as ISO datetime with timezone "
             "(default: now, UTC); injectable for tests",
    )
    parser.add_argument(
        "--returns-dir",
        help="folder holding evidence and claim files "
             "(default: returns/ beside the register)",
    )
    args = parser.parse_args(argv)
    now = datetime.now(timezone.utc)
    if args.now is not None:
        now = _parse_datetime(args.now)
        if now is None:
            print("error: --now is not an ISO datetime with timezone",
                  file=sys.stderr)
            return 2
    register_path = Path(args.register)
    try:
        text = register_path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: register cannot be read: {exc.strerror or exc}",
              file=sys.stderr)
        return 2
    except UnicodeDecodeError:
        print("error: register is not valid UTF-8", file=sys.stderr)
        return 2
    try:
        register = _strict_json_loads(text)
    except (json.JSONDecodeError, ValueError, RecursionError) as exc:
        message = getattr(exc, "msg", str(exc))
        print(f"error: register is not valid JSON: {message}",
              file=sys.stderr)
        return 2
    returns_dir = (Path(args.returns_dir) if args.returns_dir
                   else register_path.parent / "returns")
    try:
        decision, waking = decide(register, now, returns_dir)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({"decision": decision, "returns": waking}))
    return 0 if decision == "silent" else 10


if __name__ == "__main__":
    sys.exit(main())
