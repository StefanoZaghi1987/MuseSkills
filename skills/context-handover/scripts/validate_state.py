#!/usr/bin/env python3
"""Validate a context-handover state, its structured twin and register.

The narrative state, structured state.json and expected-returns.json
register live beside each other and are all mandatory: the command
line imposes the two structured artefacts beside the narrative state
with no flag needed to ask for them, and they are not optional.
Mechanical checks only: required sections present, next step non-empty,
a verification outcome recorded for every unit marked done, approvals
and the resume contract recorded, structured state schema and types,
the generated summary block in the narrative state byte-identical to
the block generated from state.json, narrative and structured fields
agreeing, expected returns cross-checked against the register, no
placeholders, ledger lines well formed when a ledger is given, and
freshness against an expected commit or a maximum file age when given.
Form and agreement are provable here; completeness and truth are
proven by the restart test and review, not by this script. Live text
and governed-value placeholder semantics follow the one shared
definition in references/governed-values.md beside this skill,
executed against both validators by shared cases in the repository
tests. The structured-state schema is also written outside this code
in references/structured-state-schema.json; the constants below are
its executable form and the repository tests assert complete
agreement, every field, type, enum, const and rule. Schema
validation is a gate before any use of structured data: schema
errors stop validation with a plain message, the generated summary
block is built and compared only on schema-valid structured state,
and wrong types on any governed field refuse through the command
line, never with a traceback.
"""

import argparse
import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

REQUIRED_SECTIONS = (
    "Units",
    "Decisions taken",
    "Open questions",
    "Approvals",
    "Resume contract",
    "Expected returns",
    "Rules that hold",
    "Checks not run and refused actions",
    "For the next session",
)
UNIT_STATES = ("not started", "in progress", "blocked", "failed", "done")
RESUME_POLICIES = ("automatic-approved-run", "announce-and-ask", "manual")
LEDGER_EVENTS = (
    "measurement",
    "compaction",
    "subagent-batch",
    "hand-over",
    "checkpoint",
    "review",
    "resume",
    "return",
    "watchdog",
)
RETURN_KINDS = (
    "chat-report",
    "subagent-report",
    "review-verdict",
    "scheduled-run",
    "external-reply",
    "approval",
)
RETURN_STATUSES = ("expected", "received", "reconciled", "expired", "cancelled")
OPEN_RETURN_STATUSES = ("expected", "received")
RETURN_FIELDS_V1 = {
    "id",
    "kind",
    "origin",
    "return_to",
    "created_at",
    "expected_by",
    "expiry_at",
    "status",
    "last_checked_at",
    "received_at",
    "evidence",
    "next_action_on_expiry",
    "idempotency_key",
}
# Schema 2 adds the watchdog fields: when the next check is due, where
# the worker writes evidence before its return message, how many due
# checks already ran, and the exactly-once claim reflected from the
# claim file. Schema 1 stays readable only with no open returns: an
# open chain the watchdog cannot watch refuses, in plain words.
RETURN_FIELDS = RETURN_FIELDS_V1 | {
    "check_at",
    "evidence_path",
    "attempts",
    "claim",
}
RETURN_CLAIM_FIELDS = {"by", "claimed_at", "idempotency_key"}
# The one id grammar, coded in detect_watchdog.py beside this script
# and loaded from there; the identical fallback below only carries
# validation when the sibling is absent, and the repository tests
# assert the two patterns agree. An id names files inside returns/,
# so it can never carry a path separator or a parent reference.
ID_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9._-]*$"
_ID_RE = re.compile(ID_PATTERN)


def _is_valid_id(value):
    timing = _timing()
    if timing is not None and hasattr(timing, "is_valid_id"):
        return timing.is_valid_id(value)
    return (
        isinstance(value, str)
        and ".." not in value
        and _ID_RE.fullmatch(value) is not None
    )
# Kinds whose worker writes an evidence file before returning; the
# other kinds may declare evidence_path null, with the due check as
# their only wake reason.
EVIDENCE_FILE_KINDS = ("chat-report", "subagent-report", "review-verdict")
WATCHDOG_MODES = ("hook", "cron", "manual-declared")
WATCHDOG_MAX_POLL_SECONDS = 86400  # 1440 minutes, configuration lowers only
WATCHDOG_MAX_ARMED_HOURS = 168
# Attempts cap, coded in detect_watchdog.py and loaded from there;
# the identical fallback carries validation when the sibling is
# absent, and the repository tests assert the two agree.
MAX_ATTEMPTS = 10000
STRUCTURED_STATE_FIELDS = {
    "schema_version",
    "run_id",
    "run",
    "units",
    "approvals_given",
    "approvals_still_required",
    "resume",
    "next_step",
    "open_returns",
}
STRUCTURED_RESUME_FIELDS = {
    "policy",
    "approval_scope",
    "trigger",
    "register",
    "watchdog",
    "claim",
}
STRUCTURED_UNIT_STATES = (
    "not-started",
    "in-progress",
    "blocked",
    "failed",
    "done",
)
STRUCTURED_SCHEMA_VERSION = 1
STRUCTURED_RUN_STATES = ("open", "closed")
STRUCTURED_SUMMARY_START = "<!-- structured-state:start -->"
STRUCTURED_SUMMARY_END = "<!-- structured-state:end -->"
REGISTER_FILENAME = "expected-returns.json"
STRUCTURED_FILENAME = "state.json"
PLACEHOLDER_RE = re.compile(
    r"<[A-Za-z][A-Za-z0-9 ,;:/_?()-]*>"
    r"|\b(?:TODO|TBD|FIXME)\s*[:\]]"
    r"|\[(?:TODO|TBD|FIXME)\]"
)
LEDGER_LINE_RE = re.compile(
    r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}) \| ([a-z-]+) \| [^|]+ \| .+$"
)

_TIMING = None


def _timing():
    """The watchdog timing formula, coded once in detect_watchdog.py.

    Loaded from beside this script so validator and detector can
    never disagree on grace or rearm intervals. Returns None when the
    sibling script is absent; callers refuse in plain words then,
    because a check_at nobody can recompute is not deterministic.
    """
    global _TIMING
    if _TIMING is None:
        import importlib.util

        sibling = Path(__file__).resolve().parent / "detect_watchdog.py"
        if not sibling.is_file():
            _TIMING = False
        else:
            spec = importlib.util.spec_from_file_location(
                "context_handover_detect_watchdog", sibling)
            module = importlib.util.module_from_spec(spec)
            try:
                spec.loader.exec_module(module)
            except Exception:
                _TIMING = False
            else:
                _TIMING = module
    return _TIMING or None


def parse_watchdog(value):
    """Parse the watchdog grammar, or return None when malformed.

    ``disarmed``, or ``armed; mode=<hook|cron|manual-declared>;
    id=<watchdog id>; poll every <seconds> seconds; armed_at <ISO
    datetime with timezone>; expires <ISO datetime with timezone>``.
    Poll 0 is the manual-declared form only: a declaration, not a
    protection, and it says so in its own grammar.
    """
    if value == "disarmed":
        return {"state": "disarmed"}
    if not isinstance(value, str):
        return None
    match = re.fullmatch(
        r"armed; mode=(hook|cron|manual-declared); id=([^;\s]+); "
        r"poll every (\d+) seconds; armed_at (.+?); expires (.+)",
        value,
    )
    if not match:
        return None
    armed_at = _parse_datetime(match.group(4))
    expires = _parse_datetime(match.group(5))
    if armed_at is None or expires is None:
        return None
    # A poll with an enormous digit count is a plain refusal (over
    # the ceiling), never an int-conversion exception: cap the
    # parsed value far above the ceiling instead of converting.
    digits = match.group(3).lstrip("0") or "0"
    poll_seconds = 10 ** 9 if len(digits) > 9 else int(digits)
    return {
        "state": "armed",
        "mode": match.group(1),
        "id": match.group(2),
        "poll_seconds": poll_seconds,
        "armed_at": armed_at,
        "expires": expires,
    }



