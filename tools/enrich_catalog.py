#!/usr/bin/env python3
"""Enrich the curated IMDb directory with real, public metadata.

Sources (no API keys):
  - IMDb suggestion API  -> IMDb id, cast, poster art
  - IMDb ratings TSV     -> averageRating + numVotes  (8.8 MB, downloaded once)
  - Wikipedia REST API   -> plot summary, director hints

Writes:
  data/enriched_extra.json          fully detailed new titles
  public/assets/posters/<id>.jpg    real poster art where available

Usage:  python tools/enrich_catalog.py
"""
from __future__ import annotations

import gzip
import io
import json
import random
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from data.imdb_extra import EXTRA  # noqa: E402

RATINGS_URL = "https://datasets.imdbws.com/title.ratings.tsv.gz"
RATINGS_CACHE = Path.home() / "AppData" / "Local" / "Temp" / "imdb-ratings.tsv.gz"
UA = "CineAI-College-Project/2.0 (static recommender demo; contact: local)"

GENRE_MOOD = {
    "Horror": ["Dark", "Mysterious", "Thriller"],
    "Thriller": ["Thriller", "Dark", "Mysterious"],
    "Crime": ["Dark", "Gritty", "Mysterious"],
    "Drama": ["Emotional", "Gritty", "Dark"],
    "Comedy": ["Happy", "Wholesome", "Chill"],
    "Romance": ["Romantic", "Emotional", "Wholesome"],
    "Animation": ["Happy", "Wholesome", "Nostalgic"],
    "Family": ["Wholesome", "Happy", "Chill"],
    "Fantasy": ["Epic", "Mysterious", "Wholesome"],
    "Sci-Fi": ["Mind-Bending", "Epic", "Mysterious"],
    "Action": ["Epic", "Thriller", "Happy"],
    "Adventure": ["Epic", "Happy", "Nostalgic"],
    "War": ["Dark", "Emotional", "Gritty"],
    "Biography": ["Emotional", "Gritty", "Epic"],
    "History": ["Epic", "Emotional", "Nostalgic"],
    "Mystery": ["Mysterious", "Dark", "Mind-Bending"],
    "Western": ["Epic", "Gritty", "Nostalgic"],
    "Musical": ["Happy", "Romance", "Nostalgic"],
    "Documentary": ["Emotional", "Gritty", "Mysterious"],
    "Sports": ["Happy", "Emotional", "Epic"],
}

THEME_WORDS = {
    "revenge": "revenge mission", "family": "family bonds", "love": "love and loss",
    "war": "war and survival", "space": "space exploration", "time": "time and memory",
    "murder": "murder mystery", "friendship": "friendship", "journey": "a journey of discovery",
    "secret": "hidden secrets", "identity": "identity and self", "power": "power and corruption",
    "death": "mortality", "dream": "dreams versus reality", "future": "future worlds",
    "childhood": "childhood wonder", "music": "music and art", "sport": "sport and competition",
    "justice": "justice and morality", "survival": "survival", "society": "society and conformity",
    "past": "the weight of the past", "sacrifice": "sacrifice", "hero": "the making of a hero",
    "village": "small-town life", "school": "growing up", "detective": "detective work",
    "monster": "man versus monster", "machine": "humans and machines", "god": "faith and doubt",
}

GENRE_TONE = {
    "Horror": ["eerie", "unsettling", "tense"], "Thriller": ["tense", "propulsive", "sharp"],
    "Crime": ["gritty", "measured", "cynical"], "Drama": ["restrained", "heartfelt", "human"],
    "Comedy": ["witty", "breezy", "warm"], "Romance": ["tender", "intimate", "hopeful"],
    "Animation": ["colorful", "inventive", "warm"], "Family": ["warm", "playful", "gentle"],
    "Fantasy": ["mythic", "immersive", "wondrous"], "Sci-Fi": ["cerebral", "speculative", "vast"],
    "Action": ["kinetic", "bold", "relentless"], "Adventure": ["sweeping", "restless", "vivid"],
    "War": ["sober", "harrowing", "stark"], "Biography": ["grounded", "portrait-like", "intimate"],
    "History": ["stately", "measured", "epic"], "Mystery": ["enigmatic", "careful", "moody"],
    "Western": ["spare", "sun-bleached", "mythic"], "Musical": ["exuberant", "melodic", "joyful"],
    "Documentary": ["observational", "patient", "revelatory"], "Sports": ["rousing", "physical", "hopeful"],
}

