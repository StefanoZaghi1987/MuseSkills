#!/usr/bin/env python3
"""Order, filter and size a driving-listening queue.

Pure logic, no platform calls. Input JSON::

    {"config": {...}, "candidates": [item, ...],
     "source_reports": {source_name: {...}}}   # optional, from check_sources

Candidate fields: ``id``, ``source``, ``title`` and ``priority`` (the
priority may come from the matching configured source). Optional fields:
``platform``, ``channel_id``/``show_uri``, ``kind``, ``is_short``,
``date`` (ISO date or null), ``age_text``, ``duration_min`` (number or
null), ``language``, ``state`` (confirmed, in_progress, pending, queued
or unheard), ``confirmed``, ``duplicate_of``, ``provenance`` and ``url``.

Rules implemented here, in order:

- confirmed items, and duplicates of confirmed items, are excluded;
- kind, language, topic and backlog filters are applied and counted;
- duplicates are detected (same platform channel, normalised title and
  duration), the first in queue order stays, the rest move after the
  reserves, flagged;
- strict order is source priority first, newest first inside a priority,
  unknown dates after dated items in source order; in-progress, pending
  and queued states give no precedence;
- configured mixing interleaves priorities by weight, inside the chosen
  platform unless the user explicitly allows more than one platform;
- one platform per drive by default; a trip-filling first item is the
  whole queue;
- sizing uses drive minutes times speed minus the free-plan advertising
  margin, then capped reserves; unknown dates and durations are declared
  and make the queue partial, never a failure and never an invented value;
- a YouTube playlist link is built in queue order and never exceeds the
  configured cap (50 at most); verification is a separate step.

Usage: build_queue.py <input.json>   (or - for stdin)
"""

import json
import math
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, timedelta

PLAYLIST_PLATFORM_CAP = 50
CONFIRMED_STATES = {"confirmed", "completed", "listened"}
KNOWN_STATES = CONFIRMED_STATES | {"in_progress", "pending", "queued", "unheard"}


def _is_number(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def _positive(config, field, default):
    value = config.get(field, default)
    if not _is_number(value) or value <= 0:
        raise ValueError(f"{field} must be a positive number")
    return value


def _non_negative(config, field, default):
    value = config.get(field, default)
    if not _is_number(value) or value < 0:
        raise ValueError(f"{field} must not be negative")
    return value


def _parse_date(value):
    """ISO date or None. An unparseable date is unknown, not a failure."""
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}([T ].*)?", text):
        return None
    try:
        return date.fromisoformat(text[:10])
    except ValueError:
        return None


def _normalise_title(title):
    text = unicodedata.normalize("NFKD", str(title or ""))
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", text.casefold()).strip()


def _terms(value):
    """Topic/language terms from a list, or a comma/semicolon string."""
    if value is None:
        return []
    if isinstance(value, str):
        parts = re.split(r"[,;]", value)
    elif isinstance(value, list):
        parts = value
    else:
        raise ValueError("filter terms must be a list or a string")
    return [str(p).strip().casefold() for p in parts if str(p).strip()]


def _source_map(config):
    sources = config.get("sources") or []
    if not isinstance(sources, list):
        raise ValueError("config sources must be a list")
    result = {}
    for source in sources:
        if not isinstance(source, dict) or not source.get("name"):
            raise ValueError("every configured source needs a name")
        if source["name"] in result:
            raise ValueError(f"duplicate source name: {source['name']!r}")
        result[source["name"]] = source
    return result


def _mixing_weights(config):
    """Mixing weights by priority, or None for strict priority order.

    Accepted shapes: {"1": 2, "2": 1}, {"weights": {...}}, or [2, 1]
    meaning priority 1 weight 2, priority 2 weight 1, and so on.
    """
    mixing = config.get("mixing")
    if mixing is None:
        return None
    if isinstance(mixing, dict) and "weights" in mixing:
        mixing = mixing["weights"]
    weights = {}
    if isinstance(mixing, list):
        pairs = enumerate(mixing, start=1)
    elif isinstance(mixing, dict):
        pairs = mixing.items()
    else:
        raise ValueError("mixing must be null, a list, or an object of weights")
    for priority, weight in pairs:
        if isinstance(priority, float) and not priority.is_integer():
            raise ValueError("mixing priorities must be integers")
        try:
            priority = int(priority)
        except (TypeError, ValueError):
            raise ValueError("mixing priorities must be integers") from None
        if priority in weights:
            raise ValueError("mixing priorities must not repeat")
        if not _is_number(weight) or weight <= 0:
            raise ValueError("mixing weights must be positive numbers")
        weights[priority] = float(weight)
    return weights or None


