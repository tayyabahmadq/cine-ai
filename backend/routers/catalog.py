"""Catalog browsing, search and taxonomy endpoints."""
from __future__ import annotations

from collections import Counter

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Movie
from ..schemas import CatalogOut, MovieOut

router = APIRouter(prefix="/api", tags=["catalog"])


def _all_movies(db: Session) -> list[Movie]:
    return list(db.scalars(select(Movie)))


def _norm(text: str) -> str:
    return " ".join("".join(c if c.isalnum() else " " for c in text.lower()).split())


@router.get("/catalog", response_model=CatalogOut)
def catalog(
    q: str | None = None,
    genre: str | None = None,
    mood: str | None = None,
    type_: str | None = Query(default=None, alias="type"),
    decade: int | None = None,
    sort: str = "rating",
    limit: int = Query(default=48, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    rows = _all_movies(db)
    if q:
        needle = _norm(q)
        rows = [
            m for m in rows
            if needle in _norm(" ".join([
                m.title, m.director, " ".join(m.genres), " ".join(m.themes), " ".join(m.cast)
            ]))
        ]
    if genre:
        rows = [m for m in rows if genre in m.genres]
    if mood:
        rows = [m for m in rows if mood in m.mood]
    if type_:
        rows = [m for m in rows if m.type == type_]
    if decade is not None:
        rows = [m for m in rows if (m.year // 10) * 10 == decade]

    sorters = {
        "rating": lambda m: m.rating,
        "votes": lambda m: m.votes,
        "new": lambda m: m.year,
        "old": lambda m: -m.year,
        "az": lambda m: _norm(m.title),
    }
    rows.sort(key=sorters.get(sort, sorters["rating"]), reverse=sort not in ("old", "az"))
    total = len(rows)
    page = rows[offset: offset + limit]
    return CatalogOut(
        total=total,
        limit=limit,
        offset=offset,
        items=[MovieOut.model_validate(m) for m in page],
    )


@router.get("/search")
def search(q: str = Query(min_length=1), limit: int = Query(default=12, ge=1, le=50), db: Session = Depends(get_db)):
    needle = _norm(q)
    ranked = []
    for movie in _all_movies(db):
        title = _norm(movie.title)
        score = 3 if title == needle else 2 if needle in title else 1 if needle in _norm(" ".join(movie.cast + movie.genres)) else 0
        if score:
            ranked.append((score, movie.rating, movie))
    ranked.sort(key=lambda row: (row[0], row[1]), reverse=True)
    return {"query": q, "results": [MovieOut.model_validate(row[2]) for row in ranked[:limit]]}


@router.get("/movies/{movie_id}", response_model=MovieOut)
def get_movie(movie_id: str, db: Session = Depends(get_db)):
    movie = db.get(Movie, movie_id)
    if movie is None:
        raise HTTPException(status_code=404, detail="Title not found")
    return MovieOut.model_validate(movie)


@router.get("/genres")
def genres(db: Session = Depends(get_db)):
    counts: Counter = Counter()
    for movie in _all_movies(db):
        counts.update(movie.genres)
    return {"genres": [{"name": name, "count": count} for name, count in counts.most_common()]}


@router.get("/moods")
def moods(db: Session = Depends(get_db)):
    counts: Counter = Counter()
    for movie in _all_movies(db):
        counts.update(movie.mood)
    return {"moods": [{"name": name, "count": count} for name, count in counts.most_common()]}
