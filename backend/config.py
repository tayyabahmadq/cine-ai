"""Configuration for the Cine AI backend.

Everything is environment-driven so the same code works locally and on
Render/Fly/Heroku. Defaults are safe for local development only.
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
PUBLIC_DIR = ROOT / "public"

# Static artifacts produced by the offline Python pipeline.
CATALOG_PATH = DATA_DIR / "catalog.json"
SIMILARITY_PATH = PUBLIC_DIR / "data" / "similarity.json"
MODEL_PATH = PUBLIC_DIR / "data" / "model.json"


def _env(name: str, default: str) -> str:
    return os.getenv(name, default)


DATABASE_URL = _env("DATABASE_URL", f"sqlite:///{ROOT / 'cineai.db'}")
SECRET_KEY = _env("SECRET_KEY", "dev-only-change-this-secret-key")
TOKEN_TTL_SECONDS = int(_env("TOKEN_TTL_SECONDS", str(7 * 24 * 3600)))
PASSWORD_ITERATIONS = int(_env("PASSWORD_ITERATIONS", "200000"))
CORS_ORIGINS = [
    origin.strip()
    for origin in _env("CORS_ORIGINS", "*").split(",")
    if origin.strip()
]
AUTO_SEED = _env("AUTO_SEED", "1") == "1"
