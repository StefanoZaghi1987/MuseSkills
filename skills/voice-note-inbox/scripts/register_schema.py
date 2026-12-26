#!/usr/bin/env python3
"""Register schema for the voice-note inbox: versions, validation, migration.

Schema history (the register is a JSON object with a ``notes`` list):

- ``0``: the pre-release localised schema, declared as the Italian legacy
  localisation. No ``schema_version`` field; Italian status and urgency
  values, ``questions[]`` instead of points, and flat ``reply_short`` /
  ``reply_full`` draft fields. A register localised differently is not
  guessed: supply a validated mapping file (see ``validate_mapping``) or
  migration aborts safely on the unknown values.
- ``1``: the first released schema. No ``schema_version`` field (or an
  explicit ``1``); English status and urgency values, ``points[]`` and
  ``reply_drafts{}``.
- ``2``: the current schema. An explicit ``schema_version: 2``, points as
  objects with stable ids, exactly three segmented reply variants
  (``warm``, ``direct``, ``formal``) validated against those points, an
  optional ``audio_ref`` linking the stored audio, and a declared
  ``drafts_state`` (``segmented``, ``flat_legacy`` or ``none``). Cards
  migrated with flat drafts stay legitimate as ``flat_legacy`` until the
  draft is next generated; new cards must carry the three variants.

Privacy rule for every error and report in this module: counts and value
kinds only. A raw status, sender, draft text or field value never appears
in an exception message, so migration and validation output is safe to
paste anywhere. Unknown values are counted in an ``unknown`` bucket.

Migration is a pure transformation here; ``migrate_register.py`` owns the
file handling (verified backup, counts-only output, atomic replacement).
Unknown statuses, urgencies or schema versions abort: a register is never
merged across schemas and never guessed into shape. The one declared
assumption is a schema-0 card with no status, read as waiting for a reply
(the legacy schema's only waiting state) and counted in the report; a
missing status in schema 1 or 2 aborts.
"""

import copy
import json
import math
import os
import time
from collections import Counter
from contextlib import contextmanager

CURRENT_SCHEMA_VERSION = 2
KNOWN_PREVIOUS_VERSIONS = (0, 1)
STATUSES = {"processing", "sender_to_confirm", "to_reply", "replied",
            "archived", "failed"}
URGENCIES = {"high", "medium", "low"}
# Exactly three declared styles for every new card, warm first.
STYLES = ("warm", "direct", "formal")
DRAFTS_STATES = {"segmented", "flat_legacy", "none"}
# Address levels beyond a formal/informal binary: some languages mark an
# honorific level above formal, and ``custom`` carries the user's own
# declared form (for example a named pronoun set or title pattern).
ADDRESS_FORMS = ("informal", "formal", "honorific", "auto", "custom")
LEGACY_STATUS_MAP = {"da_rispondere": "to_reply", "risposto": "replied",
                     "archiviato": "archived"}
LEGACY_URGENCY_MAP = {"alta": "high", "media": "medium", "bassa": "low"}
LEGACY_FIELDS = ("questions", "reply_short", "reply_full")
# Provisional-sender labels written by the localised and released schemas.
PROVISIONAL_SENDERS = {"Mittente da confermare", "sender to confirm"}
KNOWN_CARD_FIELDS = {
    "id", "sender", "received_at", "channel", "voice_notes", "duration_s",
    "summary", "themes", "points", "urgency", "urgency_reason", "uncertain",
    "reply_drafts", "reply_variants", "drafts_state", "transcript",
    "status", "audio_ref", "error", "attempts",
}
KNOWN_TOP_LEVEL_FIELDS = {"schema_version", "notes"}
PENDING_TYPES = {"regenerate_draft", "clean_dictation",
                 "transcribe_recorded_reply", "process_note", "process_now"}
PENDING_STATUSES = {"pending", "failed"}


class SchemaError(ValueError):
    """The register or card does not match a known schema.

    ``kind`` is a stable machine-readable defect class; the message names
    the field and the value's type or count, never the raw value.
    """

    def __init__(self, message, kind="schema_error"):
        super().__init__(message)
        self.kind = kind


def _check_finite(value):
    if isinstance(value, float) and not math.isfinite(value):
        raise SchemaError("non-finite numbers are not allowed",
                          kind="non_finite_number")
    if isinstance(value, dict):
        for item in value.values():
            _check_finite(item)
    elif isinstance(value, list):
        for item in value:
            _check_finite(item)