def _live_state_text(text):
    """State text with fenced blocks and HTML comment spans removed."""
    kept = []
    fence_char = None
    fence_len = 0
    for line in text.splitlines():
        if fence_char is None:
            opening = re.match(r"^[ ]{0,3}(`{3,}|~{3,})(.*)$", line)
            if opening and not (
                opening.group(1)[0] == "`" and "`" in opening.group(2)
            ):
                fence_char = opening.group(1)[0]
                fence_len = len(opening.group(1))
                continue
            if line.startswith(("    ", "\t")):
                continue
            kept.append(line)
        else:
            closing = re.match(r"^[ ]{0,3}(`{3,}|~{3,})[ \t]*$", line)
            if (
                closing
                and closing.group(1)[0] == fence_char
                and len(closing.group(1)) >= fence_len
            ):
                fence_char = None
    source = "\n".join(kept)
    out = []
    position = 0
    while True:
        opening = source.find("<!--", position)
        if opening == -1:
            out.append(source[position:])
            break
        out.append(source[position:opening])
        cursor = source.find("-->", opening + 4)
        if cursor == -1:
            break
        cursor += 3
        while source.count("<!--", opening, cursor) > source.count(
            "-->", opening, cursor
        ):
            next_closing = source.find("-->", cursor)
            if next_closing == -1:
                cursor = len(source)
                break
            cursor = next_closing + 3
        position = cursor
    return "".join(out)


def _canonical_heading(raw):
    name = re.sub(r"[*_`]", "", raw).rstrip(" #:").strip()
    name = re.sub(r"\s+", " ", name).lower()
    known = {section.lower(): section for section in REQUIRED_SECTIONS}
    known.update({"resume contract": "Resume contract", "expected returns": "Expected returns"})
    return known.get(name, name.title())

def _sections(text):
    """Map level-2 heading to its body, fenced blocks excluded."""
    sections = {}
    current = None
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = re.match(r"^[ ]{0,3}##[ \t]+(.+?)\s*$", line)
        if match:
            current = _canonical_heading(match.group(1))
            sections.setdefault(current, [])
        elif current is not None:
            sections[current].append(line)
    return {name: "\n".join(lines) for name, lines in sections.items()}


def _fields(section):
    """Parse '- Label: value' lines into a label-to-value mapping."""
    fields = {}
    duplicates = []
    for line in section.splitlines():
        match = re.match(r"^[ \t]*(?:[-*+]|\d+[.)])?[ \t]*[*_`]{0,2}([A-Za-z][A-Za-z ]*?)[*_`]{0,2}:[ \t]*(.*)$", line)
        if not match:
            continue
        raw_label = re.sub(r"\s+", " ", match.group(1).strip())
        value = match.group(2).strip().lstrip("*").strip()
        label = {"approval scope":"Approval scope","open ids":"Open ids","open entries":"Open entries"}.get(raw_label.lower(), raw_label.title())
        if label in fields:
            duplicates.append(label)
        fields[label] = value
    return fields, duplicates


def _parse_datetime(value):
    """Parse an ISO datetime that must carry a timezone."""
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else None


def _is_empty_value(value):
    # Type before any string operation: a non-string governed value
    # is invalid/empty here, never an AttributeError.
    if not isinstance(value, str) or not value:
        return True
    normalised = value.strip().strip(".").lower()
    return not normalised or normalised in {
        "none", "none yet", "n/a", "na", "tbd", "todo", "fixme", "placeholder",
        "-", "—", "–",
    } or bool(re.match(r"(?:todo|tbd|fixme)\b", normalised))


def _is_placeholder_value(value):
    """One placeholder semantics for every governed value.

    Empty and declared-absence forms, angle-bracket template forms and
    TODO/TBD/FIXME anywhere in the value are placeholders. Legitimate
    body prose is not governed by this helper, and threshold
    comparisons such as '< 70%' are not angle placeholders.
    """
    if not isinstance(value, str):
        return True
    if _is_empty_value(value):
        return True
    import html as _html
    decoded = _html.unescape(value)
    if re.search(r"<\s*[A-Za-z_][^>]*>|\{\{[^}]*\}\}|\$\{[^}]*\}", decoded, re.DOTALL):
        return True
    if re.fullmatch(r"\s*(?:\[[^\]]*\]|\{[^}]*\})\s*\.?\s*", value, re.DOTALL):
        return True
    if re.search(r"\b(?:TO-DO|FIX-ME|TBA|XXX)\b", value, re.IGNORECASE):
        return True
    if re.fullmatch(r"\s*(?:\?{2,}|%[^%]*%|__[^_]*__)\s*\.?\s*", value):
        return True
    if re.fullmatch(r"[\s\-_=\.\u2026]+", value):
        return True  # punctuation-only
    if re.fullmatch(r"\s*(?:%[a-zA-Z]|\$[A-Za-z_][A-Za-z0-9_]*)\s*", value):
        return True
    if value.strip().lower() in {"to be filled", "fill me in", "lorem ipsum"}:
        return True
    return bool(re.search(r"\b(?:TODO|TBD|FIXME)\b", value, re.IGNORECASE))

def _validate_resume_contract(section, errors, now=None):
    fields, duplicates = _fields(section)
    for label in duplicates:
        errors.append(f"resume contract field duplicated: {label!r}")
    for label in ("Policy", "Approval scope", "Trigger", "Register",
                  "Watchdog", "Claim"):
        if label not in fields:
            errors.append(f"resume contract field missing: {label!r}")
    for label in ("Policy", "Approval scope", "Watchdog", "Claim"):
        if label in fields and not fields[label].strip(" ."):
            errors.append(f"resume contract field empty: {label!r}")
    approval_scope = fields.get("Approval scope", "")
    if approval_scope.strip(" .") and _is_placeholder_value(approval_scope) and approval_scope.strip().strip(".").lower() not in {"none", "none yet"}:
        errors.append("resume contract approval scope is a placeholder")
    for label in ("Trigger", "Register"):
        if label in fields and fields[label].strip() and _is_placeholder_value(fields[label]):
            errors.append(f"resume contract {label.lower()} is a placeholder")
    policy = fields.get("Policy", "")
    if policy and policy not in RESUME_POLICIES:
        errors.append(
            f"resume policy {policy!r} is not one of {RESUME_POLICIES!r}"
        )
    if policy == "automatic-approved-run" and _is_empty_value(
        fields.get("Approval scope", "")
    ):
        errors.append(
            "automatic resumption requires the approved run scope to be "
            "recorded; without it the policy is announce-and-ask"
        )
    if "Trigger" in fields and _is_empty_value(fields["Trigger"]):
        errors.append("resume contract trigger is empty")
    if "Register" in fields and _is_empty_value(fields["Register"]):
        errors.append("resume contract register pointer is empty")
    watchdog = fields.get("Watchdog", "")
    if watchdog:
        parsed = parse_watchdog(watchdog)
        if parsed is None:
            errors.append(
                "watchdog must be 'disarmed' or 'armed; "
                "mode=<hook|cron|manual-declared>; id=<watchdog id>; "
                "poll every <seconds> seconds; armed_at <ISO datetime "
                "with timezone>; expires <ISO datetime with timezone>'"
            )
        elif parsed["state"] == "armed":
            if policy == "manual":
                errors.append(
                    "manual resumption must not arm a watchdog; declare "
                    "the watchdog disarmed"
                )
            if _is_placeholder_value(parsed["id"]):
                errors.append("watchdog id is a placeholder")
            if not _is_valid_id(parsed["id"]):
                errors.append(
                    "watchdog id is outside the id grammar "
                    f"{ID_PATTERN} with '..' refused")
            poll = parsed["poll_seconds"]
            if parsed["mode"] == "manual-declared" and poll != 0:
                errors.append(
                    "manual-declared watchdog polls nothing: poll every "
                    "0 seconds, a declaration and not a protection"
                )
            if parsed["mode"] != "manual-declared" and poll == 0:
                errors.append(
                    "armed watchdog poll cadence must be at least "
                    "1 second; 0 is the manual-declared form only"
                )
            if poll > WATCHDOG_MAX_POLL_SECONDS:
                errors.append(
                    "watchdog poll cadence exceeds the declared "
                    "maximum of 86400 seconds"
                )
            armed_at, expires = parsed["armed_at"], parsed["expires"]
            if expires <= armed_at:
                errors.append("watchdog expiry is not after armed_at")
            elif expires - armed_at > timedelta(
                    hours=WATCHDOG_MAX_ARMED_HOURS):
                errors.append(
                    "watchdog armed time exceeds the declared "
                    "maximum of 168 hours"
                )
            if now is not None and expires <= now:
                errors.append("watchdog expiry is already past")
            if now is not None and armed_at > now + timedelta(days=1):
                errors.append("watchdog armed_at is in the future")
    claim = fields.get("Claim", "")
    if claim and claim.strip().strip(".").lower() != "none":
        match = re.fullmatch(
            r"id=([^;]+); checkpoint=([^;]+); "
            r"status=(claimed|completed|released); claimed_at=([^;]+); "
            r"by=(.+)",
            claim,
        )
        if not match:
            errors.append(
                "resume claim must be 'none' or carry id, checkpoint, "
                "status, claimed_at and by, so taking charge is "
                "idempotent and auditable"
            )
        else:
            for label, value in (
                ("id", match.group(1)), ("checkpoint", match.group(2)),
                ("by", match.group(5)),
            ):
                if _is_placeholder_value(value) or (
                    label in {"id", "checkpoint"} and re.search(r"\s", value.strip())
                ):
                    errors.append(f"resume claim {label} is empty, a placeholder or contains whitespace")
            claimed_at = _parse_datetime(match.group(4))
            if claimed_at is None:
                errors.append("resume claim claimed_at is not an ISO datetime with timezone")
            elif now is not None and claimed_at > now + timedelta(days=1):
                errors.append("resume claim claimed_at is in the future")
    return fields