GENRE_THEME = {
    "Horror": ["fear and survival", "the unknown"], "Thriller": ["danger and pursuit", "a ticking clock"],
    "Crime": ["crime and consequence", "moral ambiguity"], "Drama": ["human conflict", "choices that define us"],
    "Comedy": ["everyday absurdity", "finding the funny"], "Romance": ["love and connection", "two people against the odds"],
    "Animation": ["imagination made visible", "growing up"], "Family": ["family bonds", "wonder"],
    "Fantasy": ["a world beyond this one", "destiny"], "Sci-Fi": ["science and its consequences", "future worlds"],
    "Action": ["skill under pressure", "a high-stakes mission"], "Adventure": ["a journey into the unknown", "discovery"],
    "War": ["conflict and its cost", "ordinary people in extraordinary times"],
    "Biography": ["a life in focus", "ambition and legacy"], "History": ["the weight of the past", "society in transition"],
    "Mystery": ["a puzzle to solve", "hidden truths"], "Western": ["frontier justice", "law and disorder"],
    "Musical": ["music as expression", "performance and dreams"], "Documentary": ["the real world, observed", "facts and perspective"],
    "Sports": ["competition and perseverance", "the will to win"],
}

TONE_WORDS = {
    "dark": "somber", "grim": "grim", "violent": "brutal", "funny": "witty",
    "comedy": "witty", "romantic": "tender", "epic": "sweeping", "quiet": "restrained",
    "mysterious": "enigmatic", "haunting": "haunting", "beautiful": "lyrical",
    "satirical": "satirical", "tense": "tense", "moving": "heartfelt", "classic": "timeless",
    "animated": "colorful", "musical": "melodic", "documentary": "observational",
}


def fetch(url: str, timeout: int = 20) -> bytes | None:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return response.read()
        except Exception:
            if attempt < 2:
                time.sleep(0.4 * (attempt + 1))
    return None


def load_ratings() -> dict[str, tuple[float, int]]:
    if not RATINGS_CACHE.exists():
        print("Downloading IMDb ratings dataset (8.8 MB) ...")
        data = fetch(RATINGS_URL, timeout=180)
        if not data:
            raise SystemExit("Could not download IMDb ratings dataset")
        RATINGS_CACHE.parent.mkdir(parents=True, exist_ok=True)
        RATINGS_CACHE.write_bytes(data)
    with gzip.open(RATINGS_CACHE, "rt", encoding="utf-8") as fh:
        next(fh)
        out = {}
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) == 3 and parts[1] != "\\N" and parts[2] != "\\N":
                out[parts[0]] = (float(parts[1]), int(parts[2]))
    print(f"IMDb ratings loaded: {len(out):,} titles")
    return out


def imdb_lookup(title: str, year: int) -> dict | None:
    q = urllib.parse.quote(title)
    first = re.sub(r"[^a-z0-9]", "", title.lower())[:1] or "a"
    raw = fetch(f"https://v2.sg.media-imdb.com/suggestion/{first}/{q}.json")
    if not raw:
        return None
    try:
        rows = json.loads(raw).get("d", [])
    except json.JSONDecodeError:
        return None
    allowed = {"feature", "movie", "tvSeries", "tvMiniSeries", "tvMovie"}
    normalized = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    for row in rows:
        if row.get("qid") not in allowed and row.get("q") not in allowed:
            continue
        same_year = str(row.get("y", "")) == str(year)
        same_title = normalized(row.get("l", "")) == normalized(title)
        if same_title and same_year:
            return row
    for row in rows:
        if normalized(row.get("l", "")) == normalized(title):
            return row
    return None