def parse_json_strict(text):
    """Parse JSON rejecting duplicate keys and NaN/Infinity constants."""
    if isinstance(text, bytes):
        text = text.decode("utf-8")

    def reject_constant(_name):
        raise SchemaError("non-finite JSON constants are not allowed",
                          kind="non_finite_number")

    def unique_object(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise SchemaError("duplicate JSON object keys are not allowed",
                                  kind="duplicate_key")
            obj[key] = value
        return obj

    data = json.loads(text, object_pairs_hook=unique_object,
                      parse_constant=reject_constant)
    _check_finite(data)
    return data


def dumps_strict(obj, **kwargs):
    """Serialise JSON refusing NaN/Infinity instead of writing them."""
    return json.dumps(obj, allow_nan=False, **kwargs)


def default_mapping():
    """The declared schema-0 localisation: Italian legacy values."""
    return {
        "status_map": dict(LEGACY_STATUS_MAP),
        "urgency_map": dict(LEGACY_URGENCY_MAP),
        "provisional_senders": set(PROVISIONAL_SENDERS),
        "fields": {name: name for name in LEGACY_FIELDS},
    }


def validate_mapping(mapping):
    """Validate a user-supplied legacy localisation mapping.

    Shape: ``{"status_map": {legacy: current}, "urgency_map": {...},
    "provisional_senders": [...], "fields": {"questions": "<name>",
    "reply_short": "<name>", "reply_full": "<name>"}}``. A supplied
    mapping replaces the Italian defaults entirely; omitted maps are
    empty, omitted field names keep the declared legacy names. Targets
    must be current-schema values, so a mapping can never invent a state.
    """
    if mapping is None:
        return default_mapping()
    if not isinstance(mapping, dict):
        raise SchemaError("legacy mapping must be a JSON object",
                          kind="invalid_mapping")
    unknown = set(mapping) - {"status_map", "urgency_map",
                              "provisional_senders", "fields"}
    if unknown:
        raise SchemaError(
            f"legacy mapping carries {len(unknown)} unknown field(s)",
            kind="invalid_mapping")
    result = {"status_map": {}, "urgency_map": {},
              "provisional_senders": set(),
              "fields": {name: name for name in LEGACY_FIELDS}}
    for key, allowed in (("status_map", STATUSES), ("urgency_map", URGENCIES)):
        raw = mapping.get(key, {})
        if not isinstance(raw, dict) or not all(
                isinstance(k, str) and k and v in allowed
                for k, v in raw.items()):
            raise SchemaError(
                f"legacy mapping {key} must map legacy names to current "
                "values", kind="invalid_mapping")
        result[key] = dict(raw)
    provisional = mapping.get("provisional_senders", [])
    if not isinstance(provisional, list) or not all(
            isinstance(item, str) and item for item in provisional):
        raise SchemaError("legacy mapping provisional_senders must be a "
                          "list of names", kind="invalid_mapping")
    result["provisional_senders"] = set(provisional) | {"sender to confirm"}
    fields = mapping.get("fields", {})
    if not isinstance(fields, dict) or not set(fields) <= set(LEGACY_FIELDS) \
            or not all(isinstance(v, str) and v for v in fields.values()) \
            or len(set(fields.values())) != len(fields) \
            or set(fields.values()) & (KNOWN_CARD_FIELDS - set(LEGACY_FIELDS)):
        raise SchemaError("legacy mapping fields must rename the declared "
                          "legacy fields to distinct names",
                          kind="invalid_mapping")
    result["fields"].update(fields)
    return result


def detect_schema(data, mapping=None):
    """Return the schema version of a parsed register, or raise."""
    mapping = validate_mapping(mapping) if not _is_validated(mapping) \
        else mapping
    if not isinstance(data, dict) or not isinstance(data.get("notes"), list):
        raise SchemaError("register is corrupt: expected an object with a "
                          "notes list", kind="corrupt_register")
    for note in data["notes"]:
        if not isinstance(note, dict):
            raise SchemaError("register is corrupt: a card is not an object",
                              kind="corrupt_register")
    version = data.get("schema_version")
    if version is not None:
        if isinstance(version, bool) or not isinstance(version, int) \
                or version not in KNOWN_PREVIOUS_VERSIONS + (
                        CURRENT_SCHEMA_VERSION,):
            raise SchemaError(
                "unknown schema_version "
                f"(type {type(version).__name__})",
                kind="unknown_schema_version")
        return version
    legacy_fields = set(mapping["fields"].values())
    for note in data["notes"]:
        status, urgency = note.get("status"), note.get("urgency")
        if (isinstance(status, str) and status in mapping["status_map"]
                or isinstance(urgency, str)
                and urgency in mapping["urgency_map"]
                or any(field in note for field in legacy_fields)):
            return 0
    return 1


def _is_validated(mapping):
    return isinstance(mapping, dict) \
        and isinstance(mapping.get("provisional_senders"), set)


def counts(notes, mapping=None):
    """Counts only, unknown values bucketed: never a raw unknown value."""
    mapping = validate_mapping(mapping) if not _is_validated(mapping) \
        else mapping
    known_statuses = STATUSES | set(mapping["status_map"])
    known_urgencies = URGENCIES | set(mapping["urgency_map"])

    def bucket(value, known):
        if value is None:
            return "unspecified"
        if isinstance(value, str) and value in known:
            return value
        return "unknown"

    return {
        "cards": len(notes),
        "by_status": dict(sorted(Counter(
            bucket(n.get("status"), known_statuses) for n in notes).items())),
        "by_urgency": dict(sorted(Counter(
            bucket(n.get("urgency"), known_urgencies)
            for n in notes).items())),
    }


def normalise_points(points=None, questions=None, report=None):
    """Points as objects with stable ids, from either schema's shape.

    Strings (schema 1 points, schema 0 questions) become
    ``{"id": "p<n>", "text": ..., "included": true}``; objects keep their
    id, included flag and any extra keys, which are preserved and counted
    in ``report``. Duplicate texts are preserved as separate points with
    unique ids: migration never silently drops a point.
    """
    merged = []
    seen_texts = set()
    used_ids = set()
    for raw in list(points or []) + list(questions or []):
        if isinstance(raw, str):
            point = {"text": raw, "included": True}
        elif isinstance(raw, dict):
            point = dict(raw)
        else:
            raise SchemaError("each point must be a string or an object",
                              kind="invalid_point")
        text = point.get("text")
        if not isinstance(text, str) or not text.strip():
            raise SchemaError("each point needs a non-empty text",
                              kind="invalid_point")
        if text in seen_texts and report is not None:
            report["duplicate_points_preserved"] = \
                report.get("duplicate_points_preserved", 0) + 1
        included = point.get("included", True)
        if not isinstance(included, bool):
            raise SchemaError("point included flag must be true or false",
                              kind="invalid_point")
        point_id = point.get("id")
        if point_id is not None and (not isinstance(point_id, str)
                                     or not point_id):
            raise SchemaError("point id must be a non-empty string",
                              kind="invalid_point")
        if point_id is None:
            number = len(merged) + 1
            while f"p{number}" in used_ids:
                number += 1
            point_id = f"p{number}"
        if point_id in used_ids:
            raise SchemaError("duplicate point id in one card",
                              kind="duplicate_point_id")
        seen_texts.add(text)
        used_ids.add(point_id)
        extra = {k: v for k, v in point.items()
                 if k not in ("id", "text", "included")}
        if extra and report is not None:
            report["preserved_extra_point_keys"] = \
                report.get("preserved_extra_point_keys", 0) + len(extra)
        merged.append({"id": point_id, "text": text, "included": included,
                       **copy.deepcopy(extra)})
    return merged


def _validate_stored_points(points):
    """Current-schema stored points: id, text and included are mandatory.

    No normalisation is invented here: what is stored is what the Space
    composer reads, so a missing id or flag is a defect, not a default.
    Extra keys are preserved data and allowed.
    """
    if not isinstance(points, list):
        raise SchemaError("points must be a list", kind="invalid_point")
    ids = set()
    for point in points:
        if not isinstance(point, dict):
            raise SchemaError("register points must be objects in the "
                              "current schema", kind="invalid_point")
        if not isinstance(point.get("id"), str) or not point["id"]:
            raise SchemaError("each stored point needs a non-empty string id",
                              kind="invalid_point")
        if point["id"] in ids:
            raise SchemaError("duplicate point id in one card",
                              kind="duplicate_point_id")
        ids.add(point["id"])
        if not isinstance(point.get("text"), str) \
                or not point["text"].strip():
            raise SchemaError("each stored point needs a non-empty text",
                              kind="invalid_point")
        if not isinstance(point.get("included"), bool):
            raise SchemaError("each stored point needs an included flag "
                              "that is true or false", kind="invalid_point")
    return points


def validate_reply_variants(variants, points):
    """Exactly three segmented reply variants, checked against the points.

    The styles are exactly ``warm``, ``direct`` and ``formal``. A variant
    is ``{"style": ..., "segments": [...]}`` with no extra keys; segments
    are one opening, one segment per included point (each point exactly
    once, excluded points absent), and one closing, with no extra keys.
    This is the rule the Space composer relies on when a point is
    excluded: the draft is rebuilt from segments, so coverage must be
    exact, never approximate.
    """
    if not isinstance(variants, list) or len(variants) != len(STYLES):
        raise SchemaError(
            f"reply_variants must carry exactly {len(STYLES)} variants "
            f"({', '.join(STYLES)})", kind="invalid_variants")
    included_ids = [p["id"] for p in points if p.get("included", True)]
    styles = set()
    for variant in variants:
        if not isinstance(variant, dict) \
                or set(variant) != {"style", "segments"}:
            raise SchemaError("each reply variant is an object with exactly "
                              "style and segments", kind="invalid_variants")
        style = variant["style"]
        if style not in STYLES:
            raise SchemaError("reply variant style must be one of the three "
                              "declared styles", kind="invalid_variants")
        if style in styles:
            raise SchemaError("duplicate reply variant style",
                              kind="invalid_variants")
        styles.add(style)
        segments = variant["segments"]
        if not isinstance(segments, list) or len(segments) < 2:
            raise SchemaError("variant segments must list opening to closing",
                              kind="invalid_variants")
        kinds, point_ids = [], []
        for segment in segments:
            if not isinstance(segment, dict) \
                    or not set(segment) <= {"kind", "point_id", "text"} \
                    or not {"kind", "text"} <= set(segment):
                raise SchemaError("each segment carries kind, text and, on "
                                  "point segments, point_id only",
                                  kind="invalid_variants")
            kind = segment["kind"]
            if kind not in ("opening", "point", "closing"):
                raise SchemaError("unknown segment kind",
                                  kind="invalid_variants")
            text = segment["text"]
            if not isinstance(text, str) or not text.strip():
                raise SchemaError("segment text must be non-empty",
                                  kind="invalid_variants")
            kinds.append(kind)
            if kind == "point":
                point_id = segment.get("point_id")
                if not isinstance(point_id, str) or not point_id:
                    raise SchemaError("point segment needs a point_id",
                                      kind="invalid_variants")
                point_ids.append(point_id)
            elif "point_id" in segment:
                raise SchemaError("opening and closing segments carry no "
                                  "point_id", kind="invalid_variants")
        if kinds[0] != "opening" or kinds[-1] != "closing" \
                or kinds.count("opening") != 1 \
                or kinds.count("closing") != 1 \
                or any(kind != "point" for kind in kinds[1:-1]):
            raise SchemaError("segments are opening, point segments, closing",
                              kind="invalid_variants")
        if sorted(point_ids) != sorted(included_ids):
            raise SchemaError(
                "point segments must cover each included point exactly "
                "once and no excluded point", kind="invalid_variants")
    if styles != set(STYLES):
        raise SchemaError("reply variants must be exactly the three "
                          "declared styles", kind="invalid_variants")
    return variants


def validate_card(card, require_variants=False):
    """Validate one card in the current schema; returns it normalised.

    Point strings are accepted as input and normalised to objects here;
    a stored register is stricter (see ``validate_current``).
    ``require_variants`` is the new-card rule: exactly three segmented
    variants. Without it, a card may carry declared flat legacy drafts
    (``drafts_state: flat_legacy``) or no drafts yet.
    """
    if not isinstance(card, dict):
        raise SchemaError("card must be a JSON object", kind="invalid_card")
    _check_finite(card)
    for field in LEGACY_FIELDS:
        if field in card:
            raise SchemaError(
                f"card carries previous-schema field {field}; migrate the "
                "register instead of mixing schemas", kind="legacy_field")
    status = card.get("status")
    if status is not None and not (isinstance(status, str)
                                   and status in STATUSES):
        raise SchemaError("invalid status "
                          f"(type {type(status).__name__})",
                          kind="unknown_status")
    urgency = card.get("urgency")
    if urgency is not None and not (isinstance(urgency, str)
                                    and urgency in URGENCIES):
        raise SchemaError("invalid urgency "
                          f"(type {type(urgency).__name__})",
                          kind="unknown_urgency")
    for field in ("sender", "summary", "transcript", "channel",
                  "received_at", "urgency_reason", "error"):
        if card.get(field) is not None \
                and not isinstance(card[field], str):
            raise SchemaError(f"card field {field} must be text",
                              kind="invalid_card")
    for field in ("themes", "uncertain"):
        value = card.get(field)
        if value is not None and (not isinstance(value, list) or not all(
                isinstance(item, str) for item in value)):
            raise SchemaError(f"card field {field} must be a list of text",
                              kind="invalid_card")
    if card.get("voice_notes") is not None and (
            isinstance(card["voice_notes"], bool)
            or not isinstance(card["voice_notes"], int)
            or card["voice_notes"] < 0):
        raise SchemaError("voice_notes must be a non-negative count",
                          kind="invalid_card")
    if card.get("duration_s") is not None and (
            isinstance(card["duration_s"], bool)
            or not isinstance(card["duration_s"], (int, float))
            or card["duration_s"] < 0):
        raise SchemaError("duration_s must be a non-negative number",
                          kind="invalid_card")
    if card.get("audio_ref") is not None and (
            not isinstance(card["audio_ref"], str) or not card["audio_ref"]):
        raise SchemaError("audio_ref must be a non-empty reference to the "
                          "stored audio", kind="invalid_card")
    drafts_state = card.get("drafts_state")
    if drafts_state is not None and not (
            isinstance(drafts_state, str) and drafts_state in DRAFTS_STATES):
        raise SchemaError("drafts_state must be segmented, flat_legacy or "
                          "none", kind="invalid_card")
    card = dict(card)
    points = card.get("points")
    if points is not None:
        if not isinstance(points, list):
            raise SchemaError("points must be a list", kind="invalid_point")
        card["points"] = normalise_points(points)
        points = card["points"]
    drafts = card.get("reply_drafts")
    if drafts is not None and (not isinstance(drafts, dict) or not all(
            isinstance(k, str) and isinstance(v, str)
            for k, v in drafts.items())):
        raise SchemaError("reply_drafts must map style names to draft text",
                          kind="invalid_card")
    if card.get("reply_variants") is not None:
        validate_reply_variants(card["reply_variants"], points or [])
        if points is None:
            card["points"] = []  # stored explicitly, never implied
        if drafts_state not in (None, "segmented"):
            raise SchemaError("segmented variants require drafts_state "
                              "segmented", kind="invalid_card")
        card["drafts_state"] = "segmented"
    elif require_variants:
        raise SchemaError(
            "a new card must carry exactly three segmented reply variants "
            f"({', '.join(STYLES)})", kind="variants_required")
    elif drafts:
        if drafts_state != "flat_legacy":
            raise SchemaError(
                "flat reply_drafts without segmented variants must declare "
                "drafts_state flat_legacy", kind="flat_drafts_undeclared")
    return card


def validate_current(data):
    """Validate a whole register in the current schema, as stored."""
    version = detect_schema(data)
    if version != CURRENT_SCHEMA_VERSION:
        raise SchemaError(
            f"register schema is {version}, current is "
            f"{CURRENT_SCHEMA_VERSION}; run scripts/migrate_register.py "
            "before using the register (schemas are never mixed)",
            kind="previous_schema")
    ids = []
    for note in data["notes"]:
        note_id = note.get("id")
        if not isinstance(note_id, str) or not note_id:
            raise SchemaError("each card needs a non-empty string id",
                              kind="invalid_card_id")
        ids.append(note_id)
        if not (isinstance(note.get("status"), str)
                and note["status"] in STATUSES):
            raise SchemaError("invalid or missing status in register "
                              f"(type {type(note.get('status')).__name__})",
                              kind="unknown_status")
        if note.get("points") is not None:
            _validate_stored_points(note["points"])
        if note.get("reply_variants") is not None \
                and note.get("points") is None:
            raise SchemaError("segmented variants require stored points",
                              kind="invalid_variants")
        validate_card(note)
    if len(ids) != len(set(ids)):
        raise SchemaError("duplicate card ids in register",
                          kind="duplicate_card_id")
    return data


def validate_config(config):
    """Validate the user configuration (mirror of config.schema.json)."""
    if not isinstance(config, dict):
        raise SchemaError("configuration must be a JSON object",
                          kind="invalid_config")
    allowed = {"language", "form_of_address", "form_of_address_custom",
               "reply_style", "styles", "evening_summary"}
    unknown = set(config) - allowed
    if unknown:
        raise SchemaError(f"configuration carries {len(unknown)} unknown "
                          "field(s)", kind="invalid_config")
    language = config.get("language")
    if language is not None and (not isinstance(language, str)
                                 or len(language) < 2):
        raise SchemaError("configuration language must be a language code",
                          kind="invalid_config")
    _validate_address(config, "configuration")
    style = config.get("reply_style")
    if style is not None:
        if not isinstance(style, dict) or set(style) - {
                "organisation", "warmth", "emoji", "couple_plural",
                "sign_off"}:
            raise SchemaError("reply_style carries unknown field(s)",
                              kind="invalid_config")
        for field in ("organisation", "warmth", "emoji", "sign_off"):
            if style.get(field) is not None \
                    and not isinstance(style[field], str):
                raise SchemaError(f"reply_style {field} must be text",
                                  kind="invalid_config")
        if style.get("couple_plural") is not None and not isinstance(
                style["couple_plural"], bool):
            raise SchemaError("reply_style couple_plural must be true or "
                              "false", kind="invalid_config")
    styles = config.get("styles")
    if styles is not None and (not isinstance(styles, list)
                               or sorted(map(str, styles)) != sorted(STYLES)
                               or len(styles) != len(STYLES)):
        raise SchemaError("configuration styles are exactly the three "
                          "declared styles", kind="invalid_config")
    if config.get("evening_summary") is not None and not isinstance(
            config["evening_summary"], bool):
        raise SchemaError("evening_summary must be true or false",
                          kind="invalid_config")
    return config


def _validate_address(holder, where):
    form = holder.get("form_of_address")
    if form is not None and form not in ADDRESS_FORMS:
        raise SchemaError(
            f"{where} form_of_address must be one of "
            f"{', '.join(ADDRESS_FORMS)}", kind="invalid_config")
    custom = holder.get("form_of_address_custom")
    if form == "custom" and (not isinstance(custom, str)
                             or not custom.strip()):
        raise SchemaError(f"{where} custom form of address needs its "
                          "declared form in form_of_address_custom",
                          kind="invalid_config")
    if custom is not None and not isinstance(custom, str):
        raise SchemaError(f"{where} form_of_address_custom must be text",
                          kind="invalid_config")


def validate_sender_profile(profile):
    """Validate one sender profile (mirror of sender-profile.schema.json)."""
    if not isinstance(profile, dict):
        raise SchemaError("sender profile must be a JSON object",
                          kind="invalid_profile")
    allowed = {"name_used", "form_of_address", "form_of_address_custom",
               "register", "recurring_topics", "reply_notes", "learned_rules"}
    unknown = set(profile) - allowed
    if unknown:
        raise SchemaError(f"sender profile carries {len(unknown)} unknown "
                          "field(s)", kind="invalid_profile")
    _validate_address(profile, "sender profile")
    for field in ("name_used", "register", "reply_notes"):
        if profile.get(field) is not None \
                and not isinstance(profile[field], str):
            raise SchemaError(f"sender profile {field} must be text",
                              kind="invalid_profile")
    for field in ("recurring_topics", "learned_rules"):
        value = profile.get(field)
        if value is not None and (not isinstance(value, list) or not all(
                isinstance(item, str) for item in value)):
            raise SchemaError(f"sender profile {field} must be a list of "
                              "text", kind="invalid_profile")
    return profile


def resolve_address_form(config=None, profile=None, conversation_form=None):
    """Mechanisable address precedence; returns (form, source).

    Drafts toward a sender: the sender profile's declared form wins, then
    the configuration, then the conversation's own usage. Summaries toward
    the user call this without a profile. ``auto`` and absence fall
    through; the final fallback is ``auto`` (follow the conversation).
    """
    for holder, source in ((profile, "sender_profile"),
                           (config, "configuration")):
        if holder:
            form = holder.get("form_of_address")
            if form and form != "auto":
                if form == "custom":
                    return holder.get("form_of_address_custom"), source
                return form, source
    if conversation_form:
        return conversation_form, "conversation"
    return "auto", "conversation"


def validate_pending_request(request):
    """Validate one pending Space/automation request.

    Required: ``id``, ``idempotency_key``, ``type``, ``card_id`` and a
    ``payload`` object carrying the type's fields (style, point selection
    and note for a regeneration; text for a dictation cleaning; the audio
    reference for a recorded reply). Unknown types abort here; recovery
    counts them in an unknown bucket instead of executing them.
    """
    if not isinstance(request, dict):
        raise SchemaError("pending request must be a JSON object",
                          kind="invalid_pending_request")
    unknown = set(request) - {"id", "idempotency_key", "type", "card_id",
                              "payload", "status", "attempts", "error_kind",
                              "created_at"}
    if unknown:
        raise SchemaError(f"pending request carries {len(unknown)} unknown "
                          "field(s)", kind="invalid_pending_request")
    for field in ("id", "idempotency_key", "card_id"):
        if not isinstance(request.get(field), str) or not request[field]:
            raise SchemaError(f"pending request needs a non-empty {field}",
                              kind="invalid_pending_request")
    if not (isinstance(request.get("type"), str)
            and request["type"] in PENDING_TYPES):
        raise SchemaError("unknown pending request type",
                          kind="unknown_pending_type")
    if not isinstance(request.get("payload"), dict):
        raise SchemaError("pending request payload must be an object",
                          kind="corrupt_pending_payload")
    status = request.get("status", "pending")
    if not (isinstance(status, str) and status in PENDING_STATUSES):
        raise SchemaError("pending request status must be pending or failed",
                          kind="invalid_pending_request")
    attempts = request.get("attempts", 0)
    if isinstance(attempts, bool) or not isinstance(attempts, int) \
            or attempts < 0:
        raise SchemaError("pending request attempts must be a count",
                          kind="invalid_pending_request")
    return request


@contextmanager
def write_lock(target_path):
    """Exclusive lock for an actual write; creates nothing before entry.

    POSIX uses ``fcntl.flock``. Where ``fcntl`` is unavailable (for
    example Windows), an exclusive lock file is created with ``O_EXCL``
    and retried briefly; a stale lock file is reported, never silently
    broken. Read-only paths never enter this context, so checking or
    validating writes nothing, lock file included.
    """
    directory = os.path.dirname(os.path.abspath(target_path))
    os.makedirs(directory, exist_ok=True)
    lock_path = target_path + ".lock"
    if os.path.islink(lock_path):
        raise SchemaError("lock file is a symlink; refusing",
                          kind="symlink_refused")
    try:
        import fcntl
    except ImportError:
        fcntl = None
    if fcntl is not None:
        handle = open(lock_path, "a", encoding="utf-8")
        try:
            fcntl.flock(handle, fcntl.LOCK_EX)
            yield
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)
            handle.close()
        return
    deadline = time.time() + 10
    while True:
        try:
            fd = os.open(lock_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL,
                         0o600)
            break
        except FileExistsError:
            if time.time() >= deadline:
                raise SchemaError("register lock is held or stale; retry, "
                                  "or remove the lock file if no writer is "
                                  "running", kind="lock_held")
            time.sleep(0.05)
    try:
        yield
    finally:
        os.close(fd)
        if os.path.exists(lock_path):
            os.unlink(lock_path)


