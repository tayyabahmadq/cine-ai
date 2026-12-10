"""Transparent model metrics and distributions."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import ModelMeta, Movie, Similarity

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


def _meta(db: Session) -> dict:
    return {row.key: row.value for row in db.scalars(select(ModelMeta))}


@router.get("")
def overview(db: Session = Depends(get_db)):
    meta = _meta(db)
    return {
        "name": meta.get("name", "Cine AI"),
        "catalog_size": meta.get("catalogSize", 0),
        "movies": meta.get("movies", 0),
        "series": meta.get("series", 0),
        "total_ratings": meta.get("totalRatings", 0),
        "genres": meta.get("genres", {}),
        "moods": meta.get("moods", {}),
        "mood_list": meta.get("moodList", []),
        "tfidf": meta.get("tfidf", {}),
        "factorization": meta.get("factorization", {}),
        "blend": meta.get("blend", {}),
        "notes": meta.get("notes", {}),
        "global_distribution": meta.get("globalDistribution", []),
        "trained_at": meta.get("trainedAt", ""),
    }


@router.get("/distribution")
def distribution(
    scope: str = Query(default="global", pattern="^(global|title)$"),
    movie_id: str | None = None,
    db: Session = Depends(get_db),
):
    if scope == "global":
        buckets = _meta(db).get("globalDistribution", [])
        total = sum(buckets)
        mean = sum(n * (i + 1) for i, n in enumerate(buckets)) / total if total else 0
        return {"scope": "global", "buckets": buckets, "total": total, "mean": round(mean, 3)}
    if not movie_id:
        raise HTTPException(status_code=400, detail="movie_id is required for title scope")
    movie = db.get(Movie, movie_id)
    if movie is None:
        raise HTTPException(status_code=404, detail="Title not found")
    buckets = movie.rating_distribution or []
    total = sum(buckets)
    return {
        "scope": "title",
        "movie": {"id": movie.id, "title": movie.title},
        "buckets": buckets,
        "total": total,
        "mean": round(movie.rating, 2),
    }


@router.get("/compare/{movie_id}")
def compare(movie_id: str, limit: int = Query(default=10, ge=1, le=50), db: Session = Depends(get_db)):
    if db.get(Movie, movie_id) is None:
        raise HTTPException(status_code=404, detail="Title not found")
    rows = db.execute(
        select(Similarity, Movie)
        .join(Movie, Movie.id == Similarity.neighbor_id)
        .where(Similarity.movie_id == movie_id)
        .order_by(Similarity.rank)
        .limit(limit)
    ).all()
    return {
        "seed": movie_id,
        "items": [
            {
                "id": movie.id,
                "title": movie.title,
                "match_pct": sim.match_pct,
                "cosine": sim.cosine,
                "latent": sim.latent_cosine,
                "blend": sim.blend,
                "story_score": sim.story_score,
                "latent_score": sim.latent_score,
            }
            for sim, movie in rows
        ],
    }
