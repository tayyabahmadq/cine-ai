"""Database tables for users, catalog, similarities and personal state."""
from __future__ import annotations

from sqlalchemy import JSON, ForeignKey, Integer, String, Float, DateTime, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, index=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[str] = mapped_column(DateTime, server_default=func.now())

    likes: Mapped[list["LikedTitle"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    ratings: Mapped[list["Rating"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    pairings: Mapped[list["Pairing"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class Movie(Base):
    __tablename__ = "movies"

    id: Mapped[str] = mapped_column(String(120), primary_key=True)
    title: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    year: Mapped[int] = mapped_column(Integer, index=True)
    type: Mapped[str] = mapped_column(String(20), index=True)
    genres: Mapped[list] = mapped_column(JSON, default=list)
    mood: Mapped[list] = mapped_column(JSON, default=list)
    tone: Mapped[list] = mapped_column(JSON, default=list)
    themes: Mapped[list] = mapped_column(JSON, default=list)
    plot: Mapped[str] = mapped_column(String(2000), default="")
    rating: Mapped[float] = mapped_column(Float, default=0.0)
    votes: Mapped[int] = mapped_column(Integer, default=0)
    runtime: Mapped[int] = mapped_column(Integer, default=0)
    director: Mapped[str] = mapped_column(String(255), default="")
    cast: Mapped[list] = mapped_column(JSON, default=list)
    language: Mapped[str] = mapped_column(String(80), default="")
    poster: Mapped[str] = mapped_column(String(255), default="")
    imdb_id: Mapped[str] = mapped_column(String(40), default="")
    studio: Mapped[str] = mapped_column(String(80), default="")
    popularity: Mapped[float] = mapped_column(Float, default=0.0)
    latent: Mapped[list] = mapped_column(JSON, default=list)
    rating_distribution: Mapped[list] = mapped_column(JSON, default=list)


class Similarity(Base):
    __tablename__ = "similarities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    movie_id: Mapped[str] = mapped_column(String(120), ForeignKey("movies.id"), index=True, nullable=False)
    neighbor_id: Mapped[str] = mapped_column(String(120), ForeignKey("movies.id"), index=True, nullable=False)
    rank: Mapped[int] = mapped_column(Integer, default=0)
    match_pct: Mapped[int] = mapped_column(Integer, default=0)
    cosine: Mapped[float] = mapped_column(Float, default=0.0)
    latent_cosine: Mapped[float] = mapped_column(Float, default=0.0)
    blend: Mapped[float] = mapped_column(Float, default=0.0)
    story_score: Mapped[float] = mapped_column(Float, default=0.0)
    latent_score: Mapped[float] = mapped_column(Float, default=0.0)
    reasons: Mapped[list] = mapped_column(JSON, default=list)

    __table_args__ = (UniqueConstraint("movie_id", "neighbor_id", name="uq_similarity_pair"),)


class LikedTitle(Base):
    __tablename__ = "liked_titles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    movie_id: Mapped[str] = mapped_column(ForeignKey("movies.id"), index=True, nullable=False)
    created_at: Mapped[str] = mapped_column(DateTime, server_default=func.now())

    user: Mapped[User] = relationship(back_populates="likes")
    movie: Mapped[Movie] = relationship()

    __table_args__ = (UniqueConstraint("user_id", "movie_id", name="uq_user_like"),)


class Rating(Base):
    __tablename__ = "ratings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    movie_id: Mapped[str] = mapped_column(ForeignKey("movies.id"), index=True, nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[str] = mapped_column(DateTime, server_default=func.now())

    user: Mapped[User] = relationship(back_populates="ratings")
    movie: Mapped[Movie] = relationship()

    __table_args__ = (UniqueConstraint("user_id", "movie_id", name="uq_user_rating"),)


class Pairing(Base):
    __tablename__ = "pairings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    movie_a: Mapped[str] = mapped_column(ForeignKey("movies.id"), nullable=False)
    movie_b: Mapped[str] = mapped_column(ForeignKey("movies.id"), nullable=False)
    created_at: Mapped[str] = mapped_column(DateTime, server_default=func.now())

    user: Mapped[User] = relationship(back_populates="pairings")


class QueryLog(Base):
    __tablename__ = "query_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    query: Mapped[str] = mapped_column(String(500), nullable=False)
    matched: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[str] = mapped_column(DateTime, server_default=func.now())


class ModelMeta(Base):
    __tablename__ = "model_meta"

    key: Mapped[str] = mapped_column(String(80), primary_key=True)
    value: Mapped[dict] = mapped_column(JSON, default=dict)
