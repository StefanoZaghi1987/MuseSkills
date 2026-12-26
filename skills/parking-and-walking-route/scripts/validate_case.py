#!/usr/bin/env python3
"""Validate one parking-and-walking-route case file.

Usage: python3 validate_case.py <case.json>

Checks structure, cross-references between verdict, car parks, routes and
sources, coordinate ranges, the unknown-spaces rule (never invent a
number), estimated-geometry declarations, and walking-time consistency
with the 75 metres per minute model. Standard library only.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

WALK_METRES_PER_MINUTE = 75
TIME_TOLERANCE_MINUTES = 3


def check_coordinates(value, where: str, errors: list[str]) -> None:
    if not isinstance(value, dict) or "lat" not in value or "lon" not in value:
        errors.append(f"{where}: coordinates missing lat/lon")
        return
    for axis, limit in (("lat", 90), ("lon", 180)):
        number = value[axis]
        if not isinstance(number, (int, float)) or isinstance(number, bool) or not math.isfinite(number):
            errors.append(f"{where}: {axis} must be a number")
        elif not -limit <= number <= limit:
            errors.append(f"{where}: {axis} out of range")


def validate(case) -> list[str]:
    errors: list[str] = []
    if not isinstance(case, dict):
        return ["top level must be a JSON object"]
    for key in ("car_parks", "routes", "sources"):
        if key in case and not isinstance(case[key], list):
            errors.append(f"{key} must be a list")
    if "case" in case and not isinstance(case["case"], dict):
        errors.append("case must be an object")
    if errors:
        return errors
    for key in ("case", "car_parks", "routes", "sources"):
        if key not in case:
            errors.append(f"missing top-level key: {key}")
    if errors:
        return errors

    car_park_ids = set()
    for park in case["car_parks"]:
        if not isinstance(park, dict):
            errors.append("every car park must be an object")
            continue
        pid = park.get("id", "")
        if pid in car_park_ids:
            errors.append(f"duplicate car park id: {pid}")
        car_park_ids.add(pid)
        if park.get("type") not in ("free", "mixed", "paid"):
            errors.append(f"car park {pid}: type must be free, mixed or paid")
        if park.get("type") == "mixed" and not park.get("free_bays_where"):
            errors.append(f"car park {pid}: mixed type needs free_bays_where")
        if park.get("spaces_known") is False and park.get("estimated_spaces") is not None:
            errors.append(
                f"car park {pid}: spaces_known is false but estimated_spaces "
                "has a number; unknown spaces stay null, never invented"
            )
        check_coordinates(park.get("coordinates"), f"car park {pid}", errors)

    source_ids = set()
    for source in case["sources"]:
        if not isinstance(source, dict):
            errors.append("every source must be an object")
            continue
        if source.get("id") in source_ids:
            errors.append(f"duplicate source id: {source.get('id')}")
        source_ids.add(source.get("id"))
    for park in case["car_parks"]:
        for sid in park.get("source_ids", []):
            if sid not in source_ids:
                errors.append(f"car park {park.get('id')}: unknown source id {sid}")

    route_ids = set()
    directions_by_park: dict[str, set] = {}
    for route in case["routes"]:
        if not isinstance(route, dict):
            errors.append("every route must be an object")
            continue
        rid = route.get("id", "")
        if route.get("direction") not in ("outward", "return"):
            errors.append(f"route {rid}: direction must be outward or return")
        if route.get("geometry") not in ("routed", "manual_legs_estimated", "mixed"):
            errors.append(f"route {rid}: geometry is not a known value")
        if rid in route_ids:
            errors.append(f"duplicate route id: {rid}")
        route_ids.add(rid)
        if route.get("car_park_id") not in car_park_ids:
            errors.append(f"route {rid}: unknown car_park_id")
        directions_by_park.setdefault(route.get("car_park_id"), set()).add(
            route.get("direction")
        )
        if route.get("geometry") in ("manual_legs_estimated", "mixed") and not route.get(
            "geometry_note"
        ):
            errors.append(
                f"route {rid}: estimated geometry must declare a geometry_note"
            )
        legs = route.get("legs", [])
        if not isinstance(legs, list):
            errors.append(f"route {rid}: legs must be a list")
            legs = []
        if len(legs) < 2:
            errors.append(f"route {rid}: needs at least two legs")
        for index, leg in enumerate(legs):
            if not isinstance(leg, dict):
                errors.append(f"route {rid} leg {index}: must be an object")
                continue
            check_coordinates(leg.get("coordinates"), f"route {rid} leg {index}", errors)
        distance = route.get("distance_metres")
        minutes = route.get("walking_minutes")
        if not isinstance(distance, (int, float)) or isinstance(distance, bool) or not math.isfinite(distance) or distance <= 0:
            errors.append(f"route {rid}: distance_metres must be positive")
            distance = None
        if not isinstance(minutes, (int, float)) or isinstance(minutes, bool) or not math.isfinite(minutes) or minutes <= 0:
            errors.append(f"route {rid}: walking_minutes must be positive")
            minutes = None
        if distance and minutes:
            speed = case["case"].get("walking_speed_m_per_min", WALK_METRES_PER_MINUTE)
            if not isinstance(speed, (int, float)) or isinstance(speed, bool) or speed <= 0:
                errors.append("case.walking_speed_m_per_min must be positive")
                speed = WALK_METRES_PER_MINUTE
            model = distance / speed
            if abs(minutes - model) > TIME_TOLERANCE_MINUTES and not route.get("note"):
                errors.append(
                    f"route {rid}: walking_minutes {minutes} disagrees with the "
                    f"walking model ({model:.0f} min) and no note declares a correction"
                )

    verdict = case["case"].get("verdict", {})
    if not isinstance(verdict, dict):
        errors.append("case.verdict must be an object")
        verdict = {}
    if verdict.get("recommended_car_park_id") not in car_park_ids:
        errors.append("verdict: recommended_car_park_id not in car_parks")
    for key in ("outward_route_id", "return_route_id"):
        if verdict.get(key) and verdict[key] not in route_ids:
            errors.append(f"verdict: {key} not in routes")

    recommended = verdict.get("recommended_car_park_id")
    if recommended in directions_by_park:
        missing = {"outward", "return"} - directions_by_park[recommended]
        if missing:
            errors.append(
                f"recommended car park {recommended}: missing route direction(s) "
                + ", ".join(sorted(missing))
            )

    check_coordinates(
        case["case"].get("destination", {}).get("coordinates"), "destination", errors
    )
    return errors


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
    errors = validate(case)
    if errors:
        print(f"{path}: invalid")
        for error in errors:
            print(f"  - {error}")
        return 1
    print(f"{path}: valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