def _migrate_note(note, version, mapping, report):
    out = copy.deepcopy(note)
    note_id = out.get("id")
    if isinstance(note_id, bool) or not isinstance(note_id, (str, int)) \
            or (isinstance(note_id, str) and not note_id):
        raise SchemaError("a card id must be a non-empty string or an "
                          "integer", kind="invalid_card_id")
    out["id"] = str(note_id)
    report["preserved_unknown_card_fields"] = \
        report.get("preserved_unknown_card_fields", 0) + len(
            set(out) - KNOWN_CARD_FIELDS - set(mapping["fields"].values()))

    status = out.get("status")
    if status is None:
        if version != 0:
            raise SchemaError("a card has no status; migration does not "
                              "invent one outside the declared legacy "
                              "schema", kind="missing_status")
        # Declared legacy assumption, counted: schema 0 wrote no status
        # only for a card still waiting for a reply.
        report["assumed_missing_status"] = \
            report.get("assumed_missing_status", 0) + 1
        status = "to_reply"
    elif isinstance(status, str) and status in mapping["status_map"]:
        status = mapping["status_map"][status]
    elif not (isinstance(status, str) and status in STATUSES):
        raise SchemaError("unknown status "
                          f"(type {type(status).__name__})",
                          kind="unknown_status")
    if status == "to_reply" and out.get("sender") in \
            mapping["provisional_senders"]:
        status = "sender_to_confirm"
    out["status"] = status

    if out.get("urgency") is not None:
        urgency = out["urgency"]
        if isinstance(urgency, str) and urgency in mapping["urgency_map"]:
            urgency = mapping["urgency_map"][urgency]
        if not (isinstance(urgency, str) and urgency in URGENCIES):
            raise SchemaError("unknown urgency "
                              f"(type {type(urgency).__name__})",
                              kind="unknown_urgency")
        out["urgency"] = urgency

    fields = mapping["fields"]
    questions = out.pop(fields["questions"], None)
    if questions is not None and not isinstance(questions, list):
        raise SchemaError("legacy questions must be a list",
                          kind="invalid_point")
    points = out.get("points")
    if points is not None and not isinstance(points, list):
        raise SchemaError("points must be a list", kind="invalid_point")
    if questions is not None or points is not None:
        out["points"] = normalise_points(points, questions, report)

    drafts = out.get("reply_drafts")
    if drafts is not None and not isinstance(drafts, dict):
        raise SchemaError("reply_drafts must be an object",
                          kind="invalid_card")
    drafts = dict(drafts or {})
    for legacy_name, draft_key in (("reply_short", "short"),
                                   ("reply_full", "full")):
        legacy_key = fields[legacy_name]
        if legacy_key in out:
            text = out.pop(legacy_key)
            if text is not None and not isinstance(text, str):
                raise SchemaError("legacy draft must be draft text",
                                  kind="invalid_card")
            if draft_key in drafts and drafts[draft_key] != text:
                raise SchemaError("conflicting flat drafts for one style",
                                  kind="conflicting_drafts")
            if text is not None:
                drafts[draft_key] = text
    if drafts:
        out["reply_drafts"] = drafts
    # Flat legacy drafts stay flat, declared: segments are written when
    # the draft is next generated, never invented by migration.
    if out.get("reply_variants") is not None:
        out["drafts_state"] = "segmented"
    elif drafts:
        out["drafts_state"] = "flat_legacy"
    return validate_card(out)


