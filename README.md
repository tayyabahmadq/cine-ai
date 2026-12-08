<div align="center">

# ðŸŽ¬ Cine AI

### **Watch what you love. Understand why.**

**A transparent, story-first movie recommender that shows its homework â€” built as a zero-backend static site for Cloudflare Pages.**

`696 titles` Â· `IMDb-backed metadata` Â· `top-12 neighbours` Â· `latent taste vectors` Â· `no sign-up` Â· `no API keys`

</div>

---

## ðŸ“Œ What this project is

**Cine AI** (formerly *CineMovie.IO*) sits between interactive movie discovery and transparent machine-learning intuition. Instead of hiding recommendations inside a black box, it exposes the actual numbers behind every match:

- **TFâ€‘IDF story similarity** â†’ cosine similarity over plot, themes, tone, genres and studio
- **Latent factors** â†’ a regularized matrix-factorization model trained offline with SGD
- **Rating distributions** â†’ per-title histograms you can inspect
- **Explainability** â†’ every card carries a human-readable reason and three comparable scores

A query like **Toy Story** returns *Toy Story 2, Toy Story 4, Toy Story 3, Up, Monsters, Inc., Finding Dory, Ratatouille* and *A Bug's Life* â€” along with the cosine, latent and blended scores that produced that ranking.

> **Deployment model:** the entire experience is a **static site**. The Python code is an **offline training pipeline** that generates JSON + SVG artifacts; Cloudflare Pages only serves files. There is no server, no database, no account system, and nothing to sign up for.

---

## ðŸ§­ Table of contents

