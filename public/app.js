/* ============================================================
   Cine AI dashboard — static client
   Reads precomputed artifacts; no backend, no sign-up, no API keys.
   ============================================================ */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const LS_LIKED = "cineai.liked.v2";
  const LS_QUERIES = "cineai.queries.v2";
  const VIEW_NAMES = ["overview", "discover", "library", "genres", "mood", "mylist", "together", "analytics", "curator", "about"];
  const TITLES = {
    overview: "Overview", discover: "Discover", library: "Library", genres: "Genres",
    mood: "Mood Board", mylist: "My List", together: "Watch Together",
    analytics: "Analytics", curator: "Curator", about: "About & Deploy",
  };
  const ICONS = {
    "Sci-Fi": "◉", "Action": "⚡", "Drama": "◐", "Comedy": "☺", "Thriller": "⚠",
    "Horror": "☠", "Animation": "✿", "Romance": "♥", "Crime": "◆", "Mystery": "◇",
    "Fantasy": "✧", "Adventure": "➤", "Documentary": "▣", "Western": "✦",
    "Family": "♣", "History": "⌛", "Biography": "▤", "War": "⚑", "Musical": "♪",
    "Sports": "◈",
  };

  const state = {
    movies: [], byId: {}, sim: {}, model: null,
    view: "overview", liked: [], seedId: null, labId: null,
    mood: "Dark", histScope: "movie", libLimit: 48, taIndex: -1,
  };

  const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const norm = (s) => String(s || "").toLowerCase().normalize("NFKD").replace(/[^a-z0-9 ]+/g, " ").replace(/\s+/g, " ").trim();
  const num = (n) => Number(n || 0).toLocaleString("en-US");
  const store = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } };
  const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* private mode */ } };

  async function loadData() {
    const [movies, sim, model] = await Promise.all([
      fetch("data/movies.json").then((r) => r.json()),
      fetch("data/similarity.json").then((r) => r.json()),
      fetch("data/model.json").then((r) => r.json()),
    ]);
    state.movies = movies;
    state.byId = Object.fromEntries(movies.map((m) => [m.id, m]));
    state.sim = sim;
    state.model = model;
  }

  /* ------------------------------------------------------------- utils */
  function poster(m, cls = "", eager = false) {
    return `<img class="${cls}" src="${esc(m.poster)}" alt="${esc(m.title)} poster" loading="${eager ? "eager" : "lazy"}" decoding="async" width="400" height="600" onerror="this.style.opacity=0">`;
  }
  function resolve(query) {
    const q = norm(query);
    if (!q) return null;
    if (state.byId[q]) return state.byId[q];
    const exact = state.movies.find((m) => norm(m.title) === q);
    if (exact) return exact;
    const partial = state.movies.find((m) => norm(m.title).includes(q) || q.includes(norm(m.title)));
    if (partial) return partial;
    const words = q.split(" ").filter((w) => w.length > 2);
    let best = null, score = 0;
    for (const m of state.movies) {
      const t = norm(m.title);
      const s = words.filter((w) => t.includes(w)).length / Math.max(1, words.length);
      if (s > score) { best = m; score = s; }
    }
    return score >= 0.6 ? best : null;
  }
  function logNoMatch(q) {
    const rows = store(LS_QUERIES, []);
    rows.unshift({ q: String(q).slice(0, 120), at: new Date().toISOString() });
    save(LS_QUERIES, rows.slice(0, 50));
  }
  function card(m, rec, bars = true) {
    const liked = state.liked.includes(m.id);
    const sub = rec?.reasons?.[0] || `${m.genres.slice(0, 2).join(" · ")} · ${m.rating.toFixed(1)}★`;
    const mini = rec && bars ? `<div class="card-bars" aria-hidden="true">
        <span class="mini-bar"><i style="width:${Math.round((rec.storyScore ?? 0) * 100)}%"></i></span>
        <span class="mini-bar"><i class="b" style="width:${Math.round((rec.latentScore ?? 0) * 100)}%"></i></span></div>` : "";
    return `<article class="card" data-id="${esc(m.id)}" tabindex="0" role="button" aria-label="Find titles similar to ${esc(m.title)}">
      <div class="card-art">${poster(m)}
        ${rec ? `<span class="pct" aria-label="${rec.matchPct} percent match">${rec.matchPct}%</span>` : ""}
        <div class="card-actions"><button type="button" class="icon-btn ${liked ? "on" : ""}" data-like="${esc(m.id)}" aria-label="${liked ? "Remove from" : "Add to"} My List" aria-pressed="${liked ? "true" : "false"}">${liked ? "✓" : "+"}</button></div>
        <div class="card-overlay">${esc(m.title)}<small>${m.year} · ${esc(m.genres[0])}${m.imdbId ? " · IMDb" : ""}</small></div>
      </div>
      <div class="card-title">${esc(m.title)}</div><div class="card-sub">${esc(sub)}</div>${mini}
    </article>`;
  }

  /* ------------------------------------------------------------- nav */
  function go(view, updateHash = true) {
    if (!VIEW_NAMES.includes(view)) return;
    state.view = view;
    $$(".nav-item").forEach((b) => {
      const on = b.dataset.view === view;
      b.classList.toggle("active", on);
      if (on) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current");
    });
    $$(".view").forEach((s) => { s.hidden = s.dataset.view !== view; });
    $("#crumb").textContent = TITLES[view];
    $("#sidebar").classList.remove("open");
    $("#scrim").hidden = true;
    const menu = $("#menuBtn");
    if (menu) menu.setAttribute("aria-expanded", "false");
    if (updateHash && location.hash.slice(1) !== view) history.replaceState(null, "", `#${view}`);
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    window.scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" });
    const main = $("#content");
    if (main) main.focus({ preventScroll: true });
    requestAnimationFrame(() => revealWithin(document.querySelector(`.view[data-view="${view}"]`) || document));
  }

  /* ------------------------------------------------------------- overview */
  function renderOverview() {
    const m = state.byId[state.seedId] || state.byId["toy-story"] || state.movies[0];
    const top = (state.sim[m.id] || [])[0];
    const recs = state.sim[m.id] || [];
    $("#feature").innerHTML = `
      ${poster(m, "feature-bg", true)}<div class="feature-shade"></div>
      <div class="feature-inner">
        ${poster(m, "feature-poster", true)}
        <div class="feature-copy">
          <div class="eyebrow">FEATURED QUERY · ${m.year} · ${esc(m.genres.slice(0, 3).join(" / "))}</div>
          <h2>${esc(m.title)}${top ? `<span class="match-badge">${top.matchPct}% MATCH</span>` : ""}</h2>
          <p>${esc(m.plot)}</p>
          <div class="chips" style="margin-top:14px">${m.mood.slice(0, 3).map((x) => `<span class="chip-btn">${esc(x)}</span>`).join("")}<span class="chip-btn">★ ${m.rating.toFixed(1)}/10</span></div>
          <div class="feature-actions">
            <button type="button" class="btn btn-primary" id="featSimilar">Find similar <span aria-hidden="true">→</span></button>
            <button type="button" class="btn btn-ghost" id="featAnalytics">Inspect the maths</button>
            <button type="button" class="btn btn-ghost" id="featLike" aria-pressed="${state.liked.includes(m.id) ? "true" : "false"}">${state.liked.includes(m.id) ? "✓ Saved" : "+ Save to My List"}</button>
          </div>
        </div>
        <div class="feature-metrics">
          <div class="metric"><div class="k">Closest neighbour</div><div class="v sm">${esc(top ? state.byId[top.id].title : "—")}</div></div>
          <div class="metric"><div class="k">Story cosine</div><div class="v">${top ? top.cosine.toFixed(3) : "—"}</div></div>
          <div class="metric"><div class="k">Latent cosine</div><div class="v blue">${top ? top.latentCosine.toFixed(3) : "—"}</div></div>
          <div class="metric"><div class="k">Neighbours indexed</div><div class="v">${recs.length}</div></div>
        </div>
      </div>`;
    $("#featSimilar").onclick = () => { $("#discoverInput").value = m.title; setSeed(m.id); go("discover"); };
    $("#featAnalytics").onclick = () => go("analytics");
    $("#featLike").onclick = () => toggleLike(m.id);

    const genres = state.model.genres;
    const rated = state.model.totalRatings;
    $("#overviewStats").innerHTML = [
      ["Catalog", state.model.catalogSize, "films + series"],
      ["Films", state.model.movies, "feature titles"],
      ["Series", state.model.series, "episodic titles"],
      ["Genres", Object.keys(genres).length, "taxonomy nodes"],
      ["IMDb ratings", num(rated), "indexed votes"],
      ["Test RMSE", state.model.factorization.testRmse.toFixed(3), `vs ${state.model.factorization.biasOnlyRmse.toFixed(3)} baseline`],
    ].map(([k, v, sub]) => `<div class="stat"><div class="k">${esc(k)}</div><div class="v">${esc(v)}</div><div class="sub">${esc(sub)}</div></div>`).join("");

    const topRated = [...state.movies].sort((a, b) => (b.votes || b.ratingCount || 0) - (a.votes || a.ratingCount || 0) || b.rating - a.rating).slice(0, 6);
    $("#topRated").innerHTML = topRated.map((x) => card(x, null, false)).join("");
    renderHistogram($("#overviewHist"), state.model.globalDistribution, "global");
    $("#overviewHistCaption").textContent = `${num(state.model.totalRatings)} ratings across the full catalog · click Analytics for per-title detail.`;
    $("#overviewMetrics").innerHTML = [
      `Latent gain <b>${state.model.factorization.improvementPct}%</b>`,
      `Factors <b>${state.model.factorization.factors}</b>`,
      `TF-IDF vocab <b>${num(state.model.tfidf.vocabulary)}</b>`,
    ].map((x) => `<span>${x}</span>`).join("");
  }

  /* ------------------------------------------------------------- discover */
  function setSeed(id, scroll = false) {
    const m = state.byId[id];
    if (!m) return;
    const t0 = performance.now();
    state.seedId = id;
    state.labId = id;
    const recs = state.sim[id] || [];
    const top = recs[0];
    $("#resultHero").innerHTML = top ? `
      ${poster(m, "", true)}
      <div><div class="eyebrow">QUERY RESOLVED · ${m.year} · ${esc(m.type)}</div>
        <h3>${esc(m.title)} <span class="match-badge">${top.matchPct}% TOP MATCH</span></h3>
        <p>${esc(m.plot)}</p>
        <div class="result-metrics">
          <span>cosine <b>${top.cosine.toFixed(3)}</b></span>
          <span>latent <b>${top.latentCosine.toFixed(3)}</b></span>
          <span>blend <b>${top.blend.toFixed(3)}</b></span>
          <span>IMDb <b>${m.rating.toFixed(1)}★</b></span>
          <span>votes <b>${num(m.votes || m.ratingCount || 0)}</b></span>
        </div>
      </div>` : `<div class="empty">No neighbours precomputed.</div>`;
    $("#recGrid").innerHTML = recs.length ? recs.map((r) => card(state.byId[r.id], r)).join("") : `<div class="empty">No matches.</div>`;
    $("#recMeta").textContent = `— ${recs.length} computed · ${(performance.now() - t0).toFixed(1)} ms lookup · read-only`;
    if ($("#labSeed")) $("#labSeed").value = id;
    renderAnalytics();
    if (scroll) $("#recGrid").scrollIntoView({ behavior: "smooth", block: "start" });
  }
  function findSimilar(q) {
    const m = resolve(q);
    if (!m) { logNoMatch(q); $("#recGrid").innerHTML = `<div class="empty">“${esc(q)}” is not in the ${state.movies.length}-title index. Try the Library search.</div>`; $("#recMeta").textContent = "— no match"; return; }
    setSeed(m.id); go("discover");
  }

  /* ------------------------------------------------------------- library */
  function libraryRows() {
    const q = norm($("#libSearch").value);
    const g = $("#libGenre").value, mood = $("#libMood").value, type = $("#libType").value, decade = $("#libDecade").value;
    const sort = $("#libSort").value;
    let rows = state.movies.filter((m) => {
      if (g && !m.genres.includes(g)) return false;
      if (mood && !m.mood.includes(mood)) return false;
      if (type && m.type !== type) return false;
      if (decade && Math.floor(m.year / 10) * 10 !== Number(decade)) return false;
      if (q && !norm(`${m.title} ${m.director} ${m.themes.join(" ")} ${m.cast.join(" ")} ${m.genres.join(" ")}`).includes(q)) return false;
      return true;
    });
    const sorts = {
      rating: (a, b) => b.rating - a.rating,
      votes: (a, b) => (b.votes || b.ratingCount || 0) - (a.votes || a.ratingCount || 0),
      new: (a, b) => b.year - a.year, old: (a, b) => a.year - b.year,
      az: (a, b) => a.title.localeCompare(b.title),
    };
    return rows.sort(sorts[sort] || sorts.rating);
  }
  function renderLibrary() {
    const rows = libraryRows();
    $("#libCounter").textContent = `${rows.length.toLocaleString()} / ${state.movies.length.toLocaleString()} titles`;
    const shown = rows.slice(0, state.libLimit);
    $("#libGrid").innerHTML = shown.length ? shown.map((m) => card(m, null, false)).join("") : `<div class="empty">No titles match those filters.</div>`;
    $("#libMore").hidden = shown.length >= rows.length;
  }
  function renderLibraryStats() {
    const decades = [...new Set(state.movies.map((m) => Math.floor(m.year / 10) * 10))].sort((a, b) => b - a);
    $("#libStats").innerHTML = [
      ["Indexed", state.model.catalogSize], ["Films", state.model.movies], ["Series", state.model.series],
      ["Genres", Object.keys(state.model.genres).length], ["Moods", state.model.moodList.length],
      ["Decades", decades.length], ["Ratings", num(state.model.totalRatings)],
    ].map(([k, v]) => `<div class="stat"><div class="k">${esc(k)}</div><div class="v">${esc(v)}</div></div>`).join("");
  }

  /* ------------------------------------------------------------- genres */
  function renderGenres() {
    const entries = Object.entries(state.model.genres).sort((a, b) => b[1] - a[1]);
    const max = entries[0][1];
    $("#genreCount").textContent = `${entries.length} categories · ${state.model.catalogSize} titles`;
    $("#genreGrid").innerHTML = entries.map(([g, n]) => `<button type="button" class="genre-tile" data-genre="${esc(g)}">
      <span class="glyph" aria-hidden="true">${ICONS[g] || "◈"}</span><h3>${esc(g)}</h3>
      <div class="count">${n} titles · ${Math.round(n / state.model.catalogSize * 100)}%</div>
      <div class="bar" aria-hidden="true"><i style="width:${n / max * 100}%"></i></div></button>`).join("");
    $$("#genreGrid .genre-tile").forEach((t) => t.onclick = () => {
      go("library");
      $("#libGenre").value = t.dataset.genre;
      state.libLimit = 48;
      renderLibrary();
    });
    const moods = Object.entries(state.model.moods).sort((a, b) => b[1] - a[1]);
    const maxMood = moods[0][1];
    $("#moodInventory").innerHTML = moods.map(([m, n]) => `<button type="button" class="genre-tile" data-mood="${esc(m)}">
      <span class="glyph" aria-hidden="true">◐</span><h3>${esc(m)}</h3><div class="count">${n} titles</div>
      <div class="bar" aria-hidden="true"><i style="width:${n / maxMood * 100}%"></i></div></button>`).join("");
    $$("#moodInventory .genre-tile").forEach((t) => t.onclick = () => {
      state.mood = t.dataset.mood; go("mood"); renderMood();
    });
  }

  /* ------------------------------------------------------------- mood */
  function moodRank(mood) {
    return state.movies.map((m) => {
      const fit = m.mood.includes(mood) ? 1 : 0;
      const score = 0.5 * fit + 0.24 * (m.rating / 10) + 0.16 * (m.popularity / 100) + 0.1 * (m.mood.length / 3);
      return { m, pct: Math.round(50 + 49 * Math.min(1, score)) };
    }).sort((a, b) => b.pct - a.pct).slice(0, 18);
  }
  function renderMood() {
    $("#moodBar").innerHTML = state.model.moodList.map((m) => `<button type="button" class="mood-btn ${m === state.mood ? "active" : ""}" data-mood="${esc(m)}" aria-pressed="${m === state.mood ? "true" : "false"}">${esc(m)}</button>`).join("");
    $$("#moodBar .mood-btn").forEach((b) => b.onclick = () => { state.mood = b.dataset.mood; renderMood(); });
    $("#moodTitle").textContent = `${state.mood} picks · 18 titles`;
    $("#moodGrid").innerHTML = moodRank(state.mood).map(({ m, pct }) => card(m, {
      matchPct: pct, storyScore: m.mood.includes(state.mood) ? 1 : 0.2,
      latentScore: m.popularity / 100, reasons: [`fits a ${state.mood.toLowerCase()} night`],
    }, false)).join("");
  }

  /* ------------------------------------------------------------- my list */
  function toggleLike(id) {
    const i = state.liked.indexOf(id);
    if (i >= 0) state.liked.splice(i, 1); else state.liked.push(id);
    save(LS_LIKED, state.liked);
    $$( `[data-like="${id}"]`).forEach((b) => { const on = state.liked.includes(id); b.classList.toggle("on", on); b.textContent = on ? "✓" : "+"; });
    $("#navLiked").textContent = state.liked.length;
    renderMyList();
    if (state.view === "overview") renderOverview();
  }
  function renderMyList() {
    const liked = state.liked.map((id) => state.byId[id]).filter(Boolean);
    $("#likedCount").textContent = `${liked.length} saved`;
    $("#likedChips").innerHTML = liked.length ? liked.map((m) => `<span class="chip-btn">${esc(m.title)} <button type="button" class="link-btn" data-remove="${esc(m.id)}" aria-label="Remove ${esc(m.title)} from My List">×</button></span>`).join("") : `<span class="hint">Nothing saved yet. Add titles from any card.</span>`;
    $$("[data-remove]").forEach((b) => b.onclick = () => toggleLike(b.dataset.remove));
    const queries = store(LS_QUERIES, []);
    $("#privacyList").innerHTML = [
      `liked titles <b>${liked.length}</b>`,
      `no-match queries <b>${queries.length}</b>`,
      `network requests to third parties <b>0</b>`,
      `account required <b>no</b>`,
    ].map((x) => `<span>${x}</span>`).join("");
    if (!liked.length) {
      $("#tasteDna").innerHTML = `<span class="hint">Save two or three titles to build a taste profile.</span>`;
      $("#tasteGrid").innerHTML = `<div class="empty">Your blended recommendations will appear here.</div>`;
      return;
    }
    const tally = {};
    liked.forEach((m) => m.genres.forEach((g) => { tally[g] = (tally[g] || 0) + 1 / m.genres.length; }));
    const total = Object.values(tally).reduce((a, b) => a + b, 0) || 1;
    const top = Object.entries(tally).sort((a, b) => b[1] - a[1]).slice(0, 6);
    const max = top[0][1];
    $("#tasteDna").innerHTML = top.map(([g, n]) => `<div class="dna-row"><span>${esc(g)}</span><span class="track"><i style="width:${n / max * 100}%"></i></span><span class="pctV">${Math.round(n / total * 100)}%</span></div>`).join("");

    const scores = {}, hits = {};
    liked.forEach((m) => (state.sim[m.id] || []).forEach((r) => {
      scores[r.id] = (scores[r.id] || 0) + r.blend;
      (hits[r.id] ||= []).push(r);
    }));
    const skip = new Set(liked.map((m) => m.id));
    const ranked = Object.entries(scores).filter(([id]) => !skip.has(id))
      .map(([id, sum]) => ({ id, score: sum / liked.length, hit: hits[id][0] }))
      .sort((a, b) => b.score - a.score).slice(0, 18);
    $("#tasteGrid").innerHTML = ranked.length ? ranked.map(({ id, score, hit }) => card(state.byId[id], {
      matchPct: Math.max(41, Math.min(99, Math.round(50 + 49 * score))),
      storyScore: hit.storyScore, latentScore: hit.latentScore, reasons: hit.reasons,
    })).join("") : `<div class="empty">Not enough overlap yet — add another title.</div>`;
  }
  function populatePairs() {
    const options = state.movies.map((m) => `<option value="${esc(m.id)}">${esc(m.title)} (${m.year})</option>`).join("");
    $("#pairA").innerHTML = `<option value="">Choose a title…</option>${options}`;
    $("#pairB").innerHTML = `<option value="">Choose a title…</option>${options}`;
  }
  function renderPair() {
    const a = $("#pairA").value, b = $("#pairB").value;
    if (!a || !b || a === b) { $("#pairGrid").innerHTML = `<div class="empty">Pick two different titles.</div>`; return; }
    const ma = Object.fromEntries((state.sim[a] || []).map((r) => [r.id, r.blend]));
    const mb = Object.fromEntries((state.sim[b] || []).map((r) => [r.id, r.blend]));
    const skip = new Set([a, b]);
    const ranked = state.movies.filter((m) => !skip.has(m.id)).map((m) => {
      const x = ma[m.id] ?? 0.1, y = mb[m.id] ?? 0.1;
      return { m, score: Math.min(x, y) * 0.65 + (x + y) / 2 * 0.35, x, y };
    }).sort((p, q) => q.score - p.score).slice(0, 12);
    $("#pairGrid").innerHTML = ranked.map(({ m, score, x, y }) => card(m, {
      matchPct: Math.max(41, Math.min(99, Math.round(50 + 49 * score))),
      storyScore: x, latentScore: y, reasons: ["works for both tastes"],
    }, false)).join("");
  }

  /* ------------------------------------------------------------- analytics */
  function renderHistogram(target, buckets, scope) {
    const max = Math.max(...buckets, 1);
    const total = buckets.reduce((a, b) => a + b, 0);
    target.innerHTML = buckets.map((n, i) => `<div class="hist-col" title="${i + 1}★ · ${num(n)} ratings">
      <div class="hist-bar" style="height:${Math.max(2, n / max * 100)}%"></div><span class="hist-label">${i + 1}</span></div>`).join("");
    return total;
  }
  function renderAnalytics() {
    if (!state.model) return;
    const id = state.labId || state.seedId || state.movies[0].id;
    const m = state.byId[id];
    if (!m) return;
    $("#labSeed").value = id;
    const f = state.model.factorization;
    $("#formulaGrid").innerHTML = [
      ["Item–item cosine", state.model.notes.cosineFormula, "TF‑IDF over plot, themes, tone, genres and studio; L2-normalized."],
      ["Rating prediction", state.model.notes.predictionFormula, "Biases plus the inner product of user and item factors."],
      ["SGD update", state.model.notes.updateRule, `η = ${f.learningRate}, λ = ${f.regularization}, ${f.epochs} epochs.`],
      ["Evaluation", state.model.notes.rmseFormula, "Held-out test split — lower is better."],
    ].map(([n, e, d]) => `<div class="formula"><div class="name">${esc(n)}</div><div class="eq">${esc(e)}</div><div class="desc">${esc(d)}</div></div>`).join("");
    $("#modelStats").innerHTML = [
      ["Catalog", `${state.model.catalogSize} titles`], ["TF‑IDF vocab", num(state.model.tfidf.vocabulary)],
      ["Observations", num(f.observations)], ["Train RMSE", f.trainRmse.toFixed(4)],
      ["Test RMSE", f.testRmse.toFixed(4)], ["Bias-only", f.biasOnlyRmse.toFixed(4)],
      ["Latent gain", `${f.improvementPct}% better`], ["Factors", f.factors],
    ].map(([k, v]) => `<div class="stat"><div class="k">${esc(k)}</div><div class="v">${esc(v)}</div></div>`).join("");
    const recs = state.sim[id] || [];
    $("#compareTable").innerHTML = recs.slice(0, 10).map((r) => `<div class="compare-item">
      <div class="top"><span>${esc(state.byId[r.id]?.title || r.id)}</span><b>${r.matchPct}%</b></div>
      <div class="bar-row"><span class="label">cosine</span><span class="track"><i style="width:${Math.round(r.storyScore * 100)}%"></i></span><span class="value">${r.storyScore.toFixed(2)}</span></div>
      <div class="bar-row"><span class="label">latent</span><span class="track blue"><i style="width:${Math.round(r.latentScore * 100)}%"></i></span><span class="value">${r.latentScore.toFixed(2)}</span></div>
      <div class="bar-row"><span class="label">blend</span><span class="track mix"><i style="width:${Math.round(r.blend * 100)}%"></i></span><span class="value">${r.blend.toFixed(2)}</span></div>
    </div>`).join("");
    const buckets = state.histScope === "global" ? state.model.globalDistribution : m.ratingDistribution;
    const total = renderHistogram($("#histogram"), buckets, state.histScope);
    const mean = buckets.reduce((a, n, i) => a + n * (i + 1), 0) / total;
    $("#histCaption").textContent = state.histScope === "global"
      ? `${num(total)} ratings · catalog mean ${mean.toFixed(2)}/10`
      : `${num(total)} ratings for ${m.title} · mean ${m.rating.toFixed(2)}/10`;
    const vec = m.latent || [];
    const maxV = Math.max(...vec.map(Math.abs), 0.01);
    $("#latentBars").innerHTML = vec.map((v, i) => `<div class="latent-col ${v >= 0 ? "pos" : "neg"}" title="dim ${i + 1}: ${v >= 0 ? "+" : ""}${v.toFixed(3)}"><i style="height:${Math.max(2, Math.abs(v) / maxV * 100)}%"></i></div>`).join("");
  }

  /* ------------------------------------------------------------- curator */
  function mentioned(text) {
    const q = ` ${norm(text)} `;
    let best = null;
    for (const m of state.movies) {
      const t = ` ${norm(m.title)} `;
      if (q.includes(t) && (!best || m.title.length > best.title.length)) best = m;
    }
    if (best) return best;
    const words = q.split(" ").filter(Boolean);
    for (const m of state.movies) {
      const parts = norm(m.title).split(" ").filter((w) => w.length > 3);
      if (parts.length > 1 && parts.every((w) => words.includes(w))) return m;
    }
    return null;
  }
  function curator(text) {
    const q = norm(text), words = new Set(q.split(" "));
    const title = mentioned(text);
    const mood = state.model.moodList.find((x) => words.has(norm(x)));
    const similar = ["similar", "like", "alike", "next", "more", "after"].some((w) => words.has(w));
    if (title && similar) return `If you loved ${title.title}, queue these next:\n\n` + (state.sim[title.id] || []).slice(0, 4).map((r, i) => `${i + 1}. ${state.byId[r.id].title} (${state.byId[r.id].year}) — ${r.matchPct}% match, ${r.reasons[0] || "strong story overlap"}`).join("\n");
    if (title) {
      if (words.has("director") || words.has("directed")) return `${title.title} (${title.year}) was directed by ${title.director}, starring ${title.cast.join(", ")}.`;
      if (words.has("cast") || words.has("stars") || words.has("starring")) return `${title.title} stars ${title.cast.join(", ")}.`;
      if (words.has("runtime") || words.has("long") || words.has("minutes")) return `${title.title} runs about ${title.runtime} ${title.type === "series" ? "minutes per episode" : "minutes"}.`;
      if (words.has("rating") || words.has("rated") || words.has("score")) return `${title.title} is rated ${title.rating.toFixed(1)}/10 from ${num(title.votes || title.ratingCount || 0)} votes. ${title.plot}`;
      if (words.has("genre") || words.has("mood") || words.has("vibe")) return `${title.title} is ${title.genres.join(", ")} with ${title.mood.join(", ").toLowerCase()} energy.`;
      return `${title.title} (${title.year}) — ${title.genres.join(", ")}, ${title.type}, ${title.rating.toFixed(1)}/10.\n\n${title.plot}`;
    }
    if (mood && ["something", "anything", "movie", "movies", "series", "show", "watch", "tonight", "night", "mood", "vibe"].some((w) => words.has(w)))
      return `For a ${mood.toLowerCase()} night:\n\n` + moodRank(mood).slice(0, 4).map((p, i) => `${i + 1}. ${p.m.title} (${p.m.year}) — ${p.m.genres[0]}, ${p.m.rating.toFixed(1)}/10, ${p.pct}% fit`).join("\n");
    const genre = Object.keys(state.model.genres).find((g) => words.has(norm(g)));
    if (genre && ["best", "top", "great", "good", "recommend"].some((w) => words.has(w)))
      return `The strongest ${genre} titles:\n\n` + state.movies.filter((m) => m.genres.includes(genre)).sort((a, b) => b.rating - a.rating).slice(0, 4).map((m, i) => `${i + 1}. ${m.title} (${m.year}) — ${m.rating.toFixed(1)}/10`).join("\n");
    if (words.has("together") || words.has("friend") || words.has("couple")) return "Open Watch Together in the sidebar, pick two films you each love, and I'll score the whole library against both tastes.";
    if (["hi", "hello", "hey"].some((w) => words.has(w))) return `Hey! I know all ${state.movies.length} titles in the index — ask about a plot, a director, what to watch next, or a mood.`;
    if (words.has("help") || q.includes("who are you")) return "Try:\n• What is RRR about?\n• Movies like Inception\n• Something for a dark night\n• Best Sci-Fi titles\n• Who directed Parasite?";
    if (!title) logNoMatch(text);
    return `I answer from the ${state.movies.length} indexed titles with no API key and no network call. Ask “What is Severance about?”, “Movies like Inception”, or “Best mind-bending series”.`;
  }
  function pushMsg(role, text) {
    const el = document.createElement("div");
    el.className = `msg ${role}`; el.textContent = text;
    $("#chatLog").appendChild(el); $("#chatLog").scrollTop = $("#chatLog").scrollHeight;
  }
  function sendChat(q) { q = String(q || "").trim(); if (!q) return; pushMsg("user", q); pushMsg("bot", curator(q)); }

  /* ------------------------------------------------------------- typeahead */
  function renderTypeahead(query) {
    const box = $("#typeahead"), q = norm(query);
    const matches = q ? state.movies.filter((m) => norm(m.title).includes(q)).slice(0, 8) : [];
    state.taIndex = -1;
    if (!matches.length) { box.hidden = true; box.innerHTML = ""; $("#topSearch").setAttribute("aria-expanded", "false"); return; }
    box.innerHTML = matches.map((m, i) => `<button type="button" role="option" data-i="${i}" data-id="${esc(m.id)}">${poster(m)}
      <span><span class="ty-title">${esc(m.title)}</span><span class="ty-sub">${m.year} · ${esc(m.genres.slice(0, 2).join(" / "))}</span></span></button>`).join("");
    box.hidden = false;
    $("#topSearch").setAttribute("aria-expanded", "true");
  }

  /* ------------------------------------------------------------- motion / ambient */
  function initAmbient() {
    const c = $("#ambient");
    if (!c || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const ctx = c.getContext("2d", { alpha: true });
    if (!ctx) return;
    let w = 0, h = 0, dpr = 1, raf = 0, t = 0;
    const dots = Array.from({ length: 36 }, () => ({
      x: Math.random(), y: Math.random(), r: 0.6 + Math.random() * 1.8,
      vx: (Math.random() - 0.5) * 0.00012, vy: (Math.random() - 0.5) * 0.00012, a: 0.12 + Math.random() * 0.25,
    }));
    function resize() {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      w = c.clientWidth; h = c.clientHeight;
      c.width = Math.floor(w * dpr); c.height = Math.floor(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    function draw() {
      t += 0.008;
      ctx.clearRect(0, 0, w, h);
      const g = ctx.createRadialGradient(w * (0.72 + Math.sin(t) * 0.03), h * 0.18, 0, w * 0.72, h * 0.18, Math.max(w, h) * 0.55);
      g.addColorStop(0, "rgba(124,140,255,0.13)");
      g.addColorStop(0.4, "rgba(167,139,250,0.06)");
      g.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
      const g2 = ctx.createRadialGradient(w * 0.18, h * 0.75, 0, w * 0.18, h * 0.75, Math.max(w, h) * 0.35);
      g2.addColorStop(0, "rgba(45,212,191,0.07)");
      g2.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = g2; ctx.fillRect(0, 0, w, h);
      for (const p of dots) {
        p.x += p.vx; p.y += p.vy;
        if (p.x < -0.05) p.x = 1.05; if (p.x > 1.05) p.x = -0.05;
        if (p.y < -0.05) p.y = 1.05; if (p.y > 1.05) p.y = -0.05;
        ctx.beginPath(); ctx.fillStyle = `rgba(167,139,250,${p.a})`;
        ctx.arc(p.x * w, p.y * h, p.r, 0, Math.PI * 2); ctx.fill();
      }
      ctx.strokeStyle = "rgba(124,140,255,0.035)"; ctx.lineWidth = 1;
      const gap = 96;
      for (let x = (t * 10) % gap; x < w; x += gap) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke(); }
      for (let y = (t * 10) % gap; y < h; y += gap) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke(); }
      raf = window.requestAnimationFrame(draw);
    }
    resize(); draw();
    window.addEventListener("resize", resize, { passive: true });
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) { cancelAnimationFrame(raf); }
      else { cancelAnimationFrame(raf); raf = requestAnimationFrame(draw); }
    });
  }

  function revealWithin(root = document) {
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const nodes = $$(".panel, .feature, .stat, .query-card, .result-hero, .genre-tile, .formula, .chat, .about-panel", root)
      .filter((n) => !n.dataset.revealed && !n.closest(".view[hidden]"));
    if (!nodes.length) return;
    nodes.forEach((n) => { n.dataset.revealed = "1"; });
    if (reduce) { nodes.forEach((n) => n.classList.add("reveal", "in")); return; }
    nodes.forEach((n) => n.classList.add("reveal"));
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { threshold: 0.08, rootMargin: "0px 0px -30px 0px" });
    nodes.forEach((n) => io.observe(n));
  }

  /* ------------------------------------------------------------- wiring */
  function bind() {
    $$(".nav-item").forEach((b) => b.onclick = () => go(b.dataset.view));
    $$("[data-goto]").forEach((b) => b.onclick = () => go(b.dataset.goto));
    $("#menuBtn").onclick = () => { $("#sidebar").classList.add("open"); $("#scrim").hidden = false; $("#menuBtn").setAttribute("aria-expanded", "true"); };
    $("#scrim").onclick = () => { $("#sidebar").classList.remove("open"); $("#scrim").hidden = true; $("#menuBtn").setAttribute("aria-expanded", "false"); };
    $("#overviewExplore").onclick = () => go("library");

    const top = $("#topSearch");
    top.addEventListener("input", () => renderTypeahead(top.value));
    top.addEventListener("keydown", (e) => {
      const box = $("#typeahead"), items = $$("button", box);
      if (e.key === "ArrowDown" && items.length) { e.preventDefault(); state.taIndex = (state.taIndex + 1) % items.length; items.forEach((b, i) => b.classList.toggle("sel", i === state.taIndex)); }
      else if (e.key === "ArrowUp" && items.length) { e.preventDefault(); state.taIndex = (state.taIndex - 1 + items.length) % items.length; items.forEach((b, i) => b.classList.toggle("sel", i === state.taIndex)); }
      else if (e.key === "Enter") {
        const chosen = !box.hidden && items[state.taIndex];
        if (chosen) { findSimilar(state.byId[chosen.dataset.id].title); top.value = ""; box.hidden = true; }
        else if (top.value.trim()) { findSimilar(top.value.trim()); top.value = ""; box.hidden = true; }
      } else if (e.key === "Escape") box.hidden = true;
    });
    $("#typeahead").addEventListener("click", (e) => {
      const b = e.target.closest("button[data-id]"); if (!b) return;
      const m = state.byId[b.dataset.id];
      top.value = ""; $("#typeahead").hidden = true; findSimilar(m.title);
    });
    document.addEventListener("click", (e) => { if (!e.target.closest(".top-search")) $("#typeahead").hidden = true; });
    document.addEventListener("keydown", (e) => {
      const tag = document.activeElement?.tagName;
      if (e.key === "/" && tag !== "INPUT" && tag !== "TEXTAREA" && tag !== "SELECT") { e.preventDefault(); top.focus(); }
    });
    $("#topSearchForm").addEventListener("submit", (e) => e.preventDefault());

    $("#discoverGo").onclick = () => findSimilar($("#discoverInput").value.trim());
    $("#discoverInput").addEventListener("keydown", (e) => { if (e.key === "Enter") findSimilar(e.target.value.trim()); });
    $$("#examples .chip-btn").forEach((b) => b.onclick = () => { $("#discoverInput").value = b.dataset.title; findSimilar(b.dataset.title); });

    document.addEventListener("click", (e) => {
      const like = e.target.closest("[data-like]");
      if (like) { e.stopPropagation(); toggleLike(like.dataset.like); return; }
      const cardEl = e.target.closest(".card[data-id]");
      if (cardEl) { setSeed(cardEl.dataset.id); go("discover"); }
    });
    document.addEventListener("keydown", (e) => {
      if ((e.key === "Enter" || e.key === " ") && e.target.classList.contains("card")) { e.preventDefault(); setSeed(e.target.dataset.id); go("discover"); }
    });

    ["libSearch", "libGenre", "libMood", "libType", "libDecade", "libSort"].forEach((id) => {
      const el = $(`#${id}`), evt = id === "libSearch" ? "input" : "change";
      el.addEventListener(evt, () => { state.libLimit = 48; renderLibrary(); });
    });
    $("#libMore").onclick = () => { state.libLimit += 48; renderLibrary(); };
    $("#clearLiked").onclick = () => { state.liked = []; save(LS_LIKED, []); $("#navLiked").textContent = "0"; renderMyList(); };
    $("#clearLocal").onclick = () => { localStorage.removeItem(LS_LIKED); localStorage.removeItem(LS_QUERIES); state.liked = []; $("#navLiked").textContent = "0"; renderMyList(); renderOverview(); };

    $("#pairGo").onclick = renderPair;
    [$("#pairA"), $("#pairB")].forEach((el) => el.addEventListener("change", renderPair));
    $("#labSeed").onchange = (e) => { state.labId = e.target.value; renderAnalytics(); };
    $$(".seg").forEach((b) => b.onclick = () => {
      state.histScope = b.dataset.dist;
      $$(".seg").forEach((x) => { const on = x === b; x.classList.toggle("active", on); x.setAttribute("aria-pressed", on ? "true" : "false"); });
      renderAnalytics();
    });
    $("#chatForm").addEventListener("submit", (e) => { e.preventDefault(); sendChat($("#chatInput").value); $("#chatInput").value = ""; });
    $$("#chatSuggestions button").forEach((b) => b.onclick = () => sendChat(b.textContent));
    window.addEventListener("hashchange", () => { const v = location.hash.slice(1); if (VIEW_NAMES.includes(v)) { go(v, false); revealWithin(); } });
  }

  /* ------------------------------------------------------------- init */
  async function init() {
    initAmbient();
    try { await loadData(); }
    catch (err) {
      $("#feature").innerHTML = `<div class="empty">Could not load artifacts. Serve this folder over HTTP (python -m http.server) — file:// cannot fetch JSON.</div>`;
      console.error("Cine AI load failed:", err); return;
    }
    state.liked = store(LS_LIKED, []).filter((id) => state.byId[id]);
    $("#navLiked").textContent = state.liked.length;
    $("#sideCount").textContent = state.movies.length;

    const genres = [...new Set(state.movies.flatMap((m) => m.genres))].sort();
    $("#libGenre").innerHTML += genres.map((g) => `<option>${esc(g)}</option>`).join("");
    $("#libMood").innerHTML += state.model.moodList.map((m) => `<option>${esc(m)}</option>`).join("");
    const decades = [...new Set(state.movies.map((m) => Math.floor(m.year / 10) * 10))].sort((a, b) => b - a);
    $("#libDecade").innerHTML += decades.map((d) => `<option value="${d}">${d}s</option>`).join("");
    $("#labSeed").innerHTML = state.movies.map((m) => `<option value="${esc(m.id)}">${esc(m.title)} (${m.year})</option>`).join("");

    bind();
    populatePairs();
    renderLibraryStats();
    renderLibrary();
    renderGenres();
    renderMood();
    renderMyList();
    state.seedId = "toy-story";
    state.labId = "toy-story";
    setSeed("toy-story", false);
    renderOverview();
    const hash = location.hash.slice(1);
    go(VIEW_NAMES.includes(hash) ? hash : "overview", false);
    revealWithin();
  }
  document.addEventListener("DOMContentLoaded", init);
})();
