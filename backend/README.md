# Cine AI backend (FastAPI + SQLite)

This branch adds a real backend **without changing the static site on `main`**.
`main` stays a pure Cloudflare Pages / Render static deployment. This backend can
serve the same `public/` frontend *and* a JSON API, with persistent users,
saved lists, ratings, pairing history and query logs.

## Run locally

```powershell
python -m pip install -r requirements.txt
uvicorn backend.app:app --reload --port 8000
```

- Dashboard: `http://127.0.0.1:8000/`
- Swagger docs: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/health`
- Smoke test: `python backend/smoke_test.py`

On first start the database is seeded from the committed artifacts:
`data/catalog.json`, `public/data/movies.json`, `public/data/similarity.json`
and `public/data/model.json` (696 titles, 8,352 similarity rows).

To force a reseed: `python -m backend.seed --force`.

## Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///<repo>/cineai.db` | SQLAlchemy database URL |
| `SECRET_KEY` | dev-only value | HMAC key for access tokens (**set in production**) |
| `TOKEN_TTL_SECONDS` | `604800` | Token lifetime (7 days) |
| `PASSWORD_ITERATIONS` | `200000` | PBKDF2 work factor |
| `CORS_ORIGINS` | `*` | Comma-separated allowed origins |
| `AUTO_SEED` | `1` | Seed the DB on startup if empty |

Copy `.env.example` to `.env` if you use a dotenv loader in your host.

## API surface

### System
- `GET /health`

### Catalog (public)
- `GET /api/catalog?q=&genre=&mood=&type=&decade=&sort=&limit=&offset=`
- `GET /api/search?q=&limit=`
- `GET /api/movies/{movie_id}`
- `GET /api/genres`
- `GET /api/moods`

### Recommendations (public)
- `GET /api/recommendations/{movie_id}?limit=12`
- `GET /api/mood/{mood}?limit=18`

### Analytics (public)
- `GET /api/analytics`
- `GET /api/analytics/distribution?scope=global|title&movie_id=`
- `GET /api/analytics/compare/{movie_id}`

### Curator (public)
- `POST /api/curator` → `{"message": "Movies like Inception"}`

### Auth
- `POST /api/auth/register` → token + user
- `POST /api/auth/login` → token + user
- `GET /api/auth/me` (bearer token)
- `POST /api/auth/logout`

### Personal (bearer token required)
- `GET /api/me/list`
- `POST /api/me/list/{movie_id}`
- `DELETE /api/me/list/{movie_id}`
- `GET /api/me/recommendations`
- `GET /api/me/ratings`
- `PUT /api/me/ratings/{movie_id}` → `{"score": 8.5}`
- `DELETE /api/me/ratings/{movie_id}`
- `GET /api/me/activity?limit=50`
- `POST /api/me/activity` → `{"query": "...", "matched": true}`

### Watch together (bearer token required)
- `POST /api/pair` → `{"movie_a": "toy-story", "movie_b": "the-dark-knight", "limit": 12}`

## Deploy this branch to Render

Create a **Web Service** from `https://github.com/tayyabahmadq/cine-ai`
(branch `backend`) with:

| Setting | Value |
|---|---|
| Runtime | Python |
| Build command | `pip install -r requirements.txt` |
| Start command | `uvicorn backend.app:app --host 0.0.0.0 --port $PORT` |
| `SECRET_KEY` | a long random value |
| `DATABASE_URL` | `sqlite:////opt/render/project/src/cineai.db` (or a Postgres URL) |

`render.yaml` on this branch encodes the same settings for Blueprint deploys.
Note: SQLite on Render's default free tier is ephemeral across deploys; use a
managed Postgres `DATABASE_URL` if you need data to survive redeploys.

## Design notes

- Password hashing: PBKDF2-HMAC-SHA256 with per-user salt (stdlib only).
- Tokens: signed HMAC JWT-like strings (stdlib only) — no external auth service.
- Recommendations are still read from the offline top-K artifacts; the API does
  no runtime model training. The database adds *user state* around them.
- The frontend on `main` keeps working unchanged against the static files;
  this backend is additive.