def _state(item):
    state = str(item.get("state") or "").strip().casefold().replace("-", "_")
    if item.get("confirmed") is True or item.get("completed") is True:
        return "confirmed"
    if state in CONFIRMED_STATES:
        return "confirmed"
    return state if state in KNOWN_STATES else "unheard"


def _duplicate_key(item):
    duration = item.get("duration_min")
    if not _is_number(duration):
        return None
    title = _normalise_title(item.get("title"))
    if not title:
        return None
    channel = item.get("channel_id") or item.get("show_uri") or item.get("source")
    return (
        str(item.get("platform") or "").casefold(),
        str(channel or ""),
        title,
        round(float(duration), 1),
    )


def _order_key(item):
    parsed = item["_parsed_date"]
    return (
        item["priority"],
        0 if parsed else 1,
        -parsed.toordinal() if parsed else 0,
        item["_sequence"],
    )


def _mix(ordered, weights):
    """Smooth weighted round-robin across priority groups."""
    groups = {}
    for item in ordered:
        groups.setdefault(item["priority"], __import__("collections").deque()).append(item)
    if len(groups) < 2:
        return ordered
    current = {priority: 0.0 for priority in groups}
    result = []
    while any(groups.values()):
        total = sum(weights.get(p, 1.0) for p, g in groups.items() if g)
        best = None
        for priority in sorted(groups):
            if not groups[priority]:
                continue
            current[priority] += weights.get(priority, 1.0)
            if best is None or current[priority] > current[best]:
                best = priority
        current[best] -= total
        result.append(groups[best].popleft())
    return result


def build_youtube_playlist_link(video_ids, cap=PLAYLIST_PLATFORM_CAP):
    """One playlist link in order, never above the platform cap."""
    if not isinstance(cap, int) or isinstance(cap, bool) or cap <= 0:
        raise ValueError("playlist_link_cap must be a positive integer")
    effective = min(cap, PLAYLIST_PLATFORM_CAP)
    ids = [str(v) for v in video_ids if v]
    included, omitted = ids[:effective], ids[effective:]
    url = None
    if included:
        url = "https://www.youtube.com/watch_videos?video_ids=" + ",".join(
            urllib.parse.quote(v, safe="") for v in included
        )
    return {
        "url": url,
        "included_ids": included,
        "omitted_ids": omitted,
        "cap": effective,
        "verified": False,
    }


def verify_playlist_link(url, opener=None, timeout=15):
    """Verify a watch_videos link resolves to a playlist.

    The platform answers with a redirect to the first video carrying a
    ``list=`` parameter. Anything else is declared unverified.
    ``opener`` is injectable so the check is testable without network.
    """
    if not url:
        return {"verified": False, "reason": "no link to verify"}
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in (
            "www.youtube.com", "youtube.com", "m.youtube.com"):
        return {"verified": False,
                "reason": "only an https YouTube playlist link can verify"}
    request = urllib.request.Request(url, method="GET")
    try:
        if opener is not None:
            response = opener(request, timeout=timeout)
            status = getattr(response, "status", None) or response.getcode()
            location = response.headers.get("Location", "")
            final_url = response.geturl() if hasattr(response, "geturl") else ""
        else:
            class _NoRedirect(urllib.request.HTTPRedirectHandler):
                def redirect_request(self, *args, **kwargs):
                    return None

            try:
                response = urllib.request.build_opener(_NoRedirect).open(
                    request, timeout=timeout
                )
                status, location, final_url = response.status, "", response.geturl()
            except urllib.error.HTTPError as exc:
                status = exc.code
                location = exc.headers.get("Location", "") if exc.headers else ""
                final_url = ""
    except Exception as exc:
        return {"verified": False, "reason": f"{type(exc).__name__}: {exc}"}
    target = location or final_url or ""
    target_parsed = urllib.parse.urlparse(target)
    if status in (200, 301, 302, 303, 307, 308) \
            and target_parsed.hostname in (
                "www.youtube.com", "youtube.com", "m.youtube.com") \
            and "list=" in target_parsed.query:
        return {"verified": True, "status": status, "redirect": target}
    return {
        "verified": False,
        "status": status,
        "reason": "no playlist redirect (list=) in the response",
    }