def _validate_expected_returns_section(section, resume_fields, returns_data, errors):
    fields, duplicates = _fields(section)
    for label in duplicates:
        errors.append(f"expected returns field duplicated: {label!r}")
    for label in ("Register", "Open entries", "Open ids"):
        if label not in fields:
            errors.append(f"expected returns field missing: {label!r}")
    register = fields.get("Register", "")
    if register and _is_placeholder_value(register):
        errors.append("expected returns register pointer is empty or a placeholder")
    if (
        register
        and resume_fields.get("Register")
        and register != resume_fields["Register"]
    ):
        errors.append(
            "expected returns register pointer disagrees with the resume "
            "contract register pointer"
        )
    open_count = None
    if "Open entries" in fields:
        try:
            open_count = int(fields["Open entries"])
            if open_count < 0:
                raise ValueError
        except ValueError:
            errors.append("expected returns open entries is not a count")
    open_ids = []
    if "Open ids" in fields:
        raw_ids = fields["Open ids"].strip()
        if raw_ids.lower() != "none":
            open_ids = [item.strip() for item in raw_ids.split(",") if item.strip()]
            if len(open_ids) != len(set(open_ids)):
                errors.append("expected returns open ids duplicate an id")
            if "none" in [item.lower() for item in open_ids]:
                errors.append("expected returns open ids mixes none with ids")
            for item in open_ids:
                if _is_placeholder_value(item) or not _is_valid_id(item):
                    errors.append(
                        f"expected returns open id {item!r} is a "
                        "placeholder or outside the id grammar"
                    )
    if open_count is not None and open_count != len(open_ids):
        errors.append(
            "expected returns open count disagrees with the open ids listed"
        )
    if returns_data is not None:
        register_open_ids = [
            entry["id"]
            for entry in returns_data.get("entries", [])
            if isinstance(entry, dict)
            and entry.get("status") in OPEN_RETURN_STATUSES
            and isinstance(entry.get("id"), str)
        ]
        if set(register_open_ids) != set(open_ids):
            errors.append(
                "expected returns open ids in state disagree with the "
                "structured register"
            )
        if open_count is not None and open_count != len(register_open_ids):
            errors.append(
                "expected returns open count in state disagrees with "
                "the structured register"
            )



