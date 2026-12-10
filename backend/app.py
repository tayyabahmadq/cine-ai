"""Cine AI backend — FastAPI + SQLite.

Run locally:
    uvicorn backend.app:app --reload --port 8000

The API serves the committed static frontend from public/ as well, so a single
process can host both the dashboard and the new backend.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import AUTO_SEED, CORS_ORIGINS, PUBLIC_DIR
from .routers import analytics, auth, catalog, curator, personal, recommend
from .seed import create_tables, seed


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    if AUTO_SEED:
        app.state.seed_stats = seed()
    else:
        app.state.seed_stats = {"skipped": True}
    yield


app = FastAPI(
    title="Cine AI API",
    description="Explainable movie discovery — catalog, similarity, auth, personal lists and curator.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(catalog.router)
app.include_router(recommend.router)
app.include_router(personal.router)
app.include_router(analytics.router)
app.include_router(curator.router)


@app.get("/health", tags=["system"])
def health():
    return {"status": "ok", "service": "cine-ai-api", "seed": getattr(app.state, "seed_stats", {})}


@app.api_route("/api/{rest:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"], include_in_schema=False)
def api_not_found(rest: str):
    raise HTTPException(status_code=404, detail=f"Unknown API endpoint: /api/{rest}")


if PUBLIC_DIR.is_dir():
    app.mount("/", StaticFiles(directory=str(PUBLIC_DIR), html=True), name="frontend")
