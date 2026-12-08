#!/usr/bin/env python3
"""Fetch real IMDb poster art for the original 166 curated titles.

Writes data/poster_overrides.json; build_catalog.py applies it on rebuild.
Usage: python tools/fetch_original_posters.py
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UA = "CineAI-College-Project/2.1 (static recommender demo)"


def fetch(url: str) -> bytes | None:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read()
        except Exception:
            time.sleep(0.3 * (attempt + 1))
    return None


def job(movie: dict) -> tuple[str, str] | None:
    title, year = movie["title"], movie["year"]
    q = urllib.parse.quote(title)
    first = re.sub(r"[^a-z0-9]", "", title.lower())[:1] or "a"
    raw = fetch(f"https://v2.sg.media-imdb.com/suggestion/{first}/{q}.json")
    if not raw:
        return None
    try:
        rows = json.loads(raw).get("d", [])
    except json.JSONDecodeError:
        return None
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    allowed = {"feature", "movie", "tvSeries", "tvMiniSeries", "tvMovie"}
    chosen = next((r for r in rows if r.get("qid") in allowed and norm(r.get("l", "")) == norm(title) and str(r.get("y")) == str(year)), None)
    chosen = chosen or next((r for r in rows if norm(r.get("l", "")) == norm(title)), None)
    if not chosen:
        return None
    url = chosen.get("i", {}).get("imageUrl", "")
    if not url:
        return None
    url = url.replace("._V1_.jpg", "._V1_QL75_UX300_.jpg")
    data = fetch(url)
    mid = movie["id"]
    if data and len(data) > 2000:
        (ROOT / "public" / "assets" / "posters" / f"{mid}.jpg").write_bytes(data)
        return mid, f"assets/posters/{mid}.jpg"
    return None


def main() -> None:
    catalog = json.loads((ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))
    targets = [m for m in catalog if not m.get("poster") or m["poster"].endswith(".svg")]
    overrides = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = {pool.submit(job, m): m["id"] for m in targets}
        for fut in as_completed(futures):
            try:
                result = fut.result()
            except Exception:
                result = None
            if result:
                overrides[result[0]] = result[1]
    out = ROOT / "data" / "poster_overrides.json"
    out.write_text(json.dumps(overrides, indent=2) + "\n", encoding="utf-8")
    print(f"Real posters for {len(overrides)}/{len(targets)} original titles")


if __name__ == "__main__":
    main()
