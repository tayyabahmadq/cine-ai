"""End-to-end smoke test for the backend API.

Run from repo root:  python backend/smoke_test.py
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

TMP = Path(tempfile.mkdtemp(prefix="cineai-"))
os.environ["DATABASE_URL"] = f"sqlite:///{TMP / 'cineai.db'}"
os.environ["SECRET_KEY"] = "smoke-test-secret"
os.environ["AUTO_SEED"] = "1"

from fastapi.testclient import TestClient  # noqa: E402

from backend.app import app  # noqa: E402

with TestClient(app) as client:
    health = client.get("/health")
    assert health.status_code == 200, health.text
    assert health.json()["seed"]["movies"] == 696, health.json()

    catalog = client.get("/api/catalog", params={"limit": 5}).json()
    assert catalog["total"] == 696 and len(catalog["items"]) == 5

    movie = client.get("/api/movies/toy-story").json()
    assert movie["title"] == "Toy Story"

    recs = client.get("/api/recommendations/toy-story", params={"limit": 3}).json()
    assert len(recs["results"]) == 3
    assert recs["results"][0]["movie"]["id"] == "toy-story-2"

    registered = client.post("/api/auth/register", json={
        "username": "smoke", "email": "smoke@example.com", "password": "password123"
    })
    assert registered.status_code == 201, registered.text
    token = registered.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    me = client.get("/api/auth/me", headers=headers).json()
    assert me["username"] == "smoke"

    liked = client.post("/api/me/list/toy-story", headers=headers)
    assert liked.status_code == 201, liked.text
    assert client.get("/api/me/list", headers=headers).json()["count"] == 1
    assert client.get("/api/me/recommendations", headers=headers).json()["count"] > 0

    answer = client.post("/api/curator", json={"message": "What is RRR about?"}).json()
    assert "RRR" in answer["answer"]

    analytics = client.get("/api/analytics").json()
    assert analytics["catalog_size"] == 696

    pair = client.post("/api/pair", json={
        "movie_a": "toy-story", "movie_b": "the-dark-knight", "limit": 4
    }, headers=headers)
    assert pair.status_code == 200 and len(pair.json()["results"]) == 4

    assert client.get("/").status_code == 200
    assert client.get("/api/nope").status_code == 404

print("backend smoke test: OK")
