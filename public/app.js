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
  const VIEW_NAMES = ["overview", "discover", "library", "genres", "mood", "mylist", "together", "about"];
  const TITLES = {
    overview: "Overview", discover: "Discover", library: "Library", genres: "Genres",
    mood: "Mood Board", mylist: "My List", together: "Watch Together",
    about: "About",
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
    view: "overview", liked: [], seedId: null, detailId: null,
    mood: "Dark", libLimit: 48, taIndex: -1,
  };

  const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const norm = (s) => String(s || "").toLowerCase().normalize("NFKD").replace(/[^a-z0-9 ]+/g, " ").replace(/\s+/g, " ").trim();
  const num = (n) => Number(n || 0).toLocaleString("en-US");
  const compact = (n) => {
    n = Number(n || 0);
    if (n >= 1e9) return (n / 1e9).toFixed(1) + "B";
    if (n >= 1e6) return (n / 1e6).toFixed(1) + "M";
    if (n >= 1e3) return (n / 1e3).toFixed(1) + "K";
    return String(n);
  };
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
    return `<article class="card" data-id="${esc(m.id)}" tabindex="0" role="button" aria-label="Open details for ${esc(m.title)}">
      <div class="card-art">${poster(m)}
        ${rec ? `<span class="pct" aria-label="${rec.matchPct} percent match">${rec.matchPct}%</span>` : ""}
        <div class="card-actions"><button type="button" class="icon-btn ${liked ? "on" : ""}" data-like="${esc(m.id)}" aria-label="${liked ? "Remove from" : "Add to"} My List" aria-pressed="${liked ? "true" : "false"}">${liked ? "✓" : "+"}</button></div>
        <div class="card-overlay">${esc(m.title)}<small>${m.year} · ${esc(m.genres[0])}${m.imdbId ? " · IMDb" : ""}</small></div>
      </div>
      <div class="card-title">${esc(m.title)}</div><div class="card-sub">${esc(sub)}</div>${mini}
    </article>`;
  }

  /* ------------------------------------------------------------- detail modal */
  function detailGraph(m) {
    const dist = m.ratingDistribution || [];
    const peak = Math.max(1, ...dist);
    const total = dist.reduce((a, b) => a + b, 0);
    return `<div class="detail-graph" role="img" aria-label="Rating distribution for ${esc(m.title)}">
      ${dist.map((n, i) => `<div class="detail-graph-col" title="${i + 1} star: ${num(n)} ratings">
        <span class="detail-graph-count">${n ? num(n) : "·"}</span>
        <i style="height:${Math.max(4, Math.round(n / peak * 100))}%"></i>
        <span class="detail-graph-star">${i + 1}★</span>
      </div>`).join("")}
    </div>
    <div class="detail-graph-foot"><span>Based on <b>${num(total)}</b> IMDb ratings</span><span>Average <b>${m.rating.toFixed(1)}/10</b></span></div>`;
  }

  function openDetail(id) {
    const m = state.byId[id];
    if (!m) return;
    state.detailId = id;
    const liked = state.liked.includes(m.id);
    $("#detailBody").innerHTML = `
      <div class="detail-hero">
        ${poster(m, "detail-poster", true)}
        <div class="detail-info">
          <div class="eyebrow">${esc(m.type.toUpperCase())} · ${m.year} · ${esc(m.genres.slice(0, 3).join(" / "))}</div>
          <h2 id="detailTitle">${esc(m.title)}</h2>
          <div class="detail-tags">${m.mood.slice(0, 3).map((x) => `<span class="chip-btn">${esc(x)}</span>`).join("")}<span class="chip-btn">★ ${m.rating.toFixed(1)}/10</span>${m.imdbId ? `<span class="chip-btn">IMDb</span>` : ""}</div>
          <p class="detail-plot">${esc(m.plot)}</p>
          <div class="detail-facts">
            <span><b>${esc(m.director || "Various directors")}</b><small>Director</small></span>
            <span><b>${m.runtime} min</b><small>Runtime</small></span>
            <span><b>${esc(m.language)}</b><small>Language</small></span>
            <span><b>${m.cast.length ? esc(m.cast.slice(0, 3).join(", ")) : "—"}</b><small>Cast</small></span>
          </div>
        </div>
      </div>
      <div class="detail-section">
        <div class="eyebrow">AUDIENCE RATINGS</div>
        <h3>How viewers rated ${esc(m.title)}</h3>
        ${detailGraph(m)}
      </div>
      <div class="detail-actions">
        <button type="button" class="btn btn-primary" id="detailSimilar">Find similar <span aria-hidden="true">→</span></button>
        <button type="button" class="btn btn-ghost" id="detailLike" aria-pressed="${liked ? "true" : "false"}">${liked ? "✓ Saved" : "+ Save to My List"}</button>
        <button type="button" class="btn btn-ghost" id="detailLibrary">Back to library</button>
      </div>`;
    $("#detailSimilar").onclick = () => { closeDetail(); $("#discoverInput").value = m.title; setSeed(m.id); go("discover"); };
    $("#detailLike").onclick = () => toggleLike(m.id);
    $("#detailLibrary").onclick = () => { closeDetail(); go("library"); };
    $("#detailModal").hidden = false;
    document.body.classList.add("modal-open");
    $("#detailClose").focus();
  }

  function closeDetail() {
    const modal = $("#detailModal");
    if (!modal || modal.hidden) return;
    modal.hidden = true;
    document.body.classList.remove("modal-open");
    state.detailId = null;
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
    $("#featLike").onclick = () => toggleLike(m.id);

    const genres = state.model.genres;
    const rated = state.model.totalRatings;
    $("#overviewStats").innerHTML = [
      ["Catalog", state.model.catalogSize, "films + series"],
      ["Films", state.model.movies, "feature titles"],
      ["Series", state.model.series, "episodic titles"],
      ["Genres", Object.keys(genres).length, "taxonomy nodes"],
      ["IMDb ratings", compact(rated), `${num(rated)} votes`],
      ["Test RMSE", state.model.factorization.testRmse.toFixed(3), `vs ${state.model.factorization.biasOnlyRmse.toFixed(3)} baseline`],
    ].map(([k, v, sub]) => `<div class="stat"><div class="k">${esc(k)}</div><div class="v">${esc(v)}</div><div class="sub">${esc(sub)}</div></div>`).join("");

    const topRated = [...state.movies].sort((a, b) => (b.votes || b.ratingCount || 0) - (a.votes || a.ratingCount || 0) || b.rating - a.rating).slice(0, 6);
    $("#topRated").innerHTML = topRated.map((x) => card(x, null, false)).join("");
    renderHistogram($("#overviewHist"), state.model.globalDistribution, "global");
    $("#overviewHistCaption").textContent = `${num(state.model.totalRatings)} ratings across the full catalog · open the Library for per-title detail.`;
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
      ["Decades", decades.length], ["Ratings", compact(state.model.totalRatings)],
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
    const modalLike = $("#detailLike");
    if (modalLike && state.detailId === id) {
      const on = state.liked.includes(id);
      modalLike.textContent = on ? "✓ Saved" : "+ Save to My List";
      modalLike.setAttribute("aria-pressed", on ? "true" : "false");
      modalLike.classList.toggle("btn-primary", on);
      modalLike.classList.toggle("btn-ghost", !on);
    }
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

  /* ------------------------------------------------------------- data viz */
  function renderHistogram(target, buckets, scope) {
    const max = Math.max(...buckets, 1);
    const total = buckets.reduce((a, b) => a + b, 0);
    target.innerHTML = buckets.map((n, i) => `<div class="hist-col" title="${i + 1}★ · ${num(n)} ratings">
      <div class="hist-bar" style="height:${Math.max(2, n / max * 100)}%"></div><span class="hist-label">${i + 1}</span></div>`).join("");
    return total;
  }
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
      g.addColorStop(0, "rgba(159,232,255,0.14)");
      g.addColorStop(0.4, "rgba(205,186,255,0.07)");
      g.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
      const g2 = ctx.createRadialGradient(w * 0.18, h * 0.75, 0, w * 0.18, h * 0.75, Math.max(w, h) * 0.35);
      g2.addColorStop(0, "rgba(220,246,255,0.07)");
      g2.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = g2; ctx.fillRect(0, 0, w, h);
      for (const p of dots) {
        p.x += p.vx; p.y += p.vy;
        if (p.x < -0.05) p.x = 1.05; if (p.x > 1.05) p.x = -0.05;
        if (p.y < -0.05) p.y = 1.05; if (p.y > 1.05) p.y = -0.05;
        ctx.beginPath(); ctx.fillStyle = `rgba(220,246,255,${p.a})`;
        ctx.arc(p.x * w, p.y * h, p.r, 0, Math.PI * 2); ctx.fill();
      }
      ctx.strokeStyle = "rgba(220,246,255,0.045)"; ctx.lineWidth = 1;
      const size = 130, drift = (t * 9) % size;
      for (let y = -size; y < h + size; y += size) {
        for (let x = -size; x < w + size; x += size) {
          const cx = x + drift + ((y / size) % 2) * size / 2;
          const cy = y + drift * 0.6;
          ctx.beginPath();
          ctx.moveTo(cx, cy - size / 2); ctx.lineTo(cx + size / 2, cy);
          ctx.lineTo(cx, cy + size / 2); ctx.lineTo(cx - size / 2, cy);
          ctx.closePath(); ctx.stroke();
        }
      }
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
    const nodes = $$(".panel, .feature, .stat, .query-card, .result-hero, .genre-tile, .about-panel", root)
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
      if (cardEl) { openDetail(cardEl.dataset.id); }
    });
    document.addEventListener("keydown", (e) => {
      if ((e.key === "Enter" || e.key === " ") && e.target.classList.contains("card")) { e.preventDefault(); openDetail(e.target.dataset.id); }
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

    $("#detailClose").onclick = closeDetail;
    $$("#detailModal [data-close]").forEach((el) => el.addEventListener("click", closeDetail));
    document.addEventListener("keydown", (e) => {
      const modal = $("#detailModal");
      if (modal.hidden) return;
      if (e.key === "Escape") { e.preventDefault(); closeDetail(); return; }
      if (e.key !== "Tab") return;
      const items = $$("button, a[href], input, select, textarea, [tabindex]:not([tabindex='-1'])", $(".modal-card"))
        .filter((el) => !el.disabled && el.getClientRects().length);
      if (!items.length) return;
      const first = items[0], last = items[items.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });

    window.addEventListener("hashchange", () => { const v = location.hash.slice(1); if (VIEW_NAMES.includes(v)) { closeDetail(); go(v, false); revealWithin(); } });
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

    bind();
    populatePairs();
    renderLibraryStats();
    renderLibrary();
    renderGenres();
    renderMood();
    renderMyList();
    state.seedId = "toy-story";
    setSeed("toy-story", false);
    renderOverview();
    const hash = location.hash.slice(1);
    go(VIEW_NAMES.includes(hash) ? hash : "overview", false);
    revealWithin();
  }
  document.addEventListener("DOMContentLoaded", init);
})();
