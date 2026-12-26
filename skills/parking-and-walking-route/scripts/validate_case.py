#!/usr/bin/env python3
"""Validate one parking-and-walking-route case file.

Usage: python3 validate_case.py <case.json>

Errors fail the case (exit 1); warnings are printed with a count but do
not fail it, so a missing optional caption never hides behind the same
signal as placeholder coordinates. Checks, standard library only:

- required fields present and non-empty, in breadth (case, destination,
  context, verdict, every car park, route, leg, plan B entry, source);
- coordinates numeric, finite, in range, and never the 0,0 placeholder;
- essential leg captions of at most 90 characters when present, and at
  least two concrete nearby references when the field is present;
  absence of a strict field (caption, nearby references, walking
  distance or minutes, leg kind, route name or letter, plan B id or
  type, schema version) is a warning, so older case files keep working
  but never silently;
- enums really enforced: car park type, reliability, leg kind
  (including ordinary), geometry, source kind, plan B type;
- destination phones and opening hours well formed, conflicting hours
  listed per source with a discrepancy note;
- typed plan B entries cross-checked against sources and coordinates;
- every car park with routes has both outward and return routes;
- unknown spaces stay null, never invented; known spaces carry a number;
- walking times consistent with the declared walking speed: the case
  field `case.walking_speed_m_per_min` when present (copied from the
  user's configuration when the case is built), else 75 m/min.
"""

from __future__ import annotations

import json
import math
import re
import sys
from datetime import date
from pathlib import Path

WALK_METRES_PER_MINUTE = 75
TIME_TOLERANCE_MINUTES = 3
MAX_CAPTION_CHARACTERS = 90
SCHEMA_VERSIONS = ("1.0", "1.1")
CAR_PARK_TYPES = ("free", "mixed", "paid")
RELIABILITY_LEVELS = ("high", "medium", "low")
LEG_KINDS = ("start", "turn", "landmark", "crossing", "ordinary", "arrival")
GEOMETRIES = ("routed", "manual_legs_estimated", "mixed")
SOURCE_KINDS = (
    "official", "municipal_act", "tourist_office", "operator",
    "map", "local_guide", "reviews", "other",
)
PLAN_B_TYPES = ("paid", "permit", "shuttle", "public_transport", "other")
PHONE_RE = re.compile(r"^\+?[0-9][0-9 .()/-]{5,}$")


def _is_number(value) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def _non_empty(value) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, dict)):
        return len(value) > 0
    return True


def _require(obj, fields, where, errors):
    if not isinstance(obj, dict):
        errors.append(f"{where}: must be an object")
        return False
    ok = True
    for field in fields:
        if field not in obj or not _non_empty(obj[field]):
            errors.append(f"{where}: required field missing or empty: {field}")
            ok = False
    return ok


