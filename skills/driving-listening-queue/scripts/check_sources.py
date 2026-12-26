#!/usr/bin/env python3
"""Fetch driving-listening candidates from the user's configured sources.

Configuration comes from the JSON file named by DRIVING_LISTENING_CONFIG
(or the first argument). Sources are never hard-coded here: each declares
platform, identifier, kind, priority and optional language, plan, topic
and backlog filters. The global language propagates to every source that
does not declare its own, and to the network headers. Read-only: never
starts playback, never edits the ledger.

Fallback chain: when a YouTube RSS feed fails and the source declares a
channel handle, the channel Shorts/Videos tabs are read instead of the
source going silent. Fallback items carry ``provenance:
"channel_tabs_fallback"``, ``date: null`` and ``age_text`` where the page
offers a relative age; a relative age is never converted into an invented
calendar date. Only when the fallback also fails is the source in error,
with both the primary and the fallback error declared.

Output: JSON, one entry per source with ``ok``, ``provenance``,
normalised ``candidates`` for build_queue.py, and the platform-shaped
``videos``/``episodes`` list for inspection. Titles and dates are never
invented; unknown values stay null and are declared downstream.

Usage: check_sources.py [config.json]
"""

import concurrent.futures
import math
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
MAX_FETCH_BYTES = 5_000_000
TAB_ITEM_CAP = 30


def _headers(language=None):
    headers = {"User-Agent": "Mozilla/5.0"}
    if language and re.fullmatch(r"[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*",
                                 str(language)):
        headers["Accept-Language"] = f"{language},{str(language).split('-')[0]};q=0.9"
    return headers


def fetch(url, timeout=20, language=None):
    with urllib.request.urlopen(
        urllib.request.Request(url, headers=_headers(language)), timeout=timeout
    ) as response:
        return response.read(MAX_FETCH_BYTES + 1)[:MAX_FETCH_BYTES]


def _language(source, config):
    return source.get("language") or config.get("language")


def youtube_rss(channel_id, language=None):
    last_error = None
    for attempt in range(3):
        try:
            data = fetch(
                "https://www.youtube.com/feeds/videos.xml?channel_id="
                + urllib.parse.quote(str(channel_id), safe=""),
                language=language,
            )
            if b"<!DOCTYPE" in data[:4096]:
                raise ValueError("feed declares a DOCTYPE; refusing entity expansion")
            root = ET.fromstring(data)
            items = []
            for entry in root.findall("a:entry", NS):
                published = entry.findtext("a:published", namespaces=NS) or ""
                video_id = entry.findtext("yt:videoId", namespaces=NS)
                title = entry.findtext("a:title", namespaces=NS)
                if video_id and title:
                    items.append({
                        "date": published[:10] or None,
                        "age_text": None,
                        "video_id": video_id,
                        "title": title,
                    })
            return items
        except Exception as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
    return {"error": last_error}


def video_meta(video_id, language=None):
    try:
        html = fetch(
            "https://www.youtube.com/watch?v="
            + urllib.parse.quote(str(video_id), safe=""),
            language=language,
        ).decode("utf-8", "ignore")
        match = re.search(r'"lengthSeconds":"(\d+)"', html)
        duration = int(match.group(1)) if match else None
        if f"https://www.youtube.com/shorts/{video_id}" in html:
            is_short = True
        elif duration is not None and duration > 180:
            is_short = False
        else:
            is_short = None
        return {"video_id": video_id, "duration_sec": duration,
                "is_short": is_short}
    except Exception as exc:
        return {"video_id": video_id, "duration_sec": None, "is_short": None,
                "error": f"{type(exc).__name__}: {exc}"}


def _walk(obj, key, found):
    stack = [(obj, 0)]
    while stack:
        current, depth = stack.pop()
        if depth > 60:
            continue
        if isinstance(current, dict):
            if key in current:
                found.append(current[key])
            stack.extend((v, depth + 1) for v in current.values())
        elif isinstance(current, list):
            stack.extend((v, depth + 1) for v in current)


def _clean_tab_title(text):
    # Accessibility text appends a view count in the page language; strip
    # a trailing ", <number> ..." segment without assuming one language.
    return re.split(r",\s*[\d.,]+\s*\S*(?:\s+\S+){0,3}$", text or "")[0].strip()