def _strict_json_loads(text, label):
    """Strict JSON: duplicate keys and non-standard constants refuse."""
    def _no_duplicate_keys(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError(f"duplicate JSON key {key!r}")
            obj[key] = value
        return obj

    def _reject_constant(name):
        raise ValueError(f"non-standard JSON constant {name}")

    try:
        return json.loads(
            text,
            object_pairs_hook=_no_duplicate_keys,
            parse_constant=_reject_constant,
        ), []
    except json.JSONDecodeError as exc:
        return None, [f"{label} is not valid JSON: {exc.msg}"]
    except RecursionError:
        return None, [
            f"{label} is nested too deeply to validate; plain "
            "refusal, never a traceback"
        ]
    except ValueError as exc:
        return None, [f"{label} is not valid JSON: {exc}"]


def generated_summary_block(data):
    """The one generated summary block materialised from state.json.

    The narrative state carries this block verbatim between the
    structured-state markers; any divergence between the block and
    state.json is a validation error, so the two files cannot tell
    two versions of the governed fields. Call only on schema-valid
    data: schema validation gates every use of structured state.
    """
    units = ",".join(f"{key}={value}" for key, value in data["units"].items())
    line = (
        "Generated from state.json: "
        f"run={data['run']}; units={units}; "
        f"approvals_given={json.dumps(data['approvals_given'], ensure_ascii=False)}; "
        "approvals_still_required="
        f"{json.dumps(data['approvals_still_required'], ensure_ascii=False)}; "
        f"resume={json.dumps(data['resume'], ensure_ascii=False, sort_keys=True)}; "
        f"next_step={json.dumps(data['next_step'], ensure_ascii=False)}; "
        f"open_returns={json.dumps(data['open_returns'], ensure_ascii=False)}."
    )
    return f"{STRUCTURED_SUMMARY_START}\n{line}\n{STRUCTURED_SUMMARY_END}"


def structured_schema_errors(data):
    """Schema errors for already-parsed structured state, or [].

    This is the gate: callers use structured data only when this
    returns no errors. Exact fields, exact types: a boolean is not
    an integer, a string is not a list.
    """
    errors = []
    if not isinstance(data, dict):
        return ["structured state state.json must be a JSON object"]
    if set(data) != STRUCTURED_STATE_FIELDS:
        return [
            "structured state fields must be exactly "
            f"{sorted(STRUCTURED_STATE_FIELDS)!r}"
        ]
    # True gate, phase one: types of every governed field, before
    # any semantic or string operation on any value. A valid value
    # in one field combined with a wrong type in another stops
    # here; nothing already invalid is ever used, even inside this
    # schema check.
    type_errors = []
    if type(data["schema_version"]) is not int:
        type_errors.append(
            "structured state schema_version must be the integer 1")
    for field in ("run_id", "run", "next_step"):
        if not isinstance(data[field], str):
            type_errors.append(
                f"structured state {field} must be a string")
    if not isinstance(data["units"], dict):
        type_errors.append(
            "structured state units must be a non-empty object")
    else:
        for key, value in data["units"].items():
            if not isinstance(value, str):
                type_errors.append(
                    f"structured state unit {key!r} state must be a string")
    for field in ("approvals_given", "approvals_still_required",
                  "open_returns"):
        if not isinstance(data[field], list) or not all(
            isinstance(item, str) for item in data[field]
        ):
            type_errors.append(
                f"structured state {field} must be a list of strings")
    if not isinstance(data["resume"], dict):
        type_errors.append("structured state resume must be an object")
    elif set(data["resume"]) != STRUCTURED_RESUME_FIELDS:
        type_errors.append(
            "structured state resume fields must be exactly "
            f"{sorted(STRUCTURED_RESUME_FIELDS)!r}")
    else:
        for field in sorted(STRUCTURED_RESUME_FIELDS):
            if not isinstance(data["resume"][field], str):
                type_errors.append(
                    f"structured state resume {field} must be a string")
    if type_errors:
        return type_errors
    # Phase two: semantics, on values whose types are proven.
    if type(data["schema_version"]) is not int or data["schema_version"] != STRUCTURED_SCHEMA_VERSION:
        errors.append("structured state schema_version must be the integer 1")
    run_id = data["run_id"]
    if (
        not isinstance(run_id, str)
        or _is_placeholder_value(run_id)
        or not _is_valid_id(run_id)
    ):
        errors.append(
            "structured state run_id is empty, a placeholder or "
            f"outside the id grammar {ID_PATTERN} with '..' refused")
    if data["run"] not in STRUCTURED_RUN_STATES:
        errors.append("structured state run must be 'open' or 'closed'")
    units = data["units"]
    if not isinstance(units, dict) or not units:
        errors.append("structured state units must be a non-empty object")
    else:
        for key, value in units.items():
            if _is_placeholder_value(key) or re.search(r"\s", key):
                errors.append(f"structured state unit id {key!r} is a placeholder or contains whitespace")
            if value not in STRUCTURED_UNIT_STATES:
                errors.append(
                    f"structured state unit {key!r} state {value!r} is not "
                    f"one of {STRUCTURED_UNIT_STATES!r}"
                )
    for field in ("approvals_given", "approvals_still_required"):
        value = data[field]
        if not isinstance(value, list) or not all(
            isinstance(item, str) and not _is_placeholder_value(item)
            for item in value
        ):
            errors.append(
                f"structured state {field} must be a list of non-empty strings"
            )
        elif len(value) != len(set(value)):
            errors.append(f"structured state {field} duplicates an entry")
    resume = data["resume"]
    if not isinstance(resume, dict) or set(resume) != STRUCTURED_RESUME_FIELDS:
        errors.append(
            "structured state resume fields must be exactly "
            f"{sorted(STRUCTURED_RESUME_FIELDS)!r}"
        )
    else:
        if resume["policy"] not in RESUME_POLICIES:
            errors.append(
                f"structured state resume policy {resume['policy']!r} is "
                f"not one of {RESUME_POLICIES!r}"
            )
        for field in ("approval_scope", "trigger", "register", "watchdog", "claim"):
            value = resume[field]
            if not isinstance(value, str) or not value.strip():
                errors.append(f"structured state resume {field} must be a non-empty string")
            elif field in ("trigger", "register") and _is_placeholder_value(value):
                errors.append(f"structured state resume {field} is a placeholder")
            elif field in ("approval_scope", "watchdog", "claim") and (
                _is_placeholder_value(value)
                and value.strip().strip(".").lower()
                not in {"none", "none yet", "disarmed"}
                and not value.startswith("armed")
                and not value.startswith("id=")
            ):
                errors.append(f"structured state resume {field} is a placeholder")
        if resume.get("register") != REGISTER_FILENAME:
            errors.append(
                "structured state resume register must be "
                f"{REGISTER_FILENAME!r} beside the narrative state"
            )
        if resume.get("policy") == "automatic-approved-run" and _is_empty_value(
            resume.get("approval_scope", "")
        ):
            errors.append(
                "structured state automatic resumption requires the "
                "approved run scope to be recorded"
            )
    next_step = data["next_step"]
    if not isinstance(next_step, str) or _is_placeholder_value(next_step):
        errors.append("structured state next_step is empty or a placeholder")
    open_returns = data["open_returns"]
    if not isinstance(open_returns, list) or not all(
        isinstance(item, str)
        and not _is_placeholder_value(item)
        and _is_valid_id(item)
        for item in open_returns
    ):
        errors.append(
            "structured state open_returns must be a list of return ids"
        )
    elif len(open_returns) != len(set(open_returns)):
        errors.append("structured state open_returns duplicates an id")
    return errors


def parse_structured_state(text):
    """Parse structured state.json, schema as a gate before any use.

    Schema: references/structured-state-schema.json beside this
    skill; the constants at the top of this file are its executable
    form, with complete agreement asserted by the repository tests.
    Duplicate keys and non-standard JSON constants refuse. On any
    schema error the data is None: no caller may build the summary
    block or cross-check fields from schema-invalid data.
    """
    data, errors = _strict_json_loads(text, "structured state state.json")
    if errors:
        return None, errors
    errors = structured_schema_errors(data)
    if errors:
        return None, errors
    return data, []


def _validate_structured_against_narrative(raw_text, text, sections,
                                           resume_fields, structured,
                                           returns_data, errors):
    """Governed fields tell one version in narrative and structured state."""
    if not isinstance(structured, dict) or set(structured) != STRUCTURED_STATE_FIELDS:
        return  # schema errors already recorded
    # Generated summary block, compared with state.json exactly.
    starts = raw_text.count(STRUCTURED_SUMMARY_START)
    ends = raw_text.count(STRUCTURED_SUMMARY_END)
    if starts != 1 or ends != 1:
        errors.append(
            "narrative state must carry exactly one generated structured "
            f"summary block, found {starts} start and {ends} end markers"
        )
    else:
        start = raw_text.index(STRUCTURED_SUMMARY_START)
        end = raw_text.index(STRUCTURED_SUMMARY_END) + len(STRUCTURED_SUMMARY_END)
        generated_line = generated_summary_block(structured).splitlines()[1]
        live_probe = _live_state_text(
            raw_text.replace(
                STRUCTURED_SUMMARY_START, "\x00summary-start\x00"
            ).replace(STRUCTURED_SUMMARY_END, "\x00summary-end\x00")
        )
        block_live = (
            "\x00summary-start\x00\n" + generated_line
            + "\n\x00summary-end\x00"
        ) in live_probe
        if raw_text[start:end] == generated_summary_block(structured) and (
            not block_live
        ):
            errors.append(
                "generated structured summary block must sit in live "
                "text; hidden in a fence or comment it does not "
                "satisfy the state"
            )
        if raw_text[start:end] != generated_summary_block(structured):
            errors.append(
                "generated structured summary block diverges from "
                "state.json; regenerate it from the structured state, "
                "do not edit it by hand"
            )
    title = re.search(r"^# State:[ \t]*([^\n]*)", text, re.MULTILINE)
    if title and structured["run_id"] != title.group(1).strip():
        errors.append("structured state run_id disagrees with the state title")
    run_match = re.search(r"^\*\*Run:\*\* (open|closed)\s*$", text, re.MULTILINE)
    if run_match and structured["run"] != run_match.group(1):
        errors.append("structured state run disagrees with the narrative Run line")
    next_match = re.search(r"\*\*Next step:\*\*[ \t]*([^\n]*)", text)
    if next_match and structured["next_step"] != next_match.group(1).strip():
        errors.append(
            "structured state next_step disagrees with the narrative "
            "Next step; governed fields live in state.json and the "
            "narrative carries the same version"
        )
    # Approvals tell one exhaustive version: the narrative lists
    # them in governed form, one label per entry separated by
    # semicolons, and the sets must be exactly equal. Substring,
    # subset and intersection agreement are not one version.
    approvals_text = sections.get("Approvals", "")
    for field, label in (("approvals_given", "Given"),
                         ("approvals_still_required", "Still required")):
        match = re.search(
            rf"^- {label}:[ \t]*([^\n]*)$", approvals_text, re.MULTILINE)
        if not match:
            errors.append(
                f"narrative Approvals must list {label} entries in "
                "governed form, one label per entry separated by "
                "semicolons, exactly matching the structured state"
            )
            continue
        raw = match.group(1).strip().rstrip(".")
        narrative_entries = (
            [] if raw.lower() == "none"
            else [item.strip() for item in raw.split(";") if item.strip()]
        )
        if set(narrative_entries) != set(structured[field]) or (
            len(narrative_entries) != len(structured[field])
        ):
            errors.append(
                f"structured state {field} {structured[field]!r} and "
                f"narrative {label} {narrative_entries!r} are not the "
                "same exhaustive set; narrative, structured state and "
                "register tell one version"
            )
    if isinstance(structured["resume"], dict):
        narrative_resume = {
            "policy": resume_fields.get("Policy"),
            "approval_scope": resume_fields.get("Approval scope"),
            "trigger": resume_fields.get("Trigger"),
            "register": resume_fields.get("Register"),
            "watchdog": resume_fields.get("Watchdog"),
            "claim": resume_fields.get("Claim"),
        }
        for field, narrative_value in narrative_resume.items():
            if narrative_value is not None and structured["resume"].get(field) != narrative_value:
                errors.append(
                    f"structured state resume {field} disagrees with the "
                    "narrative resume contract"
                )
    # Governed Units table grammar, exact: header row, separator
    # row, then unit rows, each with outer pipes and exactly
    # three cells, first cell "ID" or "ID title" with ID matching
    # [A-Za-z]+[0-9][A-Za-z0-9_-]*, second cell a governed unit
    # state, no duplicate ids. Any other pipe-bearing line in the
    # section refuses; nothing is silently ignored.
    narrative_units = {}
    unit_lines = [
        line for line in sections.get("Units", "").splitlines()
        if "|" in line
    ]
    for index, line in enumerate(unit_lines):
        stripped = line.strip()
        inner = stripped[1:-1] if (
            stripped.startswith("|") and stripped.endswith("|")
            and len(stripped) > 1
        ) else stripped
        cells = [cell.strip() for cell in inner.split("|")]
        if index == 0:
            if not (stripped.startswith("|") and stripped.endswith("|")
                    and len(cells) == 3 and cells[0] == "Unit"
                    and cells[1] == "State"):
                errors.append(
                    "Units table header must be the governed "
                    "'| Unit | State | ... |' row with outer pipes "
                    "and exactly three cells"
                )
            continue
        if index == 1:
            if not (stripped.startswith("|") and stripped.endswith("|")
                    and len(cells) == 3
                    and all(set(cell) <= {"-", ":"} and "-" in cell
                            for cell in cells)):
                errors.append(
                    "Units table separator must be the governed "
                    "three-cell separator row with outer pipes"
                )
            continue
        if not (stripped.startswith("|") and stripped.endswith("|")
                and len(cells) == 3):
            errors.append(
                f"narrative unit row {stripped[:80]!r} is outside "
                "the governed Units grammar: outer pipes and "
                "exactly three cells, every pipe-bearing line "
                "matches or refuses"
            )
            continue
        state = cells[1].lower().replace(" ", "-")
        unit_id = cells[0].split()[0] if cells[0].split() else ""
        if state not in STRUCTURED_UNIT_STATES or not re.fullmatch(
            r"[A-Za-z]+[0-9][A-Za-z0-9_-]*", unit_id
        ):
            errors.append(
                f"narrative unit row {stripped[:80]!r} is outside "
                "the governed form: first cell ID or ID title, "
                "second cell a governed unit state"
            )
            continue
        if unit_id in narrative_units:
            errors.append(
                f"narrative unit row {unit_id!r} is duplicated; "
                "governed unit rows carry each id exactly once"
            )
            continue
        narrative_units[unit_id] = state
    if isinstance(structured["units"], dict):
        if set(narrative_units) != set(structured["units"]):
            errors.append(
                f"structured state units {sorted(structured['units'])!r} "
                f"and narrative unit rows {sorted(narrative_units)!r} "
                "are not the same exhaustive set; narrative, "
                "structured state and register tell one version"
            )
        for key, value in structured["units"].items():
            if key in narrative_units and narrative_units[key] != value:
                errors.append(
                    f"structured state unit {key!r} is {value!r} but the "
                    f"narrative unit row says {narrative_units[key]!r}"
                )
    expected_section = sections.get("Expected returns", "")
    open_ids_match = re.search(r"Open ids:[ \t]*([^\n]*)", expected_section)
    if open_ids_match and isinstance(structured["open_returns"], list):
        raw_ids = open_ids_match.group(1).strip()
        narrative_open = (
            [] if raw_ids.lower() == "none"
            else [item.strip() for item in raw_ids.split(",") if item.strip()]
        )
        if structured["open_returns"] != narrative_open:
            errors.append(
                "structured state open_returns disagrees with the "
                "narrative expected-returns summary"
            )
    if returns_data is not None and isinstance(structured["open_returns"], list):
        register_open = [
            entry["id"]
            for entry in returns_data.get("entries", [])
            if isinstance(entry, dict)
            and entry.get("status") in OPEN_RETURN_STATUSES
            and isinstance(entry.get("id"), str)
        ]
        if structured["open_returns"] != register_open:
            errors.append(
                "structured state open_returns disagrees with the "
                "expected-returns register open entries"
            )


def validate_state(text, expect_commit=None, returns_data=None, now=None, returns_path=None, state_path=None, structured_data=None, structured_checked=False):
    raw_text = text
    text = _live_state_text(text)
    errors = []
    title_match = re.search(r"^# State:[ \t]*([^\n]*)", text, re.MULTILINE)
    if not title_match or not title_match.group(1).strip():
        errors.append("missing '# State: <name>' title")
    elif _is_placeholder_value(title_match.group(1)) or not _is_valid_id(
        title_match.group(1).strip()
    ):
        errors.append(
            "state title is a placeholder or outside the id grammar "
            f"{ID_PATTERN} with '..' refused")
    updated_match = re.search(r"^Updated:[ \t]*([^\n]*)", text, re.MULTILINE)
    if not updated_match or not updated_match.group(1).strip():
        errors.append("missing 'Updated:' line")
    elif _is_placeholder_value(updated_match.group(1)):
        errors.append("Updated line is a placeholder")
    if not re.search(r"^\*\*Run:\*\* (open|closed)\s*$", text, re.MULTILINE):
        errors.append("missing '**Run:** open' or '**Run:** closed' line")
    if not re.search(r"^\*\*Scope:\*\* .+", text, re.MULTILINE):
        errors.append("missing '**Scope:**' line")
    next_step = re.search(r"\*\*Next step:\*\*[ \t]*([^\n]*)", text)
    if not next_step or not next_step.group(1).strip(" ."):
        errors.append("next step missing or empty")
    elif _is_placeholder_value(next_step.group(1)):
        errors.append("next step is a placeholder")
    scope = re.search(r"^\*\*Scope:\*\*[ \t]*([^\n]*)", text, re.MULTILINE)
    if scope and _is_placeholder_value(scope.group(1)):
        errors.append("scope is a placeholder")
    for label, pattern in (
        ("title", r"^[ \t]*# State:"), ("Updated", r"^[ \t>|-]*\*{0,2}Updated\*{0,2}[ \t]*[:|]"),
        ("Run", r"^[ \t>|-]*\*{0,2}Run\*{0,2}[ \t]*[:|]"),
        ("Scope", r"^[ \t>|-]*\*{0,2}Scope\*{0,2}[ \t]*[:|]"),
        ("Next step", r"\*{0,2}Next step\*{0,2}[ \t]*[:|]"),
    ):
        if len(re.findall(pattern, text, re.MULTILINE)) > 1:
            errors.append(f"singleton state field duplicated: {label!r}")
    headings = [_canonical_heading(h) for h in re.findall(r"^[ ]{0,3}#{2,6}[ \t]+(.+?)\s*$", text, re.MULTILINE)]
    headings += [_canonical_heading(h) for h in re.findall(r"^([^\n#][^\n]*)\n-{3,}\s*$", text, re.MULTILINE) if _canonical_heading(h) in REQUIRED_SECTIONS]
    for heading in sorted(set(headings)):
        if headings.count(heading) > 1:
            errors.append(f"state section duplicated: {heading!r}")
    sections = _sections(text)
    for name in REQUIRED_SECTIONS:
        if name not in sections:
            errors.append(f"required section missing: '## {name}'")
        elif not sections[name].strip():
            errors.append(f"required section empty: '## {name}'")
    approvals = sections.get("Approvals", "")
    if len(re.findall(r"(?m)^- Given:", approvals)) > 1:
        errors.append("approvals Given duplicated")
    if len(re.findall(r"(?m)^- Still required:", approvals)) > 1:
        errors.append("approvals Still required duplicated")
    given = re.search(r"^- Given:[ \t]*([^\n]*)$", approvals, re.MULTILINE)
    if not given or (
        _is_placeholder_value(given.group(1))
        and given.group(1).strip().strip(".").lower() not in {"none", "none yet"}
    ):
        errors.append("approvals section does not record approvals given")
    still = re.search(r"^- Still required:[ \t]*([^\n]*)$", approvals, re.MULTILINE)
    if not still or (
        _is_placeholder_value(still.group(1))
        and still.group(1).strip().strip(".").lower() not in {"none", "none yet"}
    ):
        errors.append("approvals section does not record approvals still required")
    resume_section = sections.get("Resume contract", "")
    for label in ("Policy", "Approval scope", "Trigger", "Register", "Watchdog", "Claim"):
        variants = re.findall(r"(?im)^[ \t>|-]*[*_`]*<?b?>?" + label.replace(" ", r"[\s-]+") + r"[*_`]*<?/b?>?[ \t]*[:|]", resume_section)
        if len(variants) > 1:
            errors.append(f"resume contract field duplicated in canonical form: {label!r}")
    for section_name, labels in (("Resume contract", ("Policy", "Approval scope", "Trigger", "Register", "Watchdog", "Claim")), ("Expected returns", ("Open entries", "Open ids", "Register")), ("Approvals", ("Given", "Still required"))):
        section_text = sections.get(section_name, "")
        for label in labels:
            occurrences = re.findall(r"(?im)^[ \t>|-]*(?:\[[ xX]\][ \t]*)?#{0,6}[ \t]*[*_`]*" + label.replace(" ", r"[\s-]+") + r"[*_`]*[ \t]*[:|]", section_text)
            occurrences += re.findall(r"(?im)^" + label.replace(" ", r"[\s-]+") + r"\s*\n:[ \t]", section_text)
            if len(occurrences) > 1:
                errors.append(f"governed field duplicated in live text: {label!r}")
    resume_fields = {}
    if sections.get("Resume contract", "").strip():
        resume_fields = _validate_resume_contract(
            sections["Resume contract"], errors, now=now
        )
    if sections.get("Expected returns", "").strip():
        _validate_expected_returns_section(
            sections["Expected returns"], resume_fields, returns_data, errors
        )
    if returns_data is not None:
        title = re.search(r"^# State: (.+)$", text, re.MULTILINE)
        if title and returns_data.get("run_id") != title.group(1).strip():
            errors.append(
                "expected returns run_id disagrees with the state title"
            )
    if structured_data is not None:
        # Schema gates every use, even for direct callers: invalid
        # structured data stops here with plain errors and is never
        # summarised or cross-checked.
        schema_errors = structured_schema_errors(structured_data)
        if schema_errors:
            errors.extend(schema_errors)
        else:
            _validate_structured_against_narrative(
                raw_text, text, sections, resume_fields, structured_data,
                returns_data, errors,
            )
    elif state_path is not None and not structured_checked:
        errors.append(
            "structured state state.json beside the narrative state is "
            "mandatory and was not validated"
        )
    if returns_path is not None and resume_fields.get("Register"):
            if "/" in resume_fields["Register"] or "\\" in resume_fields["Register"] or Path(returns_path).name != resume_fields["Register"] or (state_path is not None and Path(returns_path).resolve().parent != Path(state_path).resolve().parent):
                errors.append(
                    "expected returns register pointer disagrees with "
                    "the register path given"
                )
    if returns_data is not None and now is not None:
        for entry in returns_data.get("entries", []):
            if not isinstance(entry, dict):
                continue
            expiry = _parse_datetime(entry.get("expiry_at"))
            if entry.get("status") == "expected" and expiry and now > expiry:
                errors.append(
                    f"expected return {entry.get('id')!r}: still expected "
                    "after expiry_at at validation time; reconcile it as "
                    "expired, received or cancelled"
                )
    # The watchdog inverse rule, the configuration of every stalled
    # return this contract exists to prevent: open returns with a
    # disarmed watchdog refuse, outside declared manual resumption.
    # Armed with nothing open refuses too, as does a watchdog expiry
    # before the first due check it exists to make.
    watchdog_parsed = parse_watchdog(resume_fields.get("Watchdog", ""))
    register_open = []
    if returns_data is not None:
        register_open = [
            entry for entry in returns_data.get("entries", [])
            if isinstance(entry, dict)
            and entry.get("status") in OPEN_RETURN_STATUSES
        ]
    expected_section = sections.get("Expected returns", "")
    open_match = re.search(r"Open entries:\s*(\d+)", expected_section)
    narrative_open = None
    if open_match:
        digits = open_match.group(1).lstrip("0") or "0"
        narrative_open = 10 ** 9 if len(digits) > 9 else int(digits)
    open_count = len(register_open) if returns_data is not None \
        else narrative_open
    if watchdog_parsed is not None and open_count:
        if watchdog_parsed["state"] == "disarmed" and \
                resume_fields.get("Policy") != "manual":
            errors.append(
                "open expected returns with the watchdog disarmed; "
                "arm and verify the watchdog before opening the work "
                "or waiting, or declare manual resumption"
            )
    if watchdog_parsed is not None \
            and watchdog_parsed["state"] == "armed":
        if re.search(r"^\*\*Run:\*\* closed", text, re.MULTILINE):
            errors.append("watchdog armed while the run is closed; arm only while a chain is open")
        if open_count == 0:
            errors.append("watchdog armed with no open expected returns; arm only while a chain is open")
        due_checks = [
            _parse_datetime(entry.get("check_at"))
            for entry in register_open
            if entry.get("status") == "expected"
        ]
        due_checks = [item for item in due_checks if item is not None]
        # One watchdog per run, identified by the run id: the
        # recorded id must be that run, on every surface that
        # carries a run id.
        run_ids = set()
        title = re.search(r"^# State: (.+)$", text, re.MULTILINE)
        if title:
            run_ids.add(title.group(1).strip())
        if returns_data is not None and isinstance(
                returns_data.get("run_id"), str):
            run_ids.add(returns_data["run_id"])
        if isinstance(structured_data, dict) and isinstance(
                structured_data.get("run_id"), str):
            run_ids.add(structured_data["run_id"])
        if run_ids and watchdog_parsed["id"] not in run_ids:
            errors.append(
                f"watchdog id {watchdog_parsed['id']!r} is not the "
                f"run id {sorted(run_ids)!r}; one watchdog per run, "
                "identified by the run id")
        # Coverage: expires must reach the farthest open expiry_at,
        # or the watchdog stops while a return is still open and
        # its final wake never happens. The one recorded exception
        # is the cron reserve: its single scheduled wake, landing
        # inside the armed window and no later than the first
        # deadline below, is the explicit renewal that re-arms
        # before coverage ends. A hook or a manual declaration
        # records no such renewal wake, so neither may expire
        # before the farthest open expiry_at.
        open_expiries = [
            _parse_datetime(entry.get("expiry_at"))
            for entry in register_open
        ]
        open_expiries = [item for item in open_expiries
                         if item is not None]
        # The first deadline a cron wake must meet: the earliest
        # expected check_at, or the expiry_at of a received,
        # claimed return whose claimed-unreconciled wake lands
        # there. A cron wake after either wakes too late.
        deadlines = list(due_checks) + [
            _parse_datetime(entry.get("expiry_at"))
            for entry in register_open
            if entry.get("status") == "received"
        ]
        deadlines = [item for item in deadlines if item is not None]
        renewal_recorded = False
        if watchdog_parsed["mode"] == "cron" and \
                watchdog_parsed["poll_seconds"] <= \
                WATCHDOG_MAX_POLL_SECONDS:
            wake_at = watchdog_parsed["armed_at"] + timedelta(
                seconds=watchdog_parsed["poll_seconds"])
            if deadlines and wake_at > min(deadlines):
                errors.append(
                    "cron watchdog wake lands after the first open "
                    "check_at or claimed expiry_at it exists to "
                    "make; arm the single scheduled wake at or "
                    "before that deadline, or a renewal wake "
                    "before it")
            if wake_at > watchdog_parsed["expires"]:
                errors.append(
                    "cron watchdog wake lands after the watchdog "
                    "expires; the scheduled wake must fall inside "
                    "the armed window")
            renewal_recorded = (
                wake_at <= watchdog_parsed["expires"]
                and (not deadlines or wake_at <= min(deadlines)))
        if due_checks and \
                watchdog_parsed["expires"] < min(due_checks) and \
                not renewal_recorded:
            errors.append(
                "watchdog expiry is before the first check_at it "
                "exists to make; extend the armed time or the check "
                "never happens"
            )
        if open_expiries and \
                watchdog_parsed["expires"] < max(open_expiries) and \
                not renewal_recorded:
            errors.append(
                "watchdog expiry is before the farthest open "
                "expiry_at; expires must cover every open return, "
                "or a cron renewal wake inside the armed window "
                "must be recorded before coverage ends")
    units = sections.get("Units", "")
    rows = 0
    seen_units = set()
    for line in units.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells and cells[0].lower() == "unit":
            continue
        if cells and all(set(cell) <= {"-", " ", ":"} for cell in cells):
            continue
        rows += 1
        if cells and not cells[0]:
            errors.append("unit row has an empty unit name")
        elif cells and re.sub(r"[*_`]", "", cells[0]).lower() in seen_units:
            errors.append(f"unit {cells[0]!r}: duplicated unit row")
        elif cells:
            seen_units.add(re.sub(r"[*_`]", "", cells[0]).lower())
        if len(cells) < 3:
            errors.append(
                f"unit row malformed, three cells required: {line.strip()!r}"
            )
            continue
        state = cells[1].lower()
        if state not in UNIT_STATES:
            errors.append(f"unit {cells[0]!r}: unknown state {cells[1]!r}")
        elif state == "done" and (
            not re.search(r"[A-Za-z0-9]", cells[2])
            or _is_empty_value(cells[2])
            or (len(cells[2].split()) <= 4 and _is_placeholder_value(cells[2]))
            or (
                len(cells[2].split()) <= 4
                and bool(re.search(r"\b(?:TODO|TBD|FIXME)\b", cells[2], re.IGNORECASE))
            )
        ):
            errors.append(
                f"unit {cells[0]!r}: marked done without a check result"
            )
    if "Units" in sections and rows == 0:
        errors.append("units section has no unit rows")
    if expect_commit:
        verified = re.search(
            r"\*\*Last verified commit:\*\*([^\n·]*)", text
        )
        if not verified or expect_commit not in verified.group(1):
            errors.append(
                f"last verified commit does not name expected commit "
                f"{expect_commit!r}; the state may be stale"
            )
    return errors


def validate_ledger(text):
    errors = []
    lines = 0
    for number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        lines += 1
        match = LEDGER_LINE_RE.match(stripped)
        if not match:
            errors.append(f"ledger line {number}: malformed: {stripped!r}")
        elif match.group(2) not in LEDGER_EVENTS:
            errors.append(
                f"ledger line {number}: unknown event {match.group(2)!r}"
            )
        else:
            try:
                datetime.strptime(match.group(1), "%Y-%m-%d %H:%M")
            except ValueError:
                errors.append(
                    f"ledger line {number}: impossible date "
                    f"{match.group(1)!r}"
                )
    if lines == 0:
        errors.append("ledger has no event lines")
    return errors


def parse_expected_returns(text, now=None):
    """Parse and validate the structured expected-returns register."""
    data, errors = _strict_json_loads(text, "expected returns register")
    if errors:
        return None, errors
    if not isinstance(data, dict):
        return None, ["expected returns register must be a JSON object"]
    expected_top = {"schema_version", "run_id", "updated_at", "entries"}
    if set(data) != expected_top:
        errors.append(
            "expected returns register fields must be exactly "
            "schema_version, run_id, updated_at and entries"
        )
    version = data.get("schema_version")
    if type(version) is not int or version not in (1, 2):
        errors.append("expected returns schema_version must be 1 or 2")
    if version == 2 and _timing() is None:
        # A schema 2 register is a watchdog register: without the
        # detector sibling its check_at values cannot be recomputed
        # from the one coded formula, expected entry or not, so the
        # two scripts travel together and absence refuses in plain
        # words instead of validating a narrower claim.
        errors.append(
            "detect_watchdog.py missing beside the validator; a "
            "schema_version 2 register needs its detector sibling, "
            "the two scripts travel together"
        )
    if not _is_valid_id(data.get("run_id")) or _is_placeholder_value(data.get("run_id")):
        errors.append(
            "expected returns run_id is empty, a placeholder or "
            f"outside the id grammar {ID_PATTERN} with '..' refused")
    updated = _parse_datetime(data.get("updated_at"))
    if updated is None:
        errors.append(
            "expected returns updated_at is not an ISO datetime with timezone"
        )
    entries = data.get("entries")
    if not isinstance(entries, list):
        errors.append("expected returns entries must be a list")
        # Schema gate: invalid register data is None, never used
        # by later checks.
        return None, errors
    seen_ids = set()
    seen_keys = set()
    for index, entry in enumerate(entries):
        label = f"expected return entry {index + 1}"
        if not isinstance(entry, dict):
            errors.append(f"{label}: must be an object")
            continue
        expected_fields = RETURN_FIELDS_V1 if version == 1 else RETURN_FIELDS
        if set(entry) != expected_fields:
            errors.append(
                f"{label}: fields must be exactly "
                f"{sorted(expected_fields)!r}"
            )
            continue
        if version == 1 and entry.get("status") in OPEN_RETURN_STATUSES:
            errors.append(
                f"{label}: schema_version 1 with an open return; "
                "migrate the register to schema_version 2 so the "
                "watchdog can watch it"
            )
        entry_id = entry["id"]
        if not _is_valid_id(entry_id) or _is_placeholder_value(entry_id):
            errors.append(
                f"{label}: id is empty, a placeholder or outside "
                f"the id grammar {ID_PATTERN} with '..' refused; "
                "an id names files inside returns/ and cannot "
                "escape it")
        elif entry_id in seen_ids:
            errors.append(f"{label}: duplicate id {entry_id!r}")
        else:
            seen_ids.add(entry_id)
            label = f"expected return {entry_id!r}"
        key = entry["idempotency_key"]
        if not isinstance(key, str) or _is_placeholder_value(key) or re.search(r"\s", key or ""):
            errors.append(f"{label}: idempotency_key is empty, a placeholder or contains whitespace")
        elif key in seen_keys:
            errors.append(f"{label}: duplicate idempotency_key {key!r}")
        else:
            seen_keys.add(key)
        if entry["kind"] not in RETURN_KINDS:
            errors.append(f"{label}: unknown kind {entry['kind']!r}")
        if entry["status"] not in RETURN_STATUSES:
            errors.append(f"{label}: unknown status {entry['status']!r}")
        for field in ("origin", "return_to", "next_action_on_expiry"):
            if not isinstance(entry[field], str) or _is_placeholder_value(entry[field]):
                errors.append(f"{label}: {field} is empty or a placeholder")
        created = _parse_datetime(entry["created_at"])
        expected = _parse_datetime(entry["expected_by"])
        expiry = _parse_datetime(entry["expiry_at"])
        checked = _parse_datetime(entry["last_checked_at"])
        for field, parsed in (
            ("created_at", created),
            ("expected_by", expected),
            ("expiry_at", expiry),
            ("last_checked_at", checked),
        ):
            if parsed is None:
                errors.append(
                    f"{label}: {field} is not an ISO datetime with timezone"
                )
        if created and expected and expected < created:
            errors.append(f"{label}: expected_by is before created_at")
        if created and expected and expiry:
            if expiry < expected:
                errors.append(f"{label}: expiry_at is before expected_by")
            if expiry < created:
                errors.append(f"{label}: expiry_at is before created_at")
        if created and checked and checked < created:
            errors.append(f"{label}: last_checked_at is before created_at")
        if updated and created and updated < created:
            errors.append(f"{label}: register updated_at is before created_at")
        if updated and checked and updated < checked:
            errors.append(f"{label}: register updated_at is before last_checked_at")
        if entry["status"] == "expected" and updated and expiry and updated > expiry:
            errors.append(
                f"{label}: still expected after expiry_at; reconcile it "
                "as expired, received or cancelled"
            )
        if entry["status"] == "expected" and checked and expiry and checked > expiry:
            errors.append(
                f"{label}: checked after expiry_at but still expected"
            )
        if now is not None:
            for field, parsed in (
                ("created_at", created), ("last_checked_at", checked),
            ):
                if parsed and parsed > now + timedelta(days=1):
                    errors.append(f"{label}: {field} is in the future")
            if updated and updated > now + timedelta(days=1):
                errors.append(f"{label}: register updated_at is in the future")
            if entry["status"] == "expected" and expiry and now > expiry:
                errors.append(
                    f"{label}: still expected after expiry_at at "
                    "validation time; reconcile it as expired, received "
                    "or cancelled"
                )
        if entry["status"] == "expired" and updated and expiry and updated < expiry:
            errors.append(
                f"{label}: marked expired before expiry_at was reached"
            )
        received = entry["received_at"]
        evidence = entry["evidence"]
        status = entry["status"]
        if status in ("received", "reconciled"):
            if _parse_datetime(received) is None:
                errors.append(
                    f"{label}: {status} return needs received_at with timezone"
                )
            if not isinstance(evidence, str) or _is_placeholder_value(evidence):
                errors.append(f"{label}: {status} return needs evidence")
            received_at = _parse_datetime(received)
            if created and received_at and received_at < created:
                errors.append(f"{label}: received_at is before created_at")
            if updated and received_at and updated < received_at:
                errors.append(f"{label}: register updated_at is before received_at")
            if now is not None and received_at and received_at > now + timedelta(days=1):
                errors.append(f"{label}: received_at is in the future")
            if checked and received_at and checked < received_at:
                errors.append(f"{label}: last_checked_at is before received_at")
        elif status == "expected":
            if received is not None or evidence is not None:
                errors.append(
                    f"{label}: expected return must not carry received_at "
                    "or evidence yet"
                )
        elif status in ("expired", "cancelled"):
            if received is not None:
                errors.append(
                    f"{label}: {status} return must not carry received_at"
                )
            if evidence is not None and (
                not isinstance(evidence, str) or _is_placeholder_value(evidence)
            ):
                errors.append(f"{label}: evidence must be text or null")
        if version == 2:
            check_at = _parse_datetime(entry["check_at"]) \
                if entry["check_at"] is not None else None
            if entry["check_at"] is not None and check_at is None:
                errors.append(
                    f"{label}: check_at is not an ISO datetime with timezone"
                )
            attempts = entry["attempts"]
            timing_cap = _timing()
            attempts_cap = getattr(timing_cap, "MAX_ATTEMPTS",
                                   MAX_ATTEMPTS)
            if type(attempts) is not int or \
                    not 0 <= attempts <= attempts_cap:
                errors.append(
                    f"{label}: attempts must be an integer between "
                    f"0 and {attempts_cap}")
                attempts = None
            evidence_path = entry["evidence_path"]
            canonical_path = f"returns/{entry_id}.md" \
                if isinstance(entry_id, str) else None
            if entry["kind"] in EVIDENCE_FILE_KINDS:
                if evidence_path != canonical_path:
                    errors.append(
                        f"{label}: evidence_path must be "
                        f"{canonical_path!r}, where the worker writes "
                        "evidence before its return message"
                    )
            elif evidence_path is not None and evidence_path != canonical_path:
                errors.append(
                    f"{label}: evidence_path must be null or "
                    f"{canonical_path!r}"
                )
            if status == "expected":
                if check_at is None:
                    errors.append(
                        f"{label}: expected return needs check_at, the "
                        "due check the watchdog wakes on"
                    )
                elif created and expected and expiry and attempts is not None:
                    timing = _timing()
                    if timing is None:
                        errors.append(
                            f"{label}: detect_watchdog.py missing beside "
                            "the validator; check_at cannot be recomputed"
                        )
                    else:
                        formula = (
                            timing.first_check_at(created, expected, expiry)
                            if attempts == 0 else
                            timing.next_check_at(checked, attempts, expiry)
                            if checked else None
                        )
                        if formula is not None and check_at != formula:
                            errors.append(
                                f"{label}: check_at {entry['check_at']!r} "
                                "is not the formula value for its "
                                "attempts; grace and rearm intervals "
                                "are coded, not chosen per return"
                            )
                if attempts and checked and expected and checked < expected:
                    errors.append(
                        f"{label}: attempts counts due checks, so "
                        "last_checked_at cannot precede expected_by"
                    )
                if attempts and checked and created and expected \
                        and expiry:
                    # attempts increments only at a due check, so
                    # last_checked_at cannot precede the formula
                    # check that produced this attempt count: the
                    # first check, then each rearm interval, every
                    # step capped at expiry_at. An early look is
                    # not a due check and does not increment.
                    timing = _timing()
                    if timing is not None:
                        earliest = timing.first_check_at(
                            created, expected, expiry)
                        for made in range(1, attempts):
                            if earliest >= expiry:
                                break  # capped: stays at expiry
                            earliest = timing.next_check_at(
                                earliest, made, expiry)
                        if checked < earliest:
                            errors.append(
                                f"{label}: attempts counts due "
                                "checks, so last_checked_at cannot "
                                "precede the formula check for its "
                                "attempt count")
            elif check_at is not None and expected and expiry and not (
                    expected <= check_at <= expiry):
                errors.append(
                    f"{label}: check_at is outside expected_by..expiry_at"
                )
            claim = entry["claim"]
            if status in ("received", "reconciled"):
                if not isinstance(claim, dict) or \
                        set(claim) != RETURN_CLAIM_FIELDS:
                    errors.append(
                        f"{label}: {status} return needs the claim "
                        "reflected from its claim file, exactly by, "
                        "claimed_at and idempotency_key"
                    )
                else:
                    if not isinstance(claim["by"], str) or \
                            _is_placeholder_value(claim["by"]):
                        errors.append(f"{label}: claim by is empty or a placeholder")
                    claimed_at = _parse_datetime(claim["claimed_at"])
                    if claimed_at is None:
                        errors.append(
                            f"{label}: claim claimed_at is not an ISO "
                            "datetime with timezone"
                        )
                    else:
                        if created and claimed_at < created:
                            errors.append(
                                f"{label}: claim claimed_at is before created_at"
                            )
                        if updated and updated < claimed_at:
                            errors.append(
                                f"{label}: register updated_at is before "
                                "claim claimed_at"
                            )
                        if now is not None and claimed_at > now + timedelta(days=1):
                            errors.append(f"{label}: claim claimed_at is in the future")
                    if claim["idempotency_key"] != entry["idempotency_key"]:
                        errors.append(
                            f"{label}: claim idempotency_key disagrees "
                            "with the entry idempotency_key"
                        )
                received_at = _parse_datetime(received)
                if received_at and expiry and received_at > expiry and not (
                        isinstance(evidence, str)
                        and re.search(r"\blate\b", evidence, re.IGNORECASE)):
                    errors.append(
                        f"{label}: received after expiry_at is a late "
                        "return and the register evidence field must "
                        "declare it late, with the word late"
                    )
            elif claim is not None:
                errors.append(
                    f"{label}: claim is reflected only from received "
                    "onward; an unreceived return is unclaimed"
                )
    # Schema gates use of the register too: invalid data is None.
    return (None, errors) if errors else (data, [])


def validate_expected_returns(text, now=None):
    return parse_expected_returns(text, now=now)[1]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("state", help="state file to validate")
    parser.add_argument("--ledger", help="ledger file to validate too")
    parser.add_argument(
        "--returns",
        help="redundant: the expected-returns.json register beside the "
        "state is imposed with no flag; when given, this must name "
        "that same beside file",
    )
    parser.add_argument(
        "--expect-commit",
        help="commit the state must name, as a freshness check",
    )
    parser.add_argument(
        "--max-age-hours",
        type=float,
        help="fail when the state file is older than this many hours",
    )
    args = parser.parse_args(argv)
    errors = []
    state_path = Path(args.state)
    if not state_path.is_file():
        print(f"error: state file not found: {args.state}")
        return 1
    import math
    if args.max_age_hours is not None and (not math.isfinite(args.max_age_hours) or args.max_age_hours < 0):
        parser.error("--max-age-hours must not be negative")
    try:
        state_text = state_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        print(f"error: state file is not valid UTF-8: {args.state}")
        return 1
    except OSError as exc:
        print(f"error: state file cannot be read: {exc.strerror or exc}")
        return 1
    # Structured state and register beside the narrative state are
    # mandatory, imposed with no flag: deleting either, or pointing
    # --returns elsewhere, refuses with a plain message.
    structured_path = state_path.with_name(STRUCTURED_FILENAME)
    register_path = state_path.with_name(REGISTER_FILENAME)
    if args.returns and Path(args.returns).resolve() != register_path.resolve():
        errors.append(
            "expected returns register must be expected-returns.json "
            "beside the narrative state; --returns cannot point elsewhere"
        )
    structured_data = None
    if not structured_path.is_file():
        errors.append(
            "structured state state.json missing beside narrative "
            "state; it is mandatory, not optional"
        )
    else:
        try:
            structured_text = structured_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append("structured state state.json is not valid UTF-8")
        except OSError as exc:
            errors.append(f"structured state state.json cannot be read: {exc.strerror or exc}")
        else:
            structured_data, structured_errors = parse_structured_state(
                structured_text
            )
            errors.extend(structured_errors)
    returns_data = None
    if not register_path.is_file():
        errors.append(
            "expected returns register expected-returns.json missing "
            "beside narrative state; it is mandatory, not optional"
        )
    else:
        try:
            returns_text = register_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(
                "expected returns register is not valid UTF-8: "
                "expected-returns.json"
            )
        except OSError as exc:
            errors.append(f"expected returns register cannot be read: {exc.strerror or exc}")
        else:
            returns_data, returns_errors = parse_expected_returns(
                returns_text, now=datetime.now(timezone.utc)
            )
            errors.extend(returns_errors)
    errors.extend(
        validate_state(
            state_text,
            expect_commit=args.expect_commit,
            returns_data=returns_data,
            now=datetime.now(timezone.utc),
            returns_path=str(register_path), state_path=args.state,
            structured_data=structured_data, structured_checked=True,
        )
    )
    if args.max_age_hours is not None:
        age_hours = (time.time() - state_path.stat().st_mtime) / 3600
        if age_hours > args.max_age_hours:
            errors.append(
                f"state file is {age_hours:.1f} hours old, "
                f"over the {args.max_age_hours} hour limit"
            )
    if args.ledger:
        ledger_path = Path(args.ledger)
        if not ledger_path.is_file():
            errors.append(f"ledger file not found: {args.ledger}")
        else:
            try:
                ledger_text = ledger_path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                errors.append(f"ledger file is not valid UTF-8: {args.ledger}")
            else:
                errors.extend(validate_ledger(ledger_text))
    if errors:
        for error in errors:
            print(f"error: {error}")
        return 1
    valid = ["state valid", "structured state valid", "expected returns valid"]
    if args.ledger:
        valid.append("ledger valid")
    print("; ".join(valid))
    return 0


if __name__ == "__main__":
    sys.exit(main())
