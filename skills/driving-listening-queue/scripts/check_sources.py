#!/usr/bin/env python3
"""Fetch driving-listening candidates from the user's configured sources.

Configuration comes from the JSON file named by DRIVING_LISTENING_CONFIG
(or the first argument). Sources are never hard-coded here: each declares
platform, identifier, kind and priority. Read-only: never starts playback,
never edits the ledger. A failing source reports its error; titles and
dates are never invented.

Usage: check_sources.py [config.json]
Output: JSON, one entry per source with ok flag and candidate items.
"""
import concurrent.futures
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
HEADERS = {"User-Agent": "Mozilla/5.0"}


MAX_FETCH_BYTES = 5_000_000


def fetch(url, timeout=20):
    with urllib.request.urlopen(
        urllib.request.Request(url, headers=HEADERS), timeout=timeout
    ) as response:
        return response.read(MAX_FETCH_BYTES + 1)[:MAX_FETCH_BYTES]


def youtube_rss(channel_id):
    last_error = None
    for attempt in range(3):
        try:
            data = fetch(f"https://www.youtube.com/feeds/videos.xml?channel_id={urllib.parse.quote(str(channel_id), safe='')}")
            root = ET.fromstring(data)
            return [
                {
                    "date": e.findtext("a:published", namespaces=NS)[:10],
                    "video_id": e.findtext("yt:videoId", namespaces=NS),
                    "title": e.findtext("a:title", namespaces=NS),
                }
                for e in root.findall("a:entry", NS)
            ]
        except Exception as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            time.sleep(2 * (attempt + 1))
    return {"error": last_error}


def video_meta(video_id):
    try:
        html = fetch(f"https://www.youtube.com/watch?v={urllib.parse.quote(str(video_id), safe='')}").decode("utf-8", "ignore")
        match = re.search(r'"lengthSeconds":"(\d+)"', html)
        return {
            "video_id": video_id,
            "duration_sec": int(match.group(1)) if match else None,
            "is_short": f"/shorts/{video_id}" in html,
        }
    except Exception as exc:
        return {"video_id": video_id, "duration_sec": None, "is_short": None,
                "error": f"{type(exc).__name__}: {exc}"}


def youtube_source(source):
    if not source.get("channel_id"):
        return {"ok": False, "error": "channel_id missing in configuration"}
    items = youtube_rss(source["channel_id"])
    if isinstance(items, dict):
        return {"ok": False, "error": items.get("error")}
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        metas = {m["video_id"]: m for m in pool.map(video_meta, [i["video_id"] for i in items])}
    for item in items:
        meta = metas[item["video_id"]]
        item["duration_sec"] = meta.get("duration_sec")
        item["is_short"] = meta.get("is_short")
    return {"ok": True, "source": "rss", "videos": items}


def spotify_source(source):
    if not source.get("show_uri"):
        return {"ok": False, "error": "show_uri missing in configuration"}
    binary = os.environ.get("SPOTIFY_API_BIN")
    if not binary:
        return {"ok": False, "error": "SPOTIFY_API_BIN not configured"}
    try:
        out = subprocess.run(
            [binary, "experience", "--id", source["show_uri"],
             "--language", source.get("language", "en")],
            capture_output=True, text=True, timeout=30,
        )
        data = json.loads(out.stdout)
        episodes = []
        for section in data.get("sections", []):
            for item in section.get("items", []):
                episodes.append({
                    "date": item.get("release_date"),
                    "title": item.get("title"),
                    "duration_min": round(item.get("duration_ms", 0) / 60000, 1),
                    "completed": "COMPLETED" in item.get("traits", []),
                    "spotify_url": item.get("spotify_url"),
                    "spotify_uri": item.get("spotify_uri"),
                })
        return {"ok": True, "episodes": episodes[:10]}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def main(argv):
    path = argv[1] if len(argv) > 1 else os.environ.get("DRIVING_LISTENING_CONFIG")
    if not path:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        with open(path, encoding="utf-8") as f:
            config = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"invalid configuration: {exc}", file=sys.stderr)
        return 2
    if not isinstance(config, dict) or not isinstance(config.get("sources", []), list):
        print("invalid configuration: expected an object with a sources list", file=sys.stderr)
        return 2
    sources = [s for s in config.get("sources", []) if isinstance(s, dict)]
    if len(sources) != len(config.get("sources", [])):
        print("invalid configuration: every source must be an object", file=sys.stderr)
        return 2
    names = [s.get("name") for s in sources if isinstance(s, dict)]
    if len(names) != len(set(names)):
        print("invalid configuration: duplicate source names", file=sys.stderr)
        return 2
    handlers = {"youtube": youtube_source, "spotify": spotify_source}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futures = {
            s["name"]: pool.submit(handlers[s["platform"]], s)
            for s in sources if s.get("platform") in handlers
        }
        result = {}
        for name, future in futures.items():
            try:
                result[name] = future.result()
            except Exception as exc:
                result[name] = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    for source in sources:
        if source.get("platform") not in handlers:
            result[source["name"]] = {"ok": False, "error": "unsupported platform"}
    json.dump(result, sys.stdout, ensure_ascii=False, indent=1)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