def youtube_tabs(handle, kind=None, language=None):
    """Read channel Shorts/Videos tabs, newest first, dates left absent."""
    handle = str(handle).strip()
    if "youtube.com/" in handle:
        handle = handle.rstrip("/").rsplit("/", 1)[-1]
    if not handle.startswith("@"):
        handle = "@" + handle
    if not re.fullmatch(r"@[A-Za-z0-9._-]{1,60}", handle):
        raise ValueError("channel handle has an unexpected shape")
    tabs = [("shorts", True), ("videos", False)]
    if kind == "long":
        tabs.reverse()
    items, seen, tab_errors = [], set(), []
    for tab, is_short in tabs:
        try:
            html = fetch(
                f"https://www.youtube.com/{urllib.parse.quote(handle, safe='@')}/{tab}",
                language=language,
            ).decode("utf-8", "ignore")
        except Exception as exc:
            tab_errors.append(f"{tab}: {type(exc).__name__}: {exc}")
            continue
        match = re.search(r"var ytInitialData = (\{.*?\});</script>", html, re.S)
        if not match:
            tab_errors.append(f"{tab}: page data not found")
            continue
        try:
            data = json.loads(match.group(1))
        except json.JSONDecodeError as exc:
            tab_errors.append(f"{tab}: {exc}")
            continue
        tab_items = []
        if is_short:
            found = []
            _walk(data, "shortsLockupViewModel", found)
            for entry in found:
                if not isinstance(entry, dict):
                    continue
                video_id = str(entry.get("entityId", "")).rsplit("-", 1)[-1]
                title = _clean_tab_title(str(entry.get("accessibilityText") or ""))
                if video_id and title and video_id not in seen:
                    seen.add(video_id)
                    tab_items.append({"date": None, "age_text": None,
                                      "video_id": video_id, "title": title,
                                      "is_short": True})
        else:
            found = []
            _walk(data, "lockupViewModel", found)
            for entry in found:
                if not isinstance(entry, dict):
                    continue
                video_id = entry.get("contentId")
                meta = entry.get("metadata") or {}
                if not isinstance(meta, dict):
                    continue
                meta = meta.get("lockupMetadataViewModel") or {}
                if not isinstance(meta, dict):
                    continue
                title_obj = meta.get("title") or {}
                title = title_obj.get("content") if isinstance(title_obj, dict) else None
                age = None
                try:
                    parts = meta["metadata"]["contentMetadataViewModel"][
                        "metadataRows"][0]["metadataParts"]
                    age = parts[-1]["text"]["content"]
                except (KeyError, IndexError, TypeError):
                    pass
                if video_id and title and video_id not in seen:
                    seen.add(video_id)
                    tab_items.append({"date": None, "age_text": age,
                                      "video_id": video_id, "title": title,
                                      "is_short": False})
        items.extend(tab_items[:TAB_ITEM_CAP])
    if not items:
        raise RuntimeError(
            "channel tabs returned no items"
            + (f" ({'; '.join(tab_errors)})" if tab_errors else "")
        )
    return items, tab_errors


def _youtube_candidates(source, config, videos, provenance):
    language = _language(source, config)
    candidates = []
    for video in videos:
        duration_sec = video.get("duration_sec")
        candidates.append({
            "id": video.get("video_id"),
            "video_id": video.get("video_id"),
            "source": source["name"],
            "priority": source.get("priority"),
            "platform": "youtube",
            "channel_id": source.get("channel_id"),
            "kind": "shorts" if video.get("is_short") is True
            else "long" if video.get("is_short") is False else None,
            "is_short": video.get("is_short"),
            "title": video.get("title"),
            "date": video.get("date"),
            "age_text": video.get("age_text"),
            "duration_min": round(duration_sec / 60, 2)
            if isinstance(duration_sec, (int, float)) and duration_sec > 0 else None,
            "language": None,
            "desired_language": language,
            "plan": source.get("plan"),
            "provenance": provenance,
            "url": "https://www.youtube.com/watch?v="
            + urllib.parse.quote(str(video.get("video_id")), safe=""),
        })
    return candidates


def youtube_source(source, config):
    language = _language(source, config)
    if not source.get("channel_id"):
        return {"ok": False, "error": "channel_id missing in configuration",
                "candidates": []}
    items = youtube_rss(source["channel_id"], language=language)
    provenance, primary_error = "rss", None
    if isinstance(items, dict):
        primary_error = items.get("error")
        if not source.get("handle"):
            return {"ok": False, "error": primary_error,
                    "fallback_error": "no channel handle configured for fallback",
                    "candidates": []}
        tab_errors = []
        try:
            items, tab_errors = youtube_tabs(
                source["handle"], kind=source.get("kind"), language=language)
            provenance = "channel_tabs_fallback"
        except Exception as exc:
            return {"ok": False, "error": primary_error,
                    "fallback_error": f"{type(exc).__name__}: {exc}",
                    "candidates": []}
    unique_ids = list(dict.fromkeys(i["video_id"] for i in items))
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        metas = {m["video_id"]: m for m in pool.map(
            lambda vid: video_meta(vid, language=language), unique_ids)}
    for item in items:
        meta = metas.get(item["video_id"], {})
        item["duration_sec"] = meta.get("duration_sec")
        if item.get("is_short") is None:
            item["is_short"] = meta.get("is_short")
    result = {
        "ok": True,
        "source": provenance,
        "provenance": provenance,
        "videos": items,
        "candidates": _youtube_candidates(source, config, items, provenance),
    }
    if primary_error:
        result["primary_error"] = primary_error
    if provenance == "channel_tabs_fallback" and tab_errors:
        result["tab_errors"] = tab_errors
        result["warnings"] = [
            "fallback recovered only part of the channel tabs; "
            "the failed tab is declared in tab_errors"
        ]
    meta_errors = [m["error"] for m in metas.values() if m.get("error")]
    if meta_errors:
        result.setdefault("warnings", []).append(
            f"{len(meta_errors)} item metadata lookup(s) failed; "
            "their duration/kind stay unknown")
    return result


