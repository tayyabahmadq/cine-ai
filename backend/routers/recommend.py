"""Similarity, mood and watch-together recommendation endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import get_current_user
from ..models import Movie, Similarity, User
from ..schemas import MovieOut, PairIn, RecommendationOut

router = APIRouter(prefix="/api", tags=["recommendations"])


def _neighbors(db: Session, movie_id: str, limit: int) -> list[dict]:
    rows = db.execute(
        select(Similarity, Movie)
        .join(Movie, Movie.id == Similarity.neighbor_id)
        .where(Similarity.movie_id == movie_id)
        .order_by(Similarity.rank)
        .limit(limit)
    ).all()
    return [
        {
            "movie": MovieOut.model_validate(movie),
            "rank": sim.rank,
            "match_pct": sim.match_pct,
            "cosine": sim.cosine,
            "latent_cosine": sim.latent_cosine,
            "blend": sim.blend,
            "story_score": sim.story_score,
            "latent_score": sim.latent_score,
            "reasons": sim.reasons,
        }
        for sim, movie in rows
    ]


@router.get("/recommendations/{movie_id}")
def recommendations(
    movie_id: str,
    limit: int = Query(default=12, ge=1, le=50),
    db: Session = Depends(get_db),
):
    if db.get(Movie, movie_id) is None:
        raise HTTPException(status_code=404, detail="Title not found")
    return {
        "seed": movie_id,
        "count": limit,
        "source": "precomputed top-K similarity (offline TF-IDF + SGD blend)",
        "results": [RecommendationOut(**item) for item in _neighbors(db, movie_id, limit)],
    }


@router.get("/mood/{mood}")
def mood_picks(
    mood: str,
    limit: int = Query(default=18, ge=1, le=50),
    db: Session = Depends(get_db),
):
    movies = list(db.scalars(select(Movie)))

    def score(movie: Movie) -> float:
        fit = 1 if mood in movie.mood else 0
        return 0.5 * fit + 0.24 * (movie.rating / 10) + 0.16 * (movie.popularity / 100) + 0.1 * (len(movie.mood) / 3)

    ranked = sorted(movies, key=score, reverse=True)[:limit]
    return {
        "mood": mood,
        "results": [
            {
                "movie": MovieOut.model_validate(movie),
                "fit_pct": round(50 + 49 * min(1.0, score(movie))),
            }
            for movie in ranked
        ],
    }


@router.post("/pair")
def pair(payload: PairIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if payload.movie_a == payload.movie_b:
        raise HTTPException(status_code=400, detail="Pick two different titles")
    for movie_id in (payload.movie_a, payload.movie_b):
        if db.get(Movie, movie_id) is None:
            raise HTTPException(status_code=404, detail=f"Title {movie_id} not found")

    map_a = {row.neighbor_id: row.blend for row in db.scalars(select(Similarity).where(Similarity.movie_id == payload.movie_a))}
    map_b = {row.neighbor_id: row.blend for row in db.scalars(select(Similarity).where(Similarity.movie_id == payload.movie_b))}
    skip = {payload.movie_a, payload.movie_b}

    candidates = []
    for movie in db.scalars(select(Movie)):
        if movie.id in skip:
            continue
        x, y = map_a.get(movie.id, 0.1), map_b.get(movie.id, 0.1)
        value = min(x, y) * 0.65 + (x + y) / 2 * 0.35
        candidates.append((value, x, y, movie))
    candidates.sort(key=lambda row: row[0], reverse=True)

    return {
        "viewer_a": payload.movie_a,
        "viewer_b": payload.movie_b,
        "results": [
            {
                "movie": MovieOut.model_validate(movie),
                "match_pct": max(41, min(99, round(50 + 49 * value))),
                "viewer_a_score": round(x, 4),
                "viewer_b_score": round(y, 4),
            }
            for value, x, y, movie in candidates[:payload.limit]
        ],
    }
