#!/usr/bin/env python3
"""Order and size a driving listening queue. Pure logic, no platform calls.

Input JSON: {"config": {...}, "candidates": [item, ...]}
Each item: id, source (name), priority (int, lower first), date (ISO),
duration_min, title, confirmed (bool), duplicate_of (optional id).

Rules, in order:
- confirmed items are excluded;
- sort by priority, then newest first; in-progress or pending state
  gives no precedence;
- duplicates move to the end, flagged;
- fill up to drive_minutes * speed - ad_margin_min nominal minutes,
  then append at most reserve_count reserve items.

Usage: build_queue.py <input.json>   (or - for stdin)
Output: JSON with queue, reserves, per-source report and totals.
"""

import json
import math
import sys


def build_queue(config, candidates):
    drive = config.get("drive_minutes", 45)
    speed = config.get("speed", 1.5)
    ad_margin = config.get("ad_margin_min", 5)
    reserve_count = config.get("reserve_count", 2)
    if not isinstance(drive, (int, float)) or isinstance(drive, bool) or not math.isfinite(drive) or drive <= 0:
        raise ValueError("drive_minutes must be a positive number")
    if not isinstance(speed, (int, float)) or isinstance(speed, bool) or not math.isfinite(speed) or speed <= 0:
        raise ValueError("speed must be a positive number")
    if not isinstance(ad_margin, (int, float)) or isinstance(ad_margin, bool) or not math.isfinite(ad_margin) or ad_margin < 0:
        raise ValueError("ad_margin_min must not be negative")
    if not isinstance(reserve_count, int) or isinstance(reserve_count, bool) or reserve_count < 0:
        raise ValueError("reserve_count must be a non-negative integer")
    budget = drive * speed - ad_margin

    report = {}
    eligible = []
    confirmed_ids = {i.get("id") for i in candidates if isinstance(i, dict) and i.get("confirmed")}
    for item in candidates:
        if not isinstance(item, dict):
            raise ValueError("every candidate must be an object")
        for field in ("id", "source", "priority", "date", "duration_min", "title"):
            if field not in item:
                raise ValueError(f"candidate missing field: {field}")
        if not isinstance(item["priority"], int) or isinstance(item["priority"], bool):
            raise ValueError(f"candidate {item['id']!r} priority must be an integer")
        if not isinstance(item["duration_min"], (int, float)) or isinstance(item["duration_min"], bool) or not math.isfinite(item["duration_min"]) or item["duration_min"] <= 0:
            raise ValueError(f"candidate {item['id']!r} duration_min must be positive")
        if item.get("duplicate_of") in confirmed_ids:
            item = dict(item, confirmed=True)
        src = report.setdefault(
            item["source"], {"candidates": 0, "confirmed_excluded": 0, "queued": 0}
        )
        src["candidates"] += 1
        if item.get("confirmed"):
            src["confirmed_excluded"] += 1
        else:
            eligible.append(item)

    eligible.sort(key=lambda i: (i["priority"], _neg_date(i["date"])))
    main = [i for i in eligible if not i.get("duplicate_of")]
    duplicates = [dict(i, flagged_duplicate=True) for i in eligible if i.get("duplicate_of")]

    queue, reserves, total = [], [], 0.0
    filling = True
    for item in main:
        duration = item.get("duration_min") or 0
        if filling and (total + duration <= budget or not queue):
            queue.append(item)
            total += duration
            report[item["source"]]["queued"] += 1
        else:
            # Strict order: once an item does not fit, no later item may
            # jump ahead of it into the queue; the rest are reserves.
            filling = False
            if len(reserves) < reserve_count:
                reserves.append(item)
    return {
        "queue": queue,
        "reserves": reserves,
        "budget_min": round(budget, 1),
        "queue_min": round(total, 1),
        "estimated_drive_min": round(total / speed, 1) if speed else None,
        "duplicates": duplicates,
        "per_source": report,
    }


def _neg_date(iso):
    # Sort newest first inside a priority without reversing the priority.
    return tuple(-ord(c) for c in iso)


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    raw = sys.stdin.read() if argv[1] == "-" else open(argv[1], encoding="utf-8").read()
    try:
        data = json.loads(raw)
        result = build_queue(data.get("config", {}), data.get("candidates", []))
    except (json.JSONDecodeError, ValueError, AttributeError) as exc:
        print(f"invalid input: {exc}", file=sys.stderr)
        return 2
    json.dump(result, sys.stdout, ensure_ascii=False, indent=1)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
