"""Authenticated personal state: My List, ratings, activity and blended picks."""
from __future__ import annotations

from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import get_current_user
from ..models import LikedTitle, Movie, QueryLog, Rating, Similarity, User
from ..schemas import MovieOut, QueryLogIn, RatingIn

router = APIRouter(prefix="/api/me", tags=["personal"])


def _assert_movie(db: Session, movie_id: str) -> None:
    if db.get(Movie, movie_id) is None:
        raise HTTPException(status_code=404, detail="Title not found")


@router.get("/list")
def my_list(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.execute(
        select(LikedTitle, Movie)
        .join(Movie, Movie.id == LikedTitle.movie_id)
        .where(LikedTitle.user_id == user.id)
        .order_by(LikedTitle.created_at.desc())
    ).all()
    return {"count": len(rows), "items": [MovieOut.model_validate(movie) for _, movie in rows]}


@router.post("/list/{movie_id}", status_code=status.HTTP_201_CREATED)
def add_to_list(movie_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    _assert_movie(db, movie_id)
    exists = db.scalar(select(LikedTitle).where(LikedTitle.user_id == user.id, LikedTitle.movie_id == movie_id))
    if not exists:
        db.add(LikedTitle(user_id=user.id, movie_id=movie_id))
        db.commit()
    return {"message": "Saved to My List", "movie_id": movie_id}


@router.delete("/list/{movie_id}")
def remove_from_list(movie_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    row = db.scalar(select(LikedTitle).where(LikedTitle.user_id == user.id, LikedTitle.movie_id == movie_id))
    if row:
        db.delete(row)
        db.commit()
    return {"message": "Removed from My List", "movie_id": movie_id}


@router.get("/recommendations")
def blended(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    liked = [row.movie_id for row in db.scalars(select(LikedTitle).where(LikedTitle.user_id == user.id))]
    if not liked:
        return {"count": 0, "items": [], "message": "Save a few titles first."}
    scores: dict[str, list[float]] = defaultdict(list)
    reasons: dict[str, list[str]] = {}
    for movie_id in liked:
        for row in db.scalars(select(Similarity).where(Similarity.movie_id == movie_id)):
            scores[row.neighbor_id].append(row.blend)
            reasons.setdefault(row.neighbor_id, row.reasons)
    skip = set(liked)
    ranked = [
        (sum(values) / len(values) / len(liked), movie_id)
        for movie_id, values in scores.items()
        if movie_id not in skip
    ]
    ranked.sort(reverse=True)
    items = []
    for score, movie_id in ranked[:18]:
        movie = db.get(Movie, movie_id)
        if movie:
            items.append({
                "movie": MovieOut.model_validate(movie),
                "match_pct": max(41, min(99, round(50 + 49 * score))),
                "reasons": reasons.get(movie_id, []),
            })
    return {"count": len(items), "liked": len(liked), "items": items}


@router.get("/ratings")
def my_ratings(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.execute(select(Rating, Movie).join(Movie, Movie.id == Rating.movie_id).where(Rating.user_id == user.id)).all()
    return {"count": len(rows), "items": [{"movie": MovieOut.model_validate(m), "score": r.score} for r, m in rows]}


@router.put("/ratings/{movie_id}")
def rate(movie_id: str, payload: RatingIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    _assert_movie(db, movie_id)
    row = db.scalar(select(Rating).where(Rating.user_id == user.id, Rating.movie_id == movie_id))
    if row:
        row.score = payload.score
    else:
        db.add(Rating(user_id=user.id, movie_id=movie_id, score=payload.score))
    db.commit()
    return {"movie_id": movie_id, "score": payload.score}


@router.delete("/ratings/{movie_id}")
def unrate(movie_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    row = db.scalar(select(Rating).where(Rating.user_id == user.id, Rating.movie_id == movie_id))
    if row:
        db.delete(row)
        db.commit()
    return {"message": "Rating removed", "movie_id": movie_id}


@router.get("/activity")
def activity(limit: int = 50, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.scalars(
        select(QueryLog).where(QueryLog.user_id == user.id).order_by(QueryLog.created_at.desc()).limit(limit)
    ).all()
    return {"count": len(rows), "items": [{"query": r.query, "matched": bool(r.matched), "at": str(r.created_at)} for r in rows]}


@router.post("/activity", status_code=status.HTTP_201_CREATED)
def log_activity(payload: QueryLogIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    db.add(QueryLog(user_id=user.id, query=payload.query, matched=int(payload.matched)))
    db.commit()
    return {"message": "Logged"}