def discover_spotify_binary(source, config):
    """Declared path first, then environment, then PATH lookup."""
    declared = source.get("spotify_api_bin") or config.get("spotify_api_bin")
    if declared:
        return declared
    from_env = os.environ.get("SPOTIFY_API_BIN")
    if from_env:
        return from_env
    return shutil.which("spotify-api")


def spotify_source(source, config):
    language = _language(source, config) or "en"
    if not source.get("show_uri"):
        return {"ok": False, "error": "show_uri missing in configuration",
                "candidates": []}
    if str(source["show_uri"]).startswith("-") or str(language).startswith("-"):
        return {"ok": False, "error": "show_uri/language must not look like flags",
                "candidates": []}
    binary = discover_spotify_binary(source, config)
    if not binary:
        return {"ok": False,
                "error": "spotify helper binary not found: declare "
                         "spotify_api_bin in configuration, set "
                         "SPOTIFY_API_BIN, or put spotify-api on PATH",
                "candidates": []}
    try:
        out = subprocess.run(
            [binary, "experience", "--id", source["show_uri"],
             "--language", language],
            capture_output=True, text=True, timeout=30,
        )
        if out.returncode != 0:
            raise RuntimeError(
                f"spotify helper exited {out.returncode}: "
                f"{(out.stderr or out.stdout).strip()[:300]}")
        if len(out.stdout) > MAX_FETCH_BYTES:
            raise RuntimeError("spotify helper output exceeds the size cap")
        data = json.loads(out.stdout)
        episodes = []
        for section in data.get("sections", []):
            if not isinstance(section, dict):
                continue
            for item in section.get("items", []):
                if not isinstance(item, dict) or not item.get("title"):
                    continue
                duration_ms = item.get("duration_ms")
                episodes.append({
                    "date": item.get("release_date") or None,
                    "title": item.get("title"),
                    "duration_min": round(duration_ms / 60000, 2)
                    if isinstance(duration_ms, (int, float))
                    and not isinstance(duration_ms, bool)
                    and math.isfinite(duration_ms) and duration_ms > 0
                    else None,
                    "completed": isinstance(item.get("traits"), list)
                    and "COMPLETED" in item["traits"],
                    "spotify_url": item.get("spotify_url"),
                    "spotify_uri": item.get("spotify_uri"),
                })
        episodes = episodes[:10]
        candidates = [{
            "id": ep.get("spotify_uri") or ep.get("spotify_url") or ep.get("title"),
            "source": source["name"],
            "priority": source.get("priority"),
            "platform": "spotify",
            "show_uri": source.get("show_uri"),
            "kind": source.get("kind") or "episodes",
            "title": ep.get("title"),
            "date": ep.get("date"),
            "age_text": None,
            "duration_min": ep.get("duration_min"),
            "language": None,
            "desired_language": language,
            "plan": source.get("plan"),
            "state": "confirmed" if ep.get("completed") else "unheard",
            "confirmed": bool(ep.get("completed")),
            "provenance": "spotify_helper",
            "url": ep.get("spotify_url"),
        } for ep in episodes]
        return {"ok": True, "source": "spotify_helper",
                "provenance": "spotify_helper",
                "episodes": episodes, "candidates": candidates}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}",
                "candidates": []}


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
        print("invalid configuration: expected an object with a sources list",
              file=sys.stderr)
        return 2
    sources = config.get("sources", [])
    if any(not isinstance(s, dict) or not s.get("name") for s in sources):
        print("invalid configuration: every source needs a name", file=sys.stderr)
        return 2
    names = [s["name"] for s in sources]
    if len(names) != len(set(names)):
        print("invalid configuration: duplicate source names", file=sys.stderr)
        return 2
    handlers = {"youtube": youtube_source, "spotify": spotify_source}
    result = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futures = {
            s["name"]: pool.submit(handlers[s["platform"]], s, config)
            for s in sources if s.get("platform") in handlers
        }
        for name, future in futures.items():
            try:
                result[name] = future.result()
            except Exception as exc:
                result[name] = {"ok": False,
                                "error": f"{type(exc).__name__}: {exc}",
                                "candidates": []}
    for source in sources:
        if source.get("platform") not in handlers:
            result[source["name"]] = {
                "ok": False,
                "error": f"unsupported platform: {source.get('platform')!r} "
                         "(declared manual or agent-checked path required)",
                "candidates": [],
            }
    json.dump(result, sys.stdout, ensure_ascii=False, indent=1)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
