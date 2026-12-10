"""Seed the SQLite database from the committed static artifacts.

The offline pipeline remains the source of truth. This loader simply mirrors
those JSON files into relational tables so the API can query, filter and join
without re-reading megabytes of JSON on every request.

Usage:
    python -m backend.seed            # seed if empty
    python -m backend.seed --force    # replace all seeded rows
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from sqlalchemy import select

from .config import CATALOG_PATH, MODEL_PATH, SIMILARITY_PATH
from .db import Base, SessionLocal, engine
from .models import ModelMeta, Movie, Similarity


def _read(path: Path):
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def create_tables() -> None:
    Base.metadata.create_all(bind=engine)


def seed(force: bool = False) -> dict:
    create_tables()
    movies_payload = _read(Path(__file__).resolve().parents[1] / "public" / "data" / "movies.json")
    similarity = _read(SIMILARITY_PATH)
    model = _read(MODEL_PATH)
    catalog = _read(CATALOG_PATH)

    imdb_by_id = {m["id"]: m.get("imdbId", "") for m in catalog}

    stats = {"movies": 0, "similarities": 0, "model_keys": 0}
    with SessionLocal() as db:
        if db.scalar(select(Movie).limit(1)) is not None and not force:
            return {"skipped": True, **stats}

        if force:
            db.query(Similarity).delete()
            db.query(ModelMeta).delete()
            db.query(Movie).delete()
            db.commit()

        for item in movies_payload:
            db.merge(
                Movie(
                    id=item["id"],
                    title=item["title"],
                    year=int(item.get("year", 0)),
                    type=item.get("type", "movie"),
                    genres=item.get("genres", []),
                    mood=item.get("mood", []),
                    tone=item.get("tone", []),
                    themes=item.get("themes", []),
                    plot=item.get("plot", ""),
                    rating=float(item.get("rating", 0)),
                    votes=int(item.get("ratingCount") or item.get("votes") or 0),
                    runtime=int(item.get("runtime", 0)),
                    director=item.get("director", ""),
                    cast=item.get("cast", []),
                    language=item.get("language", ""),
                    poster=item.get("poster", ""),
                    imdb_id=imdb_by_id.get(item["id"], ""),
                    studio=item.get("studio", ""),
                    popularity=float(item.get("popularity", 0)),
                    latent=item.get("latent", []),
                    rating_distribution=item.get("ratingDistribution", []),
                )
            )
        db.commit()
        stats["movies"] = len(movies_payload)

        for movie_id, rows in similarity.items():
            for rank, row in enumerate(rows, 1):
                db.merge(
                    Similarity(
                        movie_id=movie_id,
                        neighbor_id=row["id"],
                        rank=rank,
                        match_pct=int(row.get("matchPct", 0)),
                        cosine=float(row.get("cosine", 0)),
                        latent_cosine=float(row.get("latentCosine", 0)),
                        blend=float(row.get("blend", 0)),
                        story_score=float(row.get("storyScore", 0)),
                        latent_score=float(row.get("latentScore", 0)),
                        reasons=row.get("reasons", []),
                    )
                )
        db.commit()
        stats["similarities"] = sum(len(rows) for rows in similarity.values())

        for key, value in model.items():
            db.merge(ModelMeta(key=key, value=value))
        db.commit()
        stats["model_keys"] = len(model)
    return stats


if __name__ == "__main__":
    args = set(sys.argv[1:])
    print(json.dumps(seed(force="--force" in args), indent=2))
