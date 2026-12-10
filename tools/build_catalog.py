"""Merge the original Cine AI catalog with the expanded online directory.

Usage (from the repo root):
    python tools/build_catalog.py

Reads:
    catalog_data.py       original 100 titles (committed in the first commit)
    data/new_titles.py    curated directory expansion

Writes:
    data/catalog.json     single source of truth for the static site + pipeline
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from catalog_data import MOVIES as ORIGINAL_TITLES  # noqa: E402
from data.new_titles import NEW_TITLES  # noqa: E402
try:
    from data.more_titles import MORE_TITLES  # noqa: E402
except Exception:
    MORE_TITLES = []
try:
    from data.hollywood_2020_plus import HOLLYWOOD_TITLES  # noqa: E402
except Exception:
    HOLLYWOOD_TITLES = []
try:
    from data.more_series_movies import MORE_SERIES_MOVIES  # noqa: E402
except Exception:
    MORE_SERIES_MOVIES = []

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
ENRICHED_PATH = DATA_DIR / "enriched_extra.json"
POSTER_OVERRIDES = DATA_DIR / "poster_overrides.json"

REQUIRED = {
    "id", "title", "year", "type", "genres", "mood", "tone",
    "themes", "plot", "rating", "runtime", "director", "cast", "language",
}

# Lightweight metadata enrichment: known animation studios give the story
# vectors a "Pixar / Disney / DreamWorks" signal, so franchise cousins surface.
STUDIOS = {
    "pixar": {
        "toy-story", "toy-story-2", "toy-story-3", "toy-story-4", "monsters-inc",
        "a-bugs-life", "finding-nemo", "finding-dory", "the-incredibles",
        "ratatouille", "up", "wall-e", "coco", "inside-out", "inside-out-2",
        "soul", "the-good-dinosaur",
    },
    "disney": {
        "spirited-away", "frozen", "zootopia", "tangled", "moana", "the-lion-king",
        "aladdin", "beauty-and-the-beast",
    },
    "dreamworks": {"shrek", "shrek-2", "how-to-train-your-dragon"},
}


def clean(movie: dict) -> dict:
    out = dict(movie)
    for key in ("themes", "tone", "genres", "mood", "cast"):
        out[key] = [str(x).strip() for x in out[key] if str(x).strip()]
    out["genres"] = ["Sports" if g == "Sport" else g for g in out["genres"]]
    out["title"] = out["title"].strip()
    plot = str(out["plot"]).strip()
    if not plot or "celebrated title" in plot:
        kind = "series" if out.get("type") == "series" else "film"
        themes = ", ".join(out.get("themes", [])[:2]) or "a story worth telling"
        names = ", ".join(out.get("cast", [])[:2])
        by = f"directed by {out['director']}" if out.get("director") and out["director"] != "Various directors" else "from an international lineup of filmmakers"
        plot = (f"{out['title']} is a {out['year']} {kind} blending {', '.join(out.get('genres', [])[:3])}. "
                f"{by.capitalize()}, it follows {themes}" + (f" with {names}." if names else "."))
    out["plot"] = plot
    return out


def main() -> None:
    enriched = json.loads(ENRICHED_PATH.read_text(encoding="utf-8")) if ENRICHED_PATH.exists() else []
    poster_overrides = json.loads(POSTER_OVERRIDES.read_text(encoding="utf-8")) if POSTER_OVERRIDES.exists() else {}
    seen: dict[str, dict] = {}
    for movie in [*ORIGINAL_TITLES, *NEW_TITLES, *enriched, *MORE_TITLES, *HOLLYWOOD_TITLES, *MORE_SERIES_MOVIES]:
        missing = REQUIRED - set(movie)
        if missing:
            raise ValueError(f"{movie.get('id')}: missing fields {sorted(missing)}")
        item = clean(movie)
        studio = next((name for name, ids in STUDIOS.items() if item["id"] in ids), "")
        if studio:
            item["studio"] = studio
        if item["id"] in poster_overrides:
            item["poster"] = poster_overrides[item["id"]]
        if item["id"] in seen:
            continue  # keep first (usually richer/enriched) entry
        seen[item["id"]] = item

    catalog = list(seen.values())
    dest = ROOT / "data" / "catalog.json"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    movies = sum(1 for m in catalog if m["type"] == "movie")
    print(f"catalog.json: {len(catalog)} titles ({movies} movies, {len(catalog) - movies} series)")
    print("genres:", ", ".join(sorted({g for m in catalog for g in m["genres"]})))


if __name__ == "__main__":
    main()