def _checklist(platform, plan, speed, fallback_speed, platforms=None,
               has_queue=True):
    if not has_queue:
        return ["no queue could be built from the configured sources",
                "check the per-source report before departure"]
    steps = ["audio connected", "open the ready link while parked",
             f"set playback speed to {speed:g}x"]
    if platforms and len(platforms) > 1:
        steps.append(
            "platform segments are prepared in order: "
            + ", ".join(platforms)
            + "; switch platform only while parked, never while driving"
        )
    if fallback_speed and fallback_speed != speed:
        steps.append(
            f"if the content is too fast, use the fallback speed "
            f"{fallback_speed:g}x, set before departure"
        )
    if plan == "free":
        steps.append("let advertisements play without touching anything")
        if platform == "youtube":
            steps.append(
                "keep the screen on and the phone unlocked: the free plan "
                "does not play in the background"
            )
    steps.append("at destination, report how far you got")
    return steps


def build_queue(config, candidates, source_reports=None):
    if not isinstance(config, dict):
        raise ValueError("config must be an object")
    if not isinstance(candidates, list):
        raise ValueError("candidates must be a list")
    drive = _positive(config, "drive_minutes", 45)
    speed = _positive(config, "speed", 1.5)
    fallback_speed = config.get("fallback_speed")
    if fallback_speed is not None and (
        not _is_number(fallback_speed) or fallback_speed <= 0
    ):
        raise ValueError("fallback_speed must be a positive number")
    reserve_count = config.get("reserve_count", 2)
    if not isinstance(reserve_count, int) or isinstance(reserve_count, bool) \
            or reserve_count < 0:
        raise ValueError("reserve_count must be a non-negative integer")
    playlist_cap = config.get("playlist_link_cap", PLAYLIST_PLATFORM_CAP)
    weights = _mixing_weights(config)
    one_platform = config.get("one_platform_per_drive", True)
    if not isinstance(one_platform, bool):
        raise ValueError("one_platform_per_drive must be true or false")
    sources = _source_map(config)
    reference_date = _parse_date(config.get("reference_date"))

    report = {}

    def source_report(name):
        return report.setdefault(name, {
            "candidates": 0, "confirmed_excluded": 0, "filtered_kind": 0,
            "filtered_language": 0, "filtered_topic": 0,
            "filtered_backlog": 0, "filtered_unknown_kind": 0,
            "duplicates": 0, "queued": 0, "reserves": 0,
            "remaining_backlog": 0, "other_platform": 0,
            "unknown_date": 0, "unknown_date_in_backlog_window": 0,
            "invalid_duplicate_ref": 0,
            "unknown_duration": 0, "fetch_ok": None, "provenance": None,
            "errors": [],
        })

    for name in sources:
        source_report(name)
    for name, fetch in (source_reports or {}).items():
        entry = source_report(name)
        if isinstance(fetch, dict):
            entry["fetch_ok"] = fetch.get("ok")
            entry["provenance"] = fetch.get("provenance") or fetch.get("source")
            for field in ("error", "fallback_error"):
                if fetch.get(field):
                    entry["errors"].append(f"{field}: {fetch[field]}")
            for warning in fetch.get("warnings") or []:
                entry["errors"].append(f"warning: {warning}")
            for tab_error in fetch.get("tab_errors") or []:
                entry["errors"].append(f"tab_error: {tab_error}")
            if fetch.get("primary_error"):
                entry["errors"].append(
                    f"primary_error: {fetch['primary_error']} "
                    "(recovered by fallback)"
                )

    prepared = []
    for sequence, raw in enumerate(candidates):
        if not isinstance(raw, dict):
            raise ValueError("every candidate must be an object")
        item = dict(raw)
        source = sources.get(item.get("source"), {})
        for field in ("priority", "platform", "language", "plan",
                      "channel_id", "show_uri"):
            if item.get(field) is None and source.get(field) is not None:
                item[field] = source[field]
        if item.get("language") is None:
            item["language"] = config.get("language")
        for field in ("id", "source", "title", "priority"):
            if item.get(field) is None or item.get(field) == "":
                raise ValueError(f"candidate missing field: {field}")
        if not isinstance(item["priority"], int) \
                or isinstance(item["priority"], bool):
            raise ValueError(f"candidate {item['id']!r} priority must be an integer")
        duration = item.get("duration_min")
        if duration is not None and (not _is_number(duration) or duration <= 0):
            raise ValueError(
                f"candidate {item['id']!r} duration_min must be positive or null"
            )
        item["duration_min"] = float(duration) if duration is not None else None
        item["state"] = _state(item)
        if isinstance(item.get("platform"), str):
            item["platform"] = item["platform"].strip().casefold()
        if isinstance(item.get("plan"), str):
            item["plan"] = item["plan"].strip().casefold()
        if item.get("is_short") not in (True, False, None):
            item["is_short"] = None
        if item.get("provenance"):
            entry = source_report(item["source"])
            if entry["provenance"] is None:
                entry["provenance"] = item["provenance"]
        item["_parsed_date"] = _parse_date(item.get("date"))
        item["_sequence"] = sequence
        item["_source_config"] = source
        source_report(item["source"])["candidates"] += 1
        prepared.append(item)

    confirmed_ids = {i["id"] for i in prepared if i["state"] == "confirmed"}
    confirmed_keys = {
        key for i in prepared if i["state"] == "confirmed"
        for key in [_duplicate_key(i)] if key
    }

    eligible = []
    for item in prepared:
        entry = source_report(item["source"])
        source = item["_source_config"]
        if item["state"] == "confirmed" \
                or item.get("duplicate_of") in confirmed_ids \
                or _duplicate_key(item) in confirmed_keys:
            entry["confirmed_excluded"] += 1
            continue
        kind = source.get("kind") or item.get("kind")
        is_short = item.get("is_short")
        if kind == "shorts" and is_short is False:
            entry["filtered_kind"] += 1
            continue
        if kind == "long" and is_short is True:
            entry["filtered_kind"] += 1
            continue
        if kind in ("shorts", "long") and is_short is None \
                and item.get("kind") not in ("shorts", "long"):
            entry["filtered_unknown_kind"] += 1
            continue
        wanted_language = source.get("language") or config.get("language")
        candidate_language = str(item.get("language") or "").casefold()
        if wanted_language and candidate_language and not (
                candidate_language == str(wanted_language).casefold()
                or candidate_language.startswith(
                    str(wanted_language).casefold() + "-")):
            entry["filtered_language"] += 1
            continue
        title = str(item["title"]).casefold()

        def term_hit(term):
            return re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)",
                             title) is not None

        if any(term_hit(term)
               for term in _terms(source.get("language_exclude_terms"))):
            entry["filtered_language"] += 1
            continue
        # topic_filter is a semantic description for the agent pre-filter;
        # only topic_include/topic_exclude are code terms. An explicit
        # topic_match from the pre-filter wins over term matching.
        if item.get("topic_match") is False:
            entry["filtered_topic"] += 1
            continue
        include = _terms(source.get("topic_include"))
        exclude = _terms(source.get("topic_exclude"))
        if item.get("topic_match") is not True:
            if include and not any(term_hit(term) for term in include):
                entry["filtered_topic"] += 1
                continue
            if any(term_hit(term) for term in exclude):
                entry["filtered_topic"] += 1
                continue
        backlog_from = _parse_date(source.get("backlog_from"))
        backlog_days = source.get("backlog_days")
        if backlog_days is not None:
            if not _is_number(backlog_days) or backlog_days < 0:
                raise ValueError("backlog_days must not be negative")
            if backlog_days > 36500:
                raise ValueError("backlog_days is unreasonably large")
            backlog_from = (reference_date or date.today()) - timedelta(
                days=int(backlog_days))
        if backlog_from and item["_parsed_date"] \
                and item["_parsed_date"] < backlog_from:
            entry["filtered_backlog"] += 1
            continue
        if item["_parsed_date"] is None:
            entry["unknown_date"] += 1
            if backlog_from:
                entry["unknown_date_in_backlog_window"] += 1
        if item["duration_min"] is None:
            entry["unknown_duration"] += 1
        item.setdefault("kind", source.get("kind"))
        eligible.append(item)

    eligible.sort(key=_order_key)

    seen_keys, seen_ids, seen_video_ids, main, duplicates = {}, set(), {}, [], []
    all_ids = {i["id"] for i in prepared}
    for item in eligible:
        key = _duplicate_key(item)
        duplicate_of = item.get("duplicate_of")
        if duplicate_of and (duplicate_of == item["id"]
                             or duplicate_of not in all_ids):
            source_report(item["source"])["invalid_duplicate_ref"] += 1
            duplicate_of = None
        if item["id"] in seen_ids:
            duplicate_of = duplicate_of or item["id"]
        elif item.get("video_id") and item["video_id"] in seen_video_ids:
            duplicate_of = duplicate_of or seen_video_ids[item["video_id"]]
        elif key and key in seen_keys:
            duplicate_of = duplicate_of or seen_keys[key]
        if duplicate_of:
            duplicates.append(
                dict(item, duplicate_of=duplicate_of, flagged_duplicate=True))
            source_report(item["source"])["duplicates"] += 1
            continue
        seen_ids.add(item["id"])
        if item.get("video_id"):
            seen_video_ids[item["video_id"]] = item["id"]
        if key:
            seen_keys[key] = item["id"]
        main.append(item)

    platforms = {}
    for item in main:
        platforms.setdefault(item.get("platform") or "unknown", []).append(item)
    chosen_platform = None
    platform_loss_declared = False
    if main and one_platform and len(platforms) > 1:
        budget_hint = max(drive * speed - _non_negative(config, "ad_margin_min", 5), 0)
        first_platform = main[0].get("platform") or "unknown"
        totals = {
            p: sum(i["duration_min"] or 0 for i in items)
            for p, items in platforms.items()
        }
        if totals[first_platform] >= budget_hint / 2:
            chosen_platform = first_platform
        else:
            chosen_platform = max(
                totals,
                key=lambda p: (totals[p], -min(i["priority"] for i in platforms[p])),
            )
            platform_loss_declared = chosen_platform != first_platform
        for item in main:
            if (item.get("platform") or "unknown") != chosen_platform:
                source_report(item["source"])["other_platform"] += 1
        kept_duplicates = []
        for dup in duplicates:
            if (dup.get("platform") or "unknown") == chosen_platform:
                kept_duplicates.append(dup)
            else:
                entry = source_report(dup["source"])
                entry["duplicates"] -= 1
                entry["other_platform"] += 1
        main = [i for i in main
                if (i.get("platform") or "unknown") == chosen_platform]
        duplicates = kept_duplicates
        platform_loss_declared = True
    elif main:
        chosen_platform = main[0].get("platform") or "unknown"

    if weights:
        main = _mix(main, weights)

    ad_margin = _non_negative(config, "ad_margin_min", 5)
    plan = None
    if main:
        head_source = main[0]["_source_config"]
        plan = main[0].get("plan") or head_source.get("plan")
        if plan and plan != "free" and "ad_margin_min" not in config \
                and "ad_margin_min" not in head_source:
            ad_margin = 0
        elif head_source.get("ad_margin_min") is not None:
            ad_margin = _non_negative(head_source, "ad_margin_min", ad_margin)
    budget = max(drive * speed - ad_margin, 0)

    queue, reserves, total = [], [], 0.0
    trip_filling = bool(
        main and main[0]["duration_min"] is not None
        and budget > 0 and main[0]["duration_min"] >= budget
    )
    if budget <= 0:
        for item in main:
            if len(reserves) < reserve_count:
                reserves.append(item)
                source_report(item["source"])["reserves"] += 1
            else:
                source_report(item["source"])["remaining_backlog"] += 1
    elif trip_filling:
        queue = [main[0]]
        total = main[0]["duration_min"]
        source_report(main[0]["source"])["queued"] += 1
        for item in main[1:]:
            source_report(item["source"])["remaining_backlog"] += 1
    else:
        filling = True
        for item in main:
            duration = item["duration_min"]
            if filling and duration is None and (total < budget or not queue):
                queue.append(item)
                source_report(item["source"])["queued"] += 1
                filling = False
                continue
            if filling and duration is not None and (total + duration <= budget or not queue):
                queue.append(item)
                total += duration
                source_report(item["source"])["queued"] += 1
            else:
                filling = False
                if len(reserves) < reserve_count:
                    reserves.append(item)
                    source_report(item["source"])["reserves"] += 1
                else:
                    source_report(item["source"])["remaining_backlog"] += 1

    unknown_queued = [i for i in queue if i["duration_min"] is None]
    if unknown_queued:
        coverage = "partial_unknown_duration"
    elif budget > 0 and total >= budget:
        coverage = "complete"
    else:
        coverage = "partial"
    missing = round(max(budget - total, 0), 1) if not unknown_queued else None

    youtube_ids = [
        i.get("video_id") or i["id"]
        for i in queue + reserves
        if (i.get("platform") or chosen_platform) == "youtube"
    ]
    playlist = build_youtube_playlist_link(youtube_ids, playlist_cap) \
        if youtube_ids else None
    if playlist and playlist["omitted_ids"]:
        by_id = {i.get("video_id") or i["id"]: i for i in queue + reserves}
        playlist["omitted_items"] = [
            {"id": vid, "title": by_id.get(vid, {}).get("title")}
            for vid in playlist["omitted_ids"]
        ]

    remote = config.get("remote_start") or {}
    if not isinstance(remote, dict):
        raise ValueError("remote_start must be an object")
    queue_platforms = []
    for item in queue:
        platform = item.get("platform") or chosen_platform
        if platform and platform not in queue_platforms:
            queue_platforms.append(platform)
    delivery = {
        "platform": chosen_platform,
        "platforms": queue_platforms,
        "plan": plan,
        "speed": speed,
        "fallback_speed": fallback_speed,
        "checklist": _checklist(chosen_platform, plan, speed, fallback_speed, queue_platforms, bool(queue)),
        "remote_start": {
            "enabled": bool(remote.get("enabled", False)),
            "only_on_explicit_request": True,
            "requires_active_device": True,
            "prerequisite": (
                "the target device must already be active; opening the app "
                "alone does not register it, pressing play once does"
            ),
        },
        "platform_loss_declared": platform_loss_declared,
    }

    def clean(item):
        return {k: v for k, v in item.items() if not k.startswith("_")}

    return {
        "queue": [clean(i) for i in queue],
        "reserves": [clean(i) for i in reserves],
        "duplicates": [clean(i) for i in duplicates],
        "budget_min": round(budget, 1),
        "queue_min": round(total, 1),
        "estimated_drive_min": round(total / speed, 1),
        "coverage": coverage,
        "missing_min": missing,
        "unknown_duration_queued": len(unknown_queued),
        "trip_filling": trip_filling,
        "mixing": weights,
        "playlist_link": playlist,
        "delivery": delivery,
        "ledger_update": {
            "queued_pending_confirmation": [i["id"] for i in queue],
            "confirmed_markers_unchanged": True,
            "rule": (
                "markers move to confirmed only when the user reports how "
                "far they got; pending and in-progress items keep only "
                "their priority-and-date place"
            ),
        },
        "per_source": report,
    }


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    if argv[1] == "--verify-link":
        if len(argv) < 3:
            print("usage: build_queue.py --verify-link <url>", file=sys.stderr)
            return 2
        outcome = verify_playlist_link(argv[2])
        json.dump(outcome, sys.stdout, ensure_ascii=False, indent=1)
        print()
        return 0 if outcome["verified"] else 1
    try:
        raw = sys.stdin.read() if argv[1] == "-" else open(
            argv[1], encoding="utf-8").read()
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("input must be an object")
        result = build_queue(
            data.get("config", {}), data.get("candidates", []),
            data.get("source_reports"),
        )
    except (json.JSONDecodeError, ValueError, AttributeError, OSError, TypeError, OverflowError) as exc:
        print(f"invalid input: {exc}", file=sys.stderr)
        return 2
    json.dump(result, sys.stdout, ensure_ascii=False, indent=1)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