def migrate_data(data, mapping=None):
    """Transform a known previous register to the current schema.

    Pure and total: either the whole register migrates and validates, or
    SchemaError is raised and the caller writes nothing. Running it on a
    current register returns it unchanged (idempotent). Returns
    ``(register, version_from, report)`` where the report carries counts
    only: preserved unknown fields (card, top level, point keys),
    duplicate points preserved, and declared assumptions applied.
    """
    mapping = validate_mapping(mapping) if not _is_validated(mapping) \
        else mapping
    version = detect_schema(data, mapping)
    report = {"preserved_unknown_card_fields": 0,
              "preserved_unknown_top_level_fields": len(
                  set(data) - KNOWN_TOP_LEVEL_FIELDS),
              "preserved_extra_point_keys": 0,
              "duplicate_points_preserved": 0,
              "assumed_missing_status": 0}
    if version == CURRENT_SCHEMA_VERSION:
        return validate_current(copy.deepcopy(data)), version, report
    migrated = [_migrate_note(note, version, mapping, report)
                for note in data["notes"]]
    if len(migrated) != len(data["notes"]):
        raise SchemaError("card count changed during migration",
                          kind="corrupt_register")
    result = {key: copy.deepcopy(value)
              for key, value in data.items() if key != "notes"}
    result["schema_version"] = CURRENT_SCHEMA_VERSION
    result["notes"] = migrated
    return validate_current(result), version, report
