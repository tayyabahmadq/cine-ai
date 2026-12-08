#!/usr/bin/env python3
"""Repair thin Wikipedia-derived entries in enriched_extra.json.

Uses one Wikipedia search request per weak title (snippet contains both a
usable plot line and, usually, the director), so it stays well within polite
rate limits. Usage: python tools/repair_metadata.py
"""
from __future__ import annotations

import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.enrich_catalog import derive  # noqa: E402

PATH = ROOT / "data" / "enriched_extra.json"
UA = "CineAI-College-Project/2.1 (educational recommender; metadata repair)"


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return r.read().decode("utf-8", "replace")
        except Exception:
            time.sleep(0.5 * (attempt + 1))
    return ""


def weak(movie: dict) -> bool:
    return (not movie.get("plot") or "celebrated title" in movie["plot"]
            or movie.get("director") in ("Various directors", "")
            or bool(re.search(r" in | and its |franchise", movie.get("director", ""))))


def main() -> None:
    rows = json.loads(PATH.read_text(encoding="utf-8"))
    targets = [m for m in rows if weak(m)]
    print(f"Repairing {len(targets)} of {len(rows)} entries …", flush=True)
    fixed_plot = fixed_director = 0
    for n, movie in enumerate(targets, 1):
        term = f'"{movie["title"]}" {movie["year"]} film'
        url = "https://en.wikipedia.org/w/api.php?action=query&list=search&format=json&srlimit=3&srsearch=" + urllib.parse.quote(term)
        raw = fetch(url)
        if not raw:
            continue
        try:
            hits = json.loads(raw).get("query", {}).get("search", [])
        except json.JSONDecodeError:
            continue
        if not hits:
            continue
        snippet = html.unescape(re.sub(r"<[^>]+>", "", hits[0].get("snippet", "")))
        snippet = re.sub(r"\s+", " ", snippet).strip()
        if snippet and ("celebrated title" in movie["plot"] or not movie["plot"]):
            sentences = re.split(r"(?<=[.!?]) +", snippet)
            plot = " ".join(sentences[:2])
            if len(plot) < 90 and len(sentences) > 2:
                plot = " ".join(sentences[:3])
            if len(plot) > 460:
                plot = plot[:457].rsplit(" ", 1)[0] + "…"
            if len(plot) > 80:
                movie["plot"] = plot
                fixed_plot += 1
        director = ""
        for text in (snippet, hits[0].get("title", "")):
            match = re.search(r"\bdirected by\s+([A-Z][A-Za-zÀ-ÿ' .-]{2,60})", text)
            if match:
                director = re.split(r",| in | who | and |\.|$", match.group(1))[0].strip()
                break
            match = re.search(r"\b(?:film|series) by\s+([A-Z][A-Za-zÀ-ÿ' .-]{2,60})", text)
            if match:
                director = re.split(r",| in | who | and |\.|$", match.group(1))[0].strip()
                break
        if director and len(director) < 45:
            movie["director"] = director
            fixed_director += 1
        themes, tone, mood = derive(movie["genres"], movie["plot"], movie["title"])
        movie["themes"], movie["tone"], movie["mood"] = themes, tone, mood
        time.sleep(0.08)
        if n % 50 == 0:
            print(f"  {n}/{len(targets)}", flush=True)
    PATH.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Done: {fixed_plot} plots, {fixed_director} directors repaired", flush=True)


if __name__ == "__main__":
    main()