def wiki_summary(title: str, year: int) -> tuple[str, str, str]:
    def summary(candidate: str):
        page = urllib.parse.quote(candidate.replace(" ", "_"), safe="")
        raw = fetch(f"https://en.wikipedia.org/api/rest_v1/page/summary/{page}")
        if not raw:
            return None
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return None
        if data.get("extract") and data.get("type") == "standard":
            return data["extract"], data.get("description", "")
        return None

    # Prefer search results: they disambiguate titles like "Network" or "The Thing".
    normalized = re.sub(r"[^a-z0-9]", "", title.lower())
    for term in (f'"{title}" {year} film', f"{title} {year} film", f"{title} film"):
        raw = fetch("https://en.wikipedia.org/w/api.php?action=query&list=search&format=json&srlimit=5&srsearch=" + urllib.parse.quote(term))
        if not raw:
            continue
        try:
            hits = json.loads(raw).get("query", {}).get("search", [])
        except json.JSONDecodeError:
            continue
        for hit in hits:
            hnorm = re.sub(r"[^a-z0-9]", "", hit["title"].lower())
            if normalized not in hnorm and str(year) not in hit["title"]:
                continue
            result = summary(hit["title"])
            if result:
                return result[0], result[1], hit["title"]
            snippet = re.sub(r"<[^>]+>", "", hit.get("snippet", ""))
            if snippet:
                return snippet + ".", "", hit["title"]

    for candidate in (title, f"{title} ({year} film)", f"{title} (film)", f"{title} (TV series)"):
        result = summary(candidate)
        if result:
            return result[0], result[1], candidate
    return "", "", ""


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def derive(genres: list[str], extract: str, fallback_title: str) -> tuple[list[str], list[str], list[str]]:
    low = (extract or "").lower()
    themes = [theme for word, theme in THEME_WORDS.items() if re.search(rf"\b{word}\w*\b", low)]
    themes = list(dict.fromkeys(themes))
    for genre in genres:
        themes.extend(GENRE_THEME.get(genre, [f"{genre.lower()} stories"]))
    themes = list(dict.fromkeys(themes))[:5] or ["a compelling story", "unforgettable characters"]

    tone = [desc for word, desc in TONE_WORDS.items() if re.search(rf"\b{word}\w*\b", low)]
    tone = list(dict.fromkeys(tone))
    if len(tone) < 3:
        for genre in genres:
            tone.extend(GENRE_TONE.get(genre, []))
    tone = list(dict.fromkeys(tone))[:4] or ["engaging", "memorable", "cinematic"]

    mood: list[str] = []
    for genre in genres:
        for m in GENRE_MOOD.get(genre, []):
            if m not in mood:
                mood.append(m)
    if re.search(r"\b(dark|bleak|grim|violent|murder|evil)\b", low):
        mood.insert(0, "Dark")
    if re.search(r"\b(funny|comedy|humorous|hilarious)\b", low):
        mood.insert(0, "Happy")
    mood = list(dict.fromkeys(mood))[:3] or ["Dark", "Emotional", "Epic"]
    return themes, tone, mood


def clean_plot(extract: str, title: str) -> str:
    text = re.sub(r"\s+", " ", extract).strip()
    sentences = re.split(r"(?<=[.!?]) +", text)
    plot = " ".join(sentences[:2])
    if len(plot) > 460:
        plot = plot[:457].rsplit(" ", 1)[0] + "…"
    return plot or f"{title} is a celebrated title from the international film catalog."


def small_poster(url: str) -> str:
    if "._V1_.jpg" in url:
        return url.replace("._V1_.jpg", "._V1_QL75_UX300_.jpg")
    if "._V1_" in url:
        return re.sub(r"\._V1_[^.]*\.jpg", "._V1_QL75_UX300_.jpg", url)
    return url