| # | Section | What you'll find |
|---|---|---|
| 1 | [At a glance](#-at-a-glance) | Scope, stack, audience |
| 2 | [System architecture](#-system-architecture) | End-to-end Mermaid flow |
| 3 | [Data & model pipeline](#-data--model-pipeline) | Offline training workflow |
| 4 | [The maths](#-the-maths) | Formulas, RMSE, blending |
| 5 | [Runtime flow](#-runtime-flow) | What happens on a click |
| 6 | [Features & phases](#-features--phases) | Three-phase delivery map |
| 7 | [Folder structure](#-folder-structure) | Where everything lives |
| 8 | [Run it locally](#-run-it-locally) | Windows / macOS / Linux |
| 9 | [Deploy to Cloudflare Pages](#-deploy-to-cloudflare-pages) | CI/CD-ready steps |
| 10 | [Quality, risks & metrics](#-quality-risks--metrics) | Honest evaluation |
| 11 | [Extend the catalog](#-extend-the-catalog) | Add movies, swap in MovieLens |
| 12 | [Changelog](#-changelog) | v1 â†’ v2 |

---

## âš¡ At a glance

| Dimension | Detail |
|---|---|
| **Product** | Interactive movie discovery with visible ML intuition |
| **Audience** | Movie fans, students learning collaborative filtering, product builders |
| **Frontend** | One HTML file + CSS + vanilla JS â€” no framework, no build step |
| **Backend** | **None.** Precomputed JSON lookup in the browser |
| **Training** | Python 3.10+, standard library only |
| **Hosting** | Cloudflare Pages (`public/` is the build output) |
| **Catalog** | 696 titles â€” IMDb-backed films and series across 20+ genres and 12 moods |
| **Posters** | Real IMDb poster art where available, with generated SVG fallbacks â€” all stored locally |
| **Metadata** | IMDb ratings, vote counts, cast and IDs + Wikipedia plots and directors |
| **Privacy** | Likes and no-match queries live in `localStorage`; nothing is transmitted |

---

## ðŸ— System architecture

The key design decision is the hard separation between **offline training** (heavy math, runs once) and **online serving** (pure file reads, runs on every visit).

```mermaid
flowchart LR
    subgraph OFFLINE["âš™ï¸ OFFLINE Â· runs locally / in CI"]
        A["data/catalog.json<br/>696 enriched titles"] --> B["tools/build_catalog.py<br/>merge + normalize + studios"]
        Z["IMDb suggestion API + ratings TSV<br/>Wikipedia REST API"] --> B
        B --> C["pipeline/build_artifacts.py"]
        C --> C1["TFâ€‘IDF vectors<br/>cosine topâ€‘K"]
        C --> C2["SGD matrix factorization<br/>latent qáµ¢ + RMSE"]
        C --> C3["Rating distributions<br/>1â€“10 buckets"]
        C --> C4["Procedural SVG posters"]
        C1 & C2 & C3 & C4 --> D["public/data/*.json<br/>public/assets/posters/*.svg"]
    end

    subgraph EDGE["â˜ï¸ CLOUDFLARE PAGES Â· static only"]
        D --> E[("CDN / edge cache")]
        E --> F["index.html Â· styles.css Â· app.js"]
    end

    subgraph BROWSER["ðŸ’» BROWSER Â· zero latency math"]
        F --> G["State store<br/>likes Â· mood Â· filters"]
        G --> H["Six workspaces<br/>Discover / Directory / Mood<br/>Taste / Lab / Curator"]
        H --> I["Similarity bars Â· histograms<br/>latent vectors Â· reasons"]
    end

    style OFFLINE fill:#07121b,stroke:#00e5ff,stroke-width:1px,color:#e9f8fc
    style EDGE fill:#07121b,stroke:#22d3ee,stroke-width:1px,color:#e9f8fc
    style BROWSER fill:#02060a,stroke:#3b9dff,stroke-width:1px,color:#e9f8fc
```

**Why this shape?**

- Latency: a recommendation is an array lookup â€” measured at **~2 ms** in-browser.
- Cost: static assets on a free edge plan; no compute per request.
- Reliability: no cold starts, no API rate limits, no broken empty states from a dead backend.
- Honesty: the "black box" is a JSON file with every component score exposed.

---

## ðŸ”¬ Data & model pipeline

```mermaid
flowchart TD
    S1["1 Â· Ingest<br/>100 original + 66 curated + 512 IMDb titles"] --> S2["2 Â· Normalize<br/>themes, tone, genres, cast, runtime"]
    S2 --> S3["3 Â· Enrich<br/>IMDb id/rating/votes/poster Â· Wikipedia plot/director Â· studio tags"]

    S3 --> T1["TFâ€‘IDF<br/>title Ã—2 + plot + themes Ã—2<br/>+ tone + genres + studio"]
    S3 --> T2["Seeded synthetic ratings<br/>260 users Ã— 678 items<br/>user taste = 3 favourite genres"]

    T1 --> T3["L2-normalized item vectors<br/>vocab = 3,252"]
    T2 --> T4["85 / 15 trainâ€“test split<br/>22,084 train Â· 3,789 test"]

    T3 --> T5["Itemâ€“item cosine<br/>cos(u,v) = uÂ·v / â€–uâ€–â€–vâ€–"]
    T4 --> T6["Regularized SGD<br/>k=16 Â· Î·=0.008 Â· Î»=0.06 Â· 40 epochs"]

    T6 --> T7["Centered item factors qáµ¢<br/>+ held-out RMSE"]
    T5 --> T8["Blend<br/>0.48 story + 0.28 latent<br/>+ 0.10 genre + 0.08 studio + 0.06 quality"]
    T7 --> T8

    T8 --> T9["Topâ€‘K = 12 neighbours<br/>+ human-readable reasons"]
    S3 --> T10["Per-title rating histogram<br/>10 buckets, seeded"]
    S3 --> T11["SVG poster per title"]

    T9 --> O["public/data/<br/>movies.json Â· similarity.json Â· model.json"]
    T10 --> O
    T11 --> P["public/assets/posters/"]
    T7 --> R["public/data/model.json<br/>RMSE report"]

    style T8 fill:#052732,stroke:#00e5ff,stroke-width:2px,color:#e9f8fc
    style O fill:#07121b,stroke:#22d3ee,color:#e9f8fc
```

> **On the rating data:** vote counts and average scores are real IMDb data (downloaded once from IMDb's public ratings TSV). The *userâ€“item training matrix* is still a seeded, reproducible simulation built from those scores and genre preferences, because individual user histories are not public. The SGD training, regularization and held-out RMSE are entirely real. To train on MovieLens, replace `build_ratings()` in `pipeline/build_artifacts.py` â€” the frontend needs no changes.

---

## ðŸ§® The maths

### 1 Â· Content similarity (baseline)

$$
\text{tf-idf}(w,d)=\text{tf}(w,d)\cdot\left(\log\frac{N+1}{\text{df}(w)+1}+1\right),
\qquad
\cos(u,v)=\frac{u\cdot v}{\lVert u\rVert\,\lVert v\rVert}
$$

TFâ€‘IDF vectors are L2-normalized, so the dot product *is* cosine similarity. Title terms are double-weighted; themes are double-weighted; studio tags give franchise cousins (Pixar â†” Pixar) a legitimate lift.

### 2 Â· Collaborative filtering (latent factors)

$$
\hat r_{ui}=\mu+b_u+b_i+p_u^{\top}q_i
\qquad
\text{RMSE}=\sqrt{\frac{1}{N}\sum_{u,i}(r_{ui}-\hat r_{ui})^2}
$$

SGD updates, with learning rate Î· and regularization Î»:

$$
e_{ui}=r_{ui}-\hat r_{ui},\quad
b \mathrel{+}= \eta(e-\lambda b),\quad
p_u \mathrel{+}= \eta(e\,q_i-\lambda p_u),\quad
q_i \mathrel{+}= \eta(e\,p_u^{\text{old}}-\lambda q_i)
$$

### 3 Â· Measured result

| Metric | Value | Meaning |
|---|---:|---|
| Factorization | `k = 16` | latent taste dimensions |
| Regularization | `Î» = 0.06` | controls overfitting |
| Learning rate | `Î· = 0.008` | SGD step size |
| Epochs | `40` | full passes over training rows |
| Train RMSE | `0.6028` | fit on 90,429 observed ratings |
| **Test RMSE** | **`0.6525`** | held-out 15,877 ratings |
| Bias-only baseline | `0.8138` | model without latent interaction |
| **Improvement** | **`19.8 %`** | latent factors genuinely help |

### 4 Â· Blend & cold-start damping

```
blend = 0.48Â·story + 0.28Â·latent + 0.10Â·genre + 0.08Â·studio + 0.06Â·quality
latent *= 0.45 + 0.55Â·(n / (n + 400))       # shrinkage for low-volume titles
match% = clamp(50 + 49Â·blend, 41, 99)
```

The shrinkage term is the cold-start mitigation: a title with few ratings is pulled toward neutral rather than producing a wild similarity score.

---

## ðŸ”„ Runtime flow

```mermaid
sequenceDiagram
    actor U as Visitor
    participant P as Cloudflare Pages (CDN)
    participant J as app.js (browser)
    participant D as JSON artifacts

    U->>P: GET /cine-ai
    P-->>J: index.html + css + js
    J->>D: fetch movies.json / similarity.json / model.json
    D-->>J: 696 titles Â· 678 top-K lists Â· metrics
    J->>J: populate selects, restore likes from localStorage

    U->>J: type "Toy Story"
    J->>J: typeahead (normalized substring match)
    U->>J: Enter / click
    J->>J: resolve title â†’ similarity["toy-story"]
    J-->>U: hero + 12 cards with cosine / latent / blend bars
    J-->>U: latency readout ("~2 ms lookup Â· read-only")

    U->>J: open Under the Hood
    J-->>U: formulas Â· RMSE Â· comparison table Â· histogram Â· latent vector
    U->>J: add to My Taste
    J->>J: save to localStorage (never leaves device)
```

### Workspace map

```mermaid
flowchart TD
    A[Discover] -->|query title| B[Nearest neighbours]
    B -->|inspect| C[Under the Hood]
    B -->|+ add| D[My Taste]
    D -->|blend seeds| E[Personalized ranking]
    D -->|two seeds| F[Watch Together]
    A -->|browse all| G[Directory]
    A -->|browse by feeling| H[Mood Board]
    C -->|ask| I[Curator]
    I -->|grounded in catalog| B

    style A fill:#052732,stroke:#00e5ff,color:#e9f8fc
    style C fill:#052732,stroke:#00e5ff,color:#e9f8fc
```

---

## âœ… Features & phases

| Phase | Feature | Status | Where |
|---|---|:---:|---|
| **1 Â· MVP** | Repository, brand, black/cyan dark UI | âœ… | `public/styles.css` |
| | Rating ingestion + similarity computation | âœ… | `pipeline/build_artifacts.py` |
| | Topâ€‘K neighbor artifacts + rating stats | âœ… | `public/data/similarity.json` |
| | Search + autocomplete + ranked cards | âœ… | Discover |
| | "How it works" formula/code view | âœ… | Under the Hood |
| **2 Â· Intuition** | Rating-distribution histogram | âœ… | Under the Hood |
| | Baseline cosine vs latent side-by-side | âœ… | Comparison table |
| | Mobile / desktop responsive layout | âœ… | CSS media queries |
| | Keyboard navigation + empty states | âœ… | Typeahead â†‘â†“/Enter/Esc, cards |
| **3 Â· Scale** | 696-title online directory with inventory filters | âœ… | Library / Genres |
| | Liked/rated session state â†’ blended taste | âœ… | My Taste (`localStorage`) |
| | Watch Together (two-seed compromise) | âœ… | My Taste |
| | Anonymous no-match query log | âœ… | Local-only `localStorage` |
| | SEO metadata + OpenGraph + sitemap | âœ… | `<head>`, `robots.txt`, `sitemap.xml` |
| | Latency readout on every query | âœ… | Discover (`performance.now()`) |
| | Posters for all titles | âœ… | 602 IMDb posters + 94 SVG fallbacks |

---

## ðŸ“ Folder structure

```text
Cine.AI/
â”œâ”€â”€ public/                          â† Cloudflare Pages build output
â”‚   â”œâ”€â”€ index.html                   single-page UI + SEO / JSON-LD
â”‚   â”œâ”€â”€ styles.css                   black + cyan design system
â”‚   â”œâ”€â”€ app.js                       six workspaces, all client-side
â”‚   â”œâ”€â”€ data/
â”‚   â”‚   â”œâ”€â”€ movies.json              catalog + posters + histograms + latent vectors
â”‚   â”‚   â”œâ”€â”€ similarity.json          top-12 neighbours with all component scores
â”‚   â”‚   â””â”€â”€ model.json               RMSE, hyperparameters, vocab, genre counts
â”‚   â”œâ”€â”€ assets/
â”‚   â”‚   â”œâ”€â”€ posters/*.jpg/*.svg      602 IMDb posters + SVG fallbacks
â”‚   â”‚   â”œâ”€â”€ favicon.svg
â”‚   â”‚   â””â”€â”€ og-image.svg             social share card
â”‚   â”œâ”€â”€ _headers                     CDN cache + security headers
â”‚   â”œâ”€â”€ robots.txt
â”‚   â””â”€â”€ sitemap.xml
â”œâ”€â”€ data/
â”‚   â”œâ”€â”€ catalog.json                 generated source of truth (696 titles)
â”‚   â”œâ”€â”€ new_titles.py                66 curated directory additions
â”‚   â”œâ”€â”€ imdb_extra.py                512-title IMDb directory
â”‚   â”œâ”€â”€ enriched_extra.json          IMDb + Wikipedia metadata
â”‚   â””â”€â”€ poster_overrides.json        IMDb posters for original titles
â”œâ”€â”€ .github/workflows/deploy.yml     verify + deploy to Cloudflare Pages
â”œâ”€â”€ tools/
â”‚   â”œâ”€â”€ build_catalog.py             merge + normalize + studio enrichment
â”‚   â””â”€â”€ verify_site.py               CI validation of JSON, posters, RMSE
â”œâ”€â”€ pipeline/
â”‚   â””â”€â”€ build_artifacts.py           TF-IDF â†’ cosine â†’ SGD â†’ RMSE â†’ JSON/SVG
â”œâ”€â”€ cineai/                          original Python engine (CLI/reference)
â”‚   â”œâ”€â”€ engine.py                    TF-IDF story engine
â”‚   â””â”€â”€ chat.py                      rule-based curator
â”œâ”€â”€ cli.py Â· server.py Â· worker.py   legacy v1 entry points (kept for reference)
â”œâ”€â”€ wrangler.toml                    Pages config (output = public/)
â””â”€â”€ README.md                        this document
```

---

## ðŸ’» Run it locally

### Option A â€” just view the site

```powershell
cd Cine.AI\public
python -m http.server 8080
# open http://localhost:8080
```

> JSON is fetched with `fetch()`, so opening `index.html` via `file://` won't work â€” use any local HTTP server.

### Option B â€” regenerate everything

```powershell
cd Cine.AI
python tools/build_catalog.py        # data/catalog.json
python tools/enrich_catalog.py      # IMDb ratings/cast/posters + Wikipedia plots
python tools/fetch_original_posters.py
python tools/repair_metadata.py     # fill thin Wikipedia entries
python pipeline/build_artifacts.py   # public/data/* + posters
```

Expected output:

```text
[1/6] TF-IDF over 678 documents ...
[3/6] SGD matrix factorization (k=16, 40 epochs) ...
       RMSE 0.6525 (bias-only baseline 0.8138)
Done. 678 posters, 678 top-K lists, 184,411,159 indexed votes.
```

### Option C â€” legacy Python CLI (v1 reference)

```powershell
python cli.py recommend "Interstellar"
python cli.py mood Mind-Bending
python cli.py stats
```

---

## â˜ï¸ Deploy & CI/CD

This is a **static site**: there is no build step, no Worker entry point and no server. `public/` is the deployment output and it is fully committed â€” that is the entire deployment.

### Option 1 â€” GitHub Actions (recommended)

`.github/workflows/deploy.yml` runs on every push to `main`:

1. **Verify job** â€” `python tools/verify_site.py` checks JSON validity, poster references, topâ€‘K integrity and that the latent model beats the baseline; `node --check public/app.js` checks the frontend.
2. **Deploy job** â€” uploads `public/` with `wrangler pages deploy`.

Add two repository secrets (**Settings â†’ Secrets and variables â†’ Actions â†’ New repository secret**):

| Secret | Where to get it |
|---|---|
| `CLOUDFLARE_API_TOKEN` | Cloudflare dashboard â†’ **My Profile â†’ API Tokens** â†’ *Edit Cloudflare Workers* (or create a token with **Account:Cloudflare Pages:Edit**) |
| `CLOUDFLARE_ACCOUNT_ID` | Cloudflare dashboard URL, or **Workers & Pages â†’ Account ID** in the right sidebar |

Then push. If the secrets are absent, the verify job still runs and the deploy step prints a clear skip warning instead of failing.

### Option 2 â€” Deploy from your terminal

```powershell
npm install -g wrangler
npx wrangler login
npx wrangler pages deploy public --project-name cine-ai
```

### Option 3 â€” Cloudflare Git integration

If you connect this repo inside Cloudflare Pages, use **exactly** these settings:

| Setting | Value |
|---|---|
| Framework preset | **None** |
| Build command | **empty** |
| **Deploy command** | **empty** âš ï¸ |
| Build output directory | `public` |
| Root directory | `/` |
| Environment variables | none |

> âš ï¸ A deploy command of `npx wrangler deploy` causes **`Missing entry-point to Worker script or to assets directory`**. That command is for Workers, not Pages, and looks for `./dist`. Clear it, or disconnect the Git integration and use Option 1. Do not run both pipelines at once.

`wrangler.toml` declares `pages_build_output_dir = "public"`, so the folder is unambiguous. `public/_headers` sets caching and security headers on the CDN.

---

## ðŸ›¡ Quality, risks & metrics

### Risks & mitigations

| Risk | Mitigation implemented |
|---|---|
| Cold-start / niche titles | Rating-volume shrinkage on latent scores; genre+studio fallbacks; min match floor of 41 % |
| Partial / alternate titles | Normalized case-insensitive matching + live typeahead + token-overlap fallback |
| Noisy synthetic ratings | Fixed seed, held-out split, regularization, honest RMSE reporting |
| Broken external images | All posters are local SVG â€” zero third-party image requests |
| Privacy concerns | No accounts, no cookies, no analytics; likes/no-match queries stay in `localStorage` |
| Slow queries | Topâ€‘K precomputed; measured in-browser lookup â‰ˆ 2 ms |

### Success metrics tracked in-product

| Metric | How the UI surfaces it |
|---|---|
| **Performance** | `12 neighbours Â· ~2 ms lookup Â· read-only` badge under the query bar |
| **Engagement** | Cards are clickable â†’ reseed; liked-titles count in My Taste |
| **Comprehension** | Formula cards, three-bar comparison, histogram, latent vector, explanations on every card |
| **Catalog coverage** | `696 titles indexed` + Library counts + genre/mood inventory tiles |
| **Missing queries** | No-match strings stored locally and counted in My Taste for future catalog expansion |

---

## ðŸ§© Extend the catalog

1. Add an entry to `data/new_titles.py` using the existing schema:
   ```python
   {
       "id": "the-fifth-element", "title": "The Fifth Element", "year": 1997,
       "type": "movie", "genres": ["Sci-Fi", "Adventure", "Comedy"],
       "mood": ["Happy", "Epic", "Nostalgic"], "tone": ["zany", "colorful", "kinetic"],
       "themes": ["space opera", "rescue mission", "multilingual city", "chosen one", "love"],
       "plot": "...", "rating": 7.6, "runtime": 126,
       "director": "Luc Besson", "cast": ["Bruce Willis", "Milla Jovovich", "Gary Oldman"],
       "language": "English",
   }
   ```
2. Run `python tools/build_catalog.py`.
3. Run `python pipeline/build_artifacts.py`.
4. Commit `data/catalog.json`, `public/data/` and the new poster; push â†’ Pages redeploys.

**To use real MovieLens ratings:** replace `build_ratings()` with a CSV reader returning `{"users", "ratings", "test", "genres"}`; every downstream stage (SGD, RMSE, topâ€‘K, histograms) stays identical.

---

## ðŸ“œ Changelog

### v2 â€” **Cine AI** *(this release)*

- Renamed from **CineMovie.IO / CineAI v1** to **Cine AI**.
- Re-platformed from a Python Cloudflare **Worker** to a **static Cloudflare Pages** site.
- Brand theme changed from gold/red/purple to **black + cyan blue**.
- Catalog expanded 100 â†’ **678** titles, including the Pixar cluster from the original product vision.
- Added real IMDb ratings, IDs, cast and poster art for 512 additional titles plus Wikipedia plots/directors; 602 real posters and 76 generated fallbacks.
- Added six workspaces: Discover, Directory, Mood Board, My Taste, Under the Hood, Curator.
- Added topâ€‘K artifact precomputation, cosine vs latent comparison, RMSE report, cold-start damping.
- Added SEO metadata, OpenGraph card, JSON-LD, `robots.txt`, `sitemap.xml`.

### v1 â€” CineMovie.IO

- Python stdlib TFâ€‘IDF story engine, CLI, local server and Python Worker.
- 100-title catalog, mood board and rule-based curator.

---

<div align="center">

**Cine AI** â€” built as a college-scale project that treats explainability as a feature, not an afterthought.

[![Static site](https://img.shields.io/badge/static-Cloudflare%20Pages-00e5ff)](#-deploy-to-cloudflare-pages)
[![No sign-up](https://img.shields.io/badge/auth-none-22d3ee)](#-what-this-project-is)
[![Python pipeline](https://img.shields.io/badge/pipeline-stdlib-3b9dff)](#-data--model-pipeline)
[![License: educational use](https://img.shields.io/badge/use-educational-7c9aa7)](#-what-this-project-is)

</div>

