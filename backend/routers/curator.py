"""Grounded, deterministic curator — no LLM and no external API calls."""
from __future__ import annotations

import re

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import ModelMeta, Movie, Similarity
from ..schemas import CuratorIn

router = APIRouter(prefix="/api", tags=["curator"])


def _norm(text: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", text.lower()).split())


def _mentioned(text: str, movies: list[Movie]) -> Movie | None:
    haystack = f" {_norm(text)} "
    best = None
    for movie in movies:
        needle = f" {_norm(movie.title)} "
        if needle in haystack and (best is None or len(movie.title) > len(best.title)):
            best = movie
    if best:
        return best
    words = set(haystack.split())
    for movie in movies:
        parts = [w for w in _norm(movie.title).split() if len(w) > 3]
        if len(parts) > 1 and all(w in words for w in parts):
            return movie
    return None


@router.post("/curator")
def curator(payload: CuratorIn, db: Session = Depends(get_db)):
    text = payload.message
    q = _norm(text)
    words = set(q.split())
    movies = list(db.scalars(select(Movie)))
    meta = {row.key: row.value for row in db.scalars(select(ModelMeta))}
    title = _mentioned(text, movies)
    moods = meta.get("moodList", [])
    mood = next((m for m in moods if _norm(m) in words), None)
    similar = bool(words & {"similar", "like", "alike", "next", "more", "after"})

    if title and similar:
        neighbors = db.execute(
            select(Similarity, Movie)
            .join(Movie, Movie.id == Similarity.neighbor_id)
            .where(Similarity.movie_id == title.id)
            .order_by(Similarity.rank)
            .limit(4)
        ).all()
        lines = [
            f"{i}. {movie.title} ({movie.year}) — {sim.match_pct}% match, {sim.reasons[0] if sim.reasons else 'strong story overlap'}"
            for i, (sim, movie) in enumerate(neighbors, 1)
        ]
        answer = f"If you loved {title.title}, queue these next:\n\n" + "\n".join(lines)
    elif title:
        if words & {"director", "directed"}:
            answer = f"{title.title} ({title.year}) was directed by {title.director}, starring {', '.join(title.cast)}."
        elif words & {"cast", "stars", "starring"}:
            answer = f"{title.title} stars {', '.join(title.cast)}."
        elif words & {"runtime", "long", "minutes"}:
            answer = f"{title.title} runs about {title.runtime} {'minutes per episode' if title.type == 'series' else 'minutes'}."
        elif words & {"rating", "rated", "score"}:
            answer = f"{title.title} is rated {title.rating:.1f}/10 from {title.votes:,} votes. {title.plot}"
        elif words & {"genre", "mood", "vibe"}:
            answer = f"{title.title} is {', '.join(title.genres)} with {', '.join(title.mood).lower()} energy."
        else:
            answer = f"{title.title} ({title.year}) — {', '.join(title.genres)}, {title.type}, {title.rating:.1f}/10.\n\n{title.plot}"
    elif mood and (words & {"something", "anything", "movie", "movies", "series", "show", "watch", "tonight", "night", "mood", "vibe"}):
        def score(movie: Movie) -> float:
            fit = 1 if mood in movie.mood else 0
            return 0.5 * fit + 0.24 * (movie.rating / 10) + 0.16 * (movie.popularity / 100) + 0.1 * (len(movie.mood) / 3)
        picks = sorted(movies, key=score, reverse=True)[:4]
        answer = f"For a {mood.lower()} night:\n\n" + "\n".join(
            f"{i}. {m.title} ({m.year}) — {m.genres[0] if m.genres else 'Drama'}, {m.rating:.1f}/10, {round(50 + 49 * min(1, score(m)))}% fit"
            for i, m in enumerate(picks, 1)
        )
    else:
        genre = next((g for g in meta.get("genres", {}) if _norm(g) in words), None)
        if genre and (words & {"best", "top", "great", "good", "recommend"}):
            picks = sorted((m for m in movies if genre in m.genres), key=lambda m: m.rating, reverse=True)[:4]
            answer = f"The strongest {genre} titles:\n\n" + "\n".join(
                f"{i}. {m.title} ({m.year}) — {m.rating:.1f}/10" for i, m in enumerate(picks, 1)
            )
        elif words & {"together", "friend", "couple"}:
            answer = "Open Watch Together, pick two films you each love, and I'll score the whole library against both tastes."
        elif words & {"hi", "hello", "hey"}:
            answer = f"Hey! I know all {len(movies)} titles in the index — ask about a plot, a director, what to watch next, or a mood."
        elif words & {"help"} or "who are you" in q:
            answer = "Try:\n• What is RRR about?\n• Movies like Inception\n• Something for a dark night\n• Best Sci-Fi titles\n• Who directed Parasite?"
        else:
            answer = (
                f"I answer from the {len(movies)} indexed titles with no LLM and no external API. "
                "Ask “What is Severance about?”, “Movies like Inception”, or “Best mind-bending series”."
            )

    return {"answer": answer, "grounded": True, "source": "SQLite catalog + offline artifacts"}