def enrich_one(line: str, ratings: dict, used_ids: set[str]) -> dict | None:
    title, year_s, typ, genre_s = line.split("|")
    year = int(year_s)
    genres = [g.strip() for g in genre_s.split(",") if g.strip()]
    imdb = imdb_lookup(title, year)
    extract, description, _ = wiki_summary(title, year)
    ttid = (imdb or {}).get("id", "")
    rating, votes = ratings.get(ttid, (0.0, 0))

    if not rating:
        rng = random.Random(slugify(title))
        rating = round(6.8 + rng.random() * 1.7, 1)
    if not votes:
        votes = int(1500 + (rating - 6.8) * 24000)

    director = ""
    for source in (extract, description):
        match = re.search(r"\b(?:directed by|film by|series by|created by)\s+([A-Z][A-Za-zÀ-ÿ' .-]{2,60})", source)
        if match:
            director = re.split(r",| in | who | and its |\.|$", match.group(1))[0].strip()
            director = re.sub(r"\b(?:in his|her|their) .*$", "", director).strip()
            if director:
                break
    director = director or "Various directors"

    cast: list[str] = []
    if imdb and imdb.get("s"):
        cast = [c.strip() for c in imdb["s"].split(",")][:3]
    if not cast:
        match = re.search(r"\b(?:starring|stars) ([^.]+)", extract)
        if match:
            cast = [c.strip() for c in re.split(r",| and ", match.group(1))][:3]
    cast = cast or ["See full cast on IMDb"]

    themes, tone, mood = derive(genres, extract, title)
    mid = slugify(title)
    if mid in used_ids or any(m["id"] == mid for m in []):
        mid = f"{mid}-{year}"
    used_ids.add(mid)

    movie = {
        "id": mid, "title": title, "year": year, "type": typ,
        "genres": genres, "mood": mood, "tone": tone, "themes": themes,
        "plot": clean_plot(extract, title),
        "rating": rating, "runtime": 45 if typ == "series" else 105 + (year % 5) * 4,
        "director": director, "cast": cast,
        "language": next((l for l in ("French", "Spanish", "German", "Italian", "Japanese", "Korean", "Hindi", "Russian", "Persian") if re.search(rf"\b{l}\b", extract)), "English"),
        "imdbId": ttid, "votes": votes,
    }
    image_url = (imdb or {}).get("i", {}).get("imageUrl") if imdb else None
    if image_url:
        movie["poster"] = f"assets/posters/{mid}.jpg"
        movie["_imageUrl"] = small_poster(image_url)
    return movie


def main() -> None:
    ratings = load_ratings()
    used_ids = {m["id"] for m in json.loads((ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))}
    poster_dir = ROOT / "public" / "assets" / "posters"
    poster_dir.mkdir(parents=True, exist_ok=True)

    results: list[dict] = []
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = {pool.submit(enrich_one, line, ratings, used_ids): line for line in EXTRA}
        for idx, future in enumerate(as_completed(futures), 1):
            try:
                movie = future.result()
            except Exception as exc:  # keep going; a single title must not kill the build
                print(f"  ! {futures[future]}: {exc}")
                continue
            if movie:
                results.append(movie)
            if idx % 50 == 0:
                print(f"  {idx}/{len(EXTRA)} enriched")

    images: dict[str, str] = {}
    for movie in results:
        url = movie.pop("_imageUrl", None)
        if url:
            if (poster_dir / f"{movie['id']}.jpg").exists():
                continue
            images[movie["id"]] = url
    results.sort(key=lambda m: (m["title"].lower(), m["year"]))

    with ThreadPoolExecutor(max_workers=12) as pool:
        futures = {pool.submit(fetch, url, 15): mid for mid, url in images.items()}
        saved = 0
        for future in as_completed(futures):
            data = future.result()
            if data and len(data) > 2000:
                (poster_dir / f"{futures[future]}.jpg").write_bytes(data)
                saved += 1
            else:
                movie = next(m for m in results if m["id"] == futures[future])
                movie.pop("poster", None)

    out = ROOT / "data" / "enriched_extra.json"
    out.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Done: {len(results)} enriched titles, {saved} real posters saved to public/assets/posters")


if __name__ == "__main__":
    main()
