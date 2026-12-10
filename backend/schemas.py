"""Pydantic request/response schemas."""
from __future__ import annotations

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, EmailStr, Field

T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    ok: bool = True
    data: T


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=80)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr

    model_config = {"from_attributes": True}


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserOut


class MovieOut(BaseModel):
    id: str
    title: str
    year: int
    type: str
    genres: list[str] = []
    mood: list[str] = []
    tone: list[str] = []
    themes: list[str] = []
    plot: str = ""
    rating: float = 0.0
    votes: int = 0
    runtime: int = 0
    director: str = ""
    cast: list[str] = []
    language: str = ""
    poster: str = ""
    imdb_id: str = ""
    studio: str = ""
    popularity: float = 0.0
    latent: list[float] = []
    rating_distribution: list[int] = []

    model_config = {"from_attributes": True}


class CatalogOut(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[MovieOut]


class RecommendationOut(BaseModel):
    movie: MovieOut
    rank: int
    match_pct: int
    cosine: float
    latent_cosine: float
    blend: float
    story_score: float
    latent_score: float
    reasons: list[str] = []


class RatingIn(BaseModel):
    score: float = Field(ge=0, le=10)


class PairIn(BaseModel):
    movie_a: str
    movie_b: str
    limit: int = Field(default=12, ge=1, le=48)


class CuratorIn(BaseModel):
    message: str = Field(min_length=1, max_length=500)


class QueryLogIn(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    matched: bool = True


class MessageOut(BaseModel):
    message: str
    extra: dict[str, Any] = {}