def _is_id(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _check_id(obj, field, where, errors, required=True):
    value = obj.get(field) if isinstance(obj, dict) else None
    if value is None and not required:
        return None
    if not _is_id(value):
        errors.append(f"{where}: {field} must be a non-empty string id")
        return None
    return value


def _check_source_ids(obj, where, source_ids, errors):
    value = obj.get("source_ids") if isinstance(obj, dict) else None
    if value is None:
        return
    if not isinstance(value, list):
        errors.append(
            f"{where}: source_ids must be a list of source id strings"
        )
        return
    for sid in value:
        if not _is_id(sid):
            errors.append(f"{where}: source_ids entries must be string ids")
        elif sid not in source_ids:
            errors.append(f"{where}: unknown source id {sid}")


def _check_enum(obj, field, allowed, where, errors, required=False):
    value = obj.get(field) if isinstance(obj, dict) else None
    if value is None:
        if required:
            errors.append(f"{where}: {field} is required ({'/'.join(allowed)})")
        return
    if value not in allowed:
        errors.append(
            f"{where}: {field} {value!r} is not one of {'/'.join(allowed)}"
        )


def _check_date(value, where, errors):
    if value is None:
        return
    try:
        date.fromisoformat(str(value))
    except ValueError:
        errors.append(f"{where}: date {value!r} is not an ISO date (YYYY-MM-DD)")


def check_coordinates(value, where: str, errors: list[str]) -> None:
    if not isinstance(value, dict) or "lat" not in value or "lon" not in value:
        errors.append(f"{where}: coordinates missing lat/lon")
        return
    valid = True
    for axis, limit in (("lat", 90), ("lon", 180)):
        number = value[axis]
        if not _is_number(number):
            errors.append(f"{where}: {axis} must be a finite number")
            valid = False
        elif not -limit <= number <= limit:
            errors.append(f"{where}: {axis} out of range")
            valid = False
    if valid and value["lat"] == 0 and value["lon"] == 0:
        errors.append(
            f"{where}: coordinates 0,0 are a placeholder, not a real place"
        )


def _walking_speed(case, errors) -> float:
    speed = case.get("case", {}).get(
        "walking_speed_m_per_min", WALK_METRES_PER_MINUTE
    )
    if not _is_number(speed) or speed <= 0:
        errors.append("case.walking_speed_m_per_min must be a positive number")
        return WALK_METRES_PER_MINUTE
    return speed


def _check_destination(case, source_ids, errors, warnings):
    destination = case["case"].get("destination", {})
    _require(destination, ["name", "address", "coordinates"],
             "case.destination", errors)
    if isinstance(destination, dict):
        check_coordinates(destination.get("coordinates"), "destination", errors)
        phones = destination.get("phones")
        if phones is not None:
            if not isinstance(phones, list) or not phones:
                errors.append(
                    "case.destination: phones must be a non-empty list when present"
                )
            else:
                for phone in phones:
                    if not isinstance(phone, str) or not PHONE_RE.match(phone.strip()):
                        errors.append(
                            f"case.destination: malformed phone {phone!r}"
                        )
        hours = destination.get("opening_hours")
        if hours is not None:
            if not isinstance(hours, dict):
                errors.append("case.destination: opening_hours must be an object")
            else:
                per_source = hours.get("per_source")
                if not isinstance(per_source, list) or not per_source:
                    errors.append(
                        "case.destination.opening_hours: per_source must list "
                        "at least one source; never invent one schedule"
                    )
                    per_source = []
                for index, entry in enumerate(per_source):
                    where = f"case.destination.opening_hours.per_source[{index}]"
                    _require(entry, ["source", "hours"], where, errors)
                    if isinstance(entry, dict) and entry.get("source_id") is not None:
                        sid = _check_id(entry, "source_id", where, errors)
                        if sid is not None and sid not in source_ids:
                            errors.append(
                                f"{where}: unknown source_id {sid!r}"
                            )
                if len(per_source) > 1 and not _non_empty(
                    hours.get("discrepancy_note")
                ):
                    warnings.append(
                        "case.destination.opening_hours: several sources "
                        "without a discrepancy_note saying what conflicts "
                        "and what is certain"
                    )
                days = hours.get("days_to_verify")
                if days is not None and (
                    not isinstance(days, list)
                    or not all(_non_empty(day) for day in days)
                ):
                    errors.append(
                        "case.destination.opening_hours: days_to_verify must "
                        "be a list of non-empty day names"
                    )


def validate_with_warnings(case) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(case, dict):
        return ["top level must be a JSON object"], warnings
    for key in ("car_parks", "routes", "sources"):
        if key in case and not isinstance(case[key], list):
            errors.append(f"{key} must be a list")
    if "case" in case and not isinstance(case["case"], dict):
        errors.append("case must be an object")
    if errors:
        return errors, warnings
    for key in ("case", "car_parks", "routes", "sources"):
        if key not in case or not _non_empty(case[key]):
            errors.append(f"missing or empty top-level key: {key}")
    if errors:
        return errors, warnings

    version = case.get("schema_version")
    if version is None:
        warnings.append(
            "schema_version absent: older case file, accepted; new cases "
            "declare schema_version 1.1"
        )
    elif version not in SCHEMA_VERSIONS:
        errors.append(
            f"schema_version {version!r} is not supported "
            f"({'/'.join(SCHEMA_VERSIONS)})"
        )

    speed = _walking_speed(case, errors)

    source_ids = set()
    for source in case["sources"]:
        if not isinstance(source, dict):
            errors.append("every source must be an object")
            continue
        where = f"source {source.get('id', '?')}"
        _require(source, ["id", "title", "consulted_on"], where, errors)
        _check_id(source, "id", where, errors)
        _check_date(source.get("consulted_on"), where, errors)
        _check_enum(source, "kind", SOURCE_KINDS, where, errors)
        _check_enum(source, "reliability", RELIABILITY_LEVELS, where, errors)
        if _is_id(source.get("id")):
            if source["id"] in source_ids:
                errors.append(f"duplicate source id: {source['id']}")
            source_ids.add(source["id"])

    _require(case["case"], ["title", "request_date", "destination",
                             "context", "verdict"], "case", errors)
    _check_date(case["case"].get("request_date"), "case", errors)
    _check_destination(case, source_ids, errors, warnings)
    _require(case["case"].get("context", {}), ["day", "arrival_direction"],
             "case.context", errors)
    verdict = case["case"].get("verdict", {})
    _require(verdict, ["recommended_car_park_id", "summary"],
             "case.verdict", errors)
    if not isinstance(verdict, dict):
        verdict = {}
    elif verdict.get("recommended_car_park_id") is not None:
        _check_id(verdict, "recommended_car_park_id", "case.verdict", errors)

    car_park_ids = set()
    for park in case["car_parks"]:
        if not isinstance(park, dict):
            errors.append("every car park must be an object")
            continue
        pid = park.get("id", "")
        where = f"car park {pid or '?'}"
        _require(park, ["id", "name", "area", "type", "coordinates",
                        "main_warning"], where, errors)
        _check_id(park, "id", where, errors)
        if _is_id(pid):
            if pid in car_park_ids:
                errors.append(f"duplicate car park id: {pid}")
            car_park_ids.add(pid)
        _check_enum(park, "type", CAR_PARK_TYPES, where, errors, required=True)
        _check_enum(park, "reliability", RELIABILITY_LEVELS, where, errors)
        if park.get("type") == "mixed" and not _non_empty(
            park.get("free_bays_where")
        ):
            errors.append(f"{where}: mixed type needs free_bays_where")
        references = park.get("nearby_references")
        if references is None:
            warnings.append(
                f"{where}: nearby_references absent; new cases give at "
                "least two concrete nearby references"
            )
        elif (
            not isinstance(references, list)
            or len(references) < 2
            or not all(_non_empty(ref) for ref in references)
        ):
            errors.append(
                f"{where}: nearby_references needs at least two concrete, "
                "non-empty references"
            )
        known, spaces = park.get("spaces_known"), park.get("estimated_spaces")
        if known is False and spaces is not None:
            errors.append(
                f"{where}: spaces_known is false but estimated_spaces "
                "has a number; unknown spaces stay null, never invented"
            )
        if known is True and not (
            isinstance(spaces, int) and not isinstance(spaces, bool)
            and spaces > 0
        ):
            errors.append(
                f"{where}: spaces_known is true but estimated_spaces is "
                f"{spaces!r}, not a positive whole number from a source"
            )
        if known is None and spaces is None:
            warnings.append(
                f"{where}: spaces absent without spaces_known false declared"
            )
        check_coordinates(park.get("coordinates"), where, errors)
        _check_source_ids(park, where, source_ids, errors)
        distance = park.get("walking_distance_metres")
        minutes = park.get("walking_minutes")
        if distance is None:
            warnings.append(
                f"{where}: walking_distance_metres absent; new cases give "
                "a distance or an uncertainty interval"
            )
        if minutes is None:
            warnings.append(
                f"{where}: walking_minutes absent; new cases give a "
                "walking time estimate"
            )
        distance_value = None
        if distance is not None:
            if _is_number(distance) and distance > 0:
                distance_value = distance
            elif (
                isinstance(distance, list) and len(distance) == 2
                and all(_is_number(v) and v > 0 for v in distance)
                and distance[0] <= distance[1]
            ):
                distance_value = sum(distance) / 2
            else:
                errors.append(
                    f"{where}: walking_distance_metres must be a positive "
                    "number or an interval [min, max] with min <= max"
                )
        if minutes is not None and not (_is_number(minutes) and minutes > 0):
            errors.append(f"{where}: walking_minutes must be positive")
            minutes = None
        if distance_value and minutes:
            model = distance_value / speed
            if abs(minutes - model) > max(2, 0.4 * model):
                warnings.append(
                    f"{where}: walking_minutes {minutes} disagrees with "
                    f"the distance at {speed:g} m/min (about {model:.0f} "
                    "min); declare climbs or rough ground in details"
                )

    plan_b_ids = set()
    plan_b = case.get("plan_b", [])
    if plan_b is not None and not isinstance(plan_b, list):
        errors.append("plan_b must be a list")
        plan_b = []
    for entry in plan_b or []:
        if not isinstance(entry, dict):
            errors.append("every plan B entry must be an object")
            continue
        where = f"plan B {entry.get('id') or entry.get('name', '?')}"
        _require(entry, ["name", "summary"], where, errors)
        if entry.get("id") is None:
            warnings.append(
                f"{where}: plan B id absent; new cases give a typed, "
                "identified plan B entry"
            )
        else:
            _check_id(entry, "id", where, errors)
        if entry.get("type") is None:
            warnings.append(
                f"{where}: plan B type absent; new cases type every "
                "plan B entry"
            )
        _check_enum(entry, "type", PLAN_B_TYPES, where, errors)
        _check_enum(entry, "reliability", RELIABILITY_LEVELS, where, errors)
        if _is_id(entry.get("id")):
            if entry["id"] in plan_b_ids:
                errors.append(f"duplicate plan B id: {entry['id']}")
            plan_b_ids.add(entry["id"])
        if "coordinates" in entry:
            check_coordinates(entry["coordinates"], where, errors)
        _check_source_ids(entry, where, source_ids, errors)

    route_ids = set()
    directions_by_park: dict[str, set] = {}
    for route in case["routes"]:
        if not isinstance(route, dict):
            errors.append("every route must be an object")
            continue
        rid = route.get("id", "")
        where = f"route {rid or '?'}"
        _require(route, ["id", "car_park_id", "direction",
                         "distance_metres", "walking_minutes", "geometry",
                         "legs"], where, errors)
        _check_id(route, "id", where, errors)
        _check_id(route, "car_park_id", where, errors)
        if not _non_empty(route.get("name")):
            warnings.append(
                f"{where}: route name absent; new cases name every route "
                "for the selector"
            )
        if not _non_empty(route.get("letter")):
            warnings.append(
                f"{where}: route letter absent; new cases give every "
                "route a short selector letter"
            )
        _check_enum(route, "direction", ("outward", "return"), where,
                    errors, required=True)
        _check_enum(route, "geometry", GEOMETRIES, where, errors,
                    required=True)
        if _is_id(rid):
            if rid in route_ids:
                errors.append(f"duplicate route id: {rid}")
            route_ids.add(rid)
        if _is_id(route.get("car_park_id")):
            if route["car_park_id"] not in car_park_ids:
                errors.append(f"{where}: unknown car_park_id")
            directions_by_park.setdefault(route["car_park_id"], set()).add(
                route.get("direction")
            )
        if route.get("geometry") in ("manual_legs_estimated", "mixed") and not _non_empty(
            route.get("geometry_note")
        ):
            errors.append(
                f"{where}: estimated geometry must declare a geometry_note"
            )
        legs = route.get("legs", [])
        if not isinstance(legs, list):
            errors.append(f"{where}: legs must be a list")
            legs = []
        if len(legs) < 2:
            errors.append(f"{where}: needs at least two legs")
        for index, leg in enumerate(legs):
            leg_where = f"{where} leg {index}"
            if not isinstance(leg, dict):
                errors.append(f"{leg_where}: must be an object")
                continue
            _require(leg, ["label", "coordinates"], leg_where, errors)
            if leg.get("kind") is None:
                warnings.append(
                    f"{leg_where}: leg kind absent; new cases mark every "
                    "leg kind, ordinary included"
                )
            _check_enum(leg, "kind", LEG_KINDS, leg_where, errors)
            check_coordinates(leg.get("coordinates"), leg_where, errors)
            caption = leg.get("caption")
            if caption is None:
                warnings.append(
                    f"{leg_where}: essential caption absent; new cases "
                    "give one short caption per leg"
                )
            elif not isinstance(caption, str) or not caption.strip():
                errors.append(f"{leg_where}: caption must be non-empty text")
            elif len(caption) > MAX_CAPTION_CHARACTERS:
                errors.append(
                    f"{leg_where}: caption is {len(caption)} characters, "
                    f"over the {MAX_CAPTION_CHARACTERS} limit; it would "
                    "truncate on screen"
                )
        if legs and isinstance(legs[0], dict) and legs[0].get("kind") not in (None, "start"):
            warnings.append(f"{where}: first leg is not marked kind start")
        if legs and isinstance(legs[-1], dict) and legs[-1].get("kind") not in (None, "arrival"):
            warnings.append(f"{where}: last leg is not marked kind arrival")
        distance = route.get("distance_metres")
        minutes = route.get("walking_minutes")
        if not _is_number(distance) or distance <= 0:
            errors.append(f"{where}: distance_metres must be positive")
            distance = None
        if not _is_number(minutes) or minutes <= 0:
            errors.append(f"{where}: walking_minutes must be positive")
            minutes = None
        if distance and minutes:
            model = distance / speed
            if abs(minutes - model) > TIME_TOLERANCE_MINUTES and not _non_empty(
                route.get("note")
            ):
                errors.append(
                    f"{where}: walking_minutes {minutes} disagrees with "
                    f"the walking model at {speed:g} m/min "
                    f"({model:.0f} min) and no note declares a correction"
                )

    for park_id, directions in directions_by_park.items():
        missing = {"outward", "return"} - directions
        if missing:
            errors.append(
                f"car park {park_id}: routes are outward-only or "
                "return-only; missing direction(s) "
                + ", ".join(sorted(missing))
                + "; every car park with routes needs both"
            )
    recommended = verdict.get("recommended_car_park_id")
    if not _is_id(recommended) or recommended not in car_park_ids:
        if _is_id(recommended):
            errors.append("verdict: recommended_car_park_id not in car_parks")
    elif recommended not in directions_by_park:
        errors.append(
            "verdict: recommended car park has no outward and return routes"
        )
    routes_by_id = {
        route["id"]: route
        for route in case["routes"]
        if isinstance(route, dict) and _is_id(route.get("id"))
    }
    for key, direction in (
        ("outward_route_id", "outward"),
        ("return_route_id", "return"),
    ):
        if verdict.get(key) is None:
            continue
        route_id = _check_id(verdict, key, "case.verdict", errors)
        if route_id is None:
            continue
        route = routes_by_id.get(route_id)
        if route is None:
            errors.append(f"verdict: {key} not in routes")
            continue
        if route.get("direction") != direction:
            errors.append(
                f"verdict: {key} {route_id!r} is a "
                f"{route.get('direction')!r} route, not {direction!r}"
            )
        if _is_id(recommended) and route.get("car_park_id") != recommended:
            errors.append(
                f"verdict: {key} {route_id!r} starts from car park "
                f"{route.get('car_park_id')!r}, not the recommended "
                f"{recommended!r}"
            )

    rules = case.get("rules")
    if rules is not None:
        if not isinstance(rules, dict):
            errors.append("rules must be an object")
        else:
            notes = rules.get("notes")
            if notes is not None and (
                not isinstance(notes, list)
                or not all(_non_empty(note) for note in notes)
            ):
                errors.append("rules.notes must be a list of non-empty notes")
    return errors, warnings


def validate(case) -> list[str]:
    """Errors only, kept for callers that predate warnings."""
    return validate_with_warnings(case)[0]


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    path = Path(sys.argv[1])
    try:
        case = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Cannot read case file: {exc}")
        return 1
    errors, warnings = validate_with_warnings(case)
    for warning in warnings:
        print(f"WARNING: {warning}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print(f"{path}: invalid ({len(errors)} error(s), "
              f"{len(warnings)} warning(s))")
        return 1
    print(f"{path}: valid (0 errors, {len(warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
