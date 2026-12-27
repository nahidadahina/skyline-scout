"use strict";
/* Blind Prep Challenge (round 27).
   Two frozen tendencies, one prep slot: which one held on unseen series?
   Pairs are curated same-ability contrasts (one held, one collapsed)
   from docs/blind-challenge.json — aggregates only, cast origin only.
   Pre-pick rendering uses train fields only; holdout values are
   rendered only after the pick. Curated contrasts, not prevalence:
   most strong habits hold in the full corpus (168 vs 17). */

const bcEsc = (s) => String(s).replace(/[&<>"']/g,
  (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const bcPct = (x) => Math.round(x * 100) + "%";

/* mulberry32: small deterministic PRNG so a session is reproducible
   from its seed (shareable via ?challenge=<seed>). */
function bcRng(seed) {
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/* Deal 3 distinct pairs; flip each pair's left/right order. Pure
   function of (pairs, seed) so sessions are testable. */
function bcDeal(pairs, seed) {
  const rng = bcRng(seed);
  const idx = pairs.map((_, i) => i);
  for (let i = idx.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [idx[i], idx[j]] = [idx[j], idx[i]];
  }
  return idx.slice(0, 3).map((i) => {
    const cards = pairs[i].cards.slice();
    if (rng() < 0.5) cards.reverse();
    return { ability: pairs[i].ability, cards };
  });
}

/* Pre-pick card: train evidence only. No outcome fields are read here. */
function bcCardHtml(card, label) {
  return `<button type="button" class="bc-card" data-pick="${label}"
      aria-label="Spend the prep slot on ${bcEsc(card.team)} ${bcEsc(card.map)}">
    <span class="bc-team">${bcEsc(card.team)} — ${bcEsc(card.map)}</span>
    <span class="bc-what">${bcEsc(card.side)} ${bcEsc(card.ability)} cast from ${bcEsc(card.zone)}</span>
    <span class="bc-share">${bcPct(card.train_share)}</span>
    <span class="bc-n">train ${card.train_hits}/${card.train_sample} casts</span>
    <span class="bc-cta">Spend the prep slot here</span>
  </button>`;
}

function bcRevealHtml(card, picked) {
  const held = card.verdict === "held";
  return `<div class="bc-card bc-revealed ${held ? "bc-held" : "bc-collapsed"}">
    <span class="bc-team">${bcEsc(card.team)} — ${bcEsc(card.map)}${picked ? " · your pick" : ""}</span>
    <span class="bc-what">${bcEsc(card.side)} ${bcEsc(card.ability)} cast from ${bcEsc(card.zone)}</span>
    <span class="bc-share">${bcPct(card.train_share)} → ${bcPct(card.holdout_share)}</span>
    <span class="bc-n">train ${card.train_hits}/${card.train_sample} · unseen series ${card.holdout_hits}/${card.holdout_sample}</span>
    <span class="bc-verdict">${held ? "HELD — the slot was well spent" : "COLLAPSED — do not act"}</span>
  </div>`;
}

(function () {
  const board = document.getElementById("bcBoard");
  if (!board) return;
  const status = document.getElementById("bcStatus");
  let manifest = null, rounds = [], round = 0, score = 0, seed = 0;

  function start(newSeed) {
    seed = newSeed;
    rounds = bcDeal(manifest.pairs, seed);
    round = 0; score = 0;
    renderRound();
  }

  function renderRound() {
    const r = rounds[round];
    status.textContent = `Round ${round + 1} of 3 · score ${score}/${round} · ` +
      `same ability (${r.ability}), matched train evidence — one held, one collapsed.`;
    board.innerHTML = `<div class="bc-pair">${bcCardHtml(r.cards[0], 0)}` +
      `<div class="bc-vs" aria-hidden="true">one slot</div>${bcCardHtml(r.cards[1], 1)}</div>`;
    board.querySelectorAll("[data-pick]").forEach((btn) => {
      btn.addEventListener("click", () => pick(Number(btn.dataset.pick)));
    });
  }

  function pick(i) {
    const r = rounds[round];
    const correct = r.cards[i].verdict === "held";
    if (correct) score += 1;
    const last = round === 2;
    status.textContent = (correct
      ? "Right — that habit held on unseen series."
      : "That habit collapsed on unseen series; the slot was wasted.") +
      ` Score ${score}/${round + 1}.`;
    board.innerHTML = `<div class="bc-pair">${bcRevealHtml(r.cards[0], i === 0)}` +
      `<div class="bc-vs" aria-hidden="true">one slot</div>${bcRevealHtml(r.cards[1], i === 1)}</div>` +
      `<p class="meta">Train share alone could not tell these apart — that is why ` +
      `Skyline Scout freezes tendencies and grades them on unseen series before ` +
      `spending prep slots (fixed-budget yield 66.9% vs 40.0% for naive frequency).</p>` +
      `<div class="prep-controls">` +
      (last
        ? `<button type="button" id="bcAgain" class="retry-btn">Play again (new deal)</button>
           <a class="retry-btn" href="#prep-desk">Open the Prep Desk</a>`
        : `<button type="button" id="bcNext" class="retry-btn">Next round</button>`) +
      `<button type="button" id="bcShare" class="retry-btn">Copy challenge link</button></div>` +
      (last ? `<p class="meta"><strong>Final score ${score}/3.</strong> Curated contrasts, ` +
        `not prevalence — in the full corpus 168 strong habits held vs 17 collapsed, ` +
        `which is exactly why the pairs are matched. Method: ` +
        `<a href="docs/blind-challenge.md">docs/blind-challenge.md</a>.</p>` : "");
    const next = document.getElementById("bcNext");
    if (next) next.addEventListener("click", () => { round += 1; renderRound(); });
    const again = document.getElementById("bcAgain");
    if (again) again.addEventListener("click", () =>
      start(Math.floor(Math.random() * 1e9)));
    document.getElementById("bcShare").addEventListener("click", async (ev) => {
      const url = `${location.origin}${location.pathname}?challenge=${seed}#blind-challenge`;
      try { await navigator.clipboard.writeText(url); ev.target.textContent = "Link copied"; }
      catch (e) { ev.target.textContent = url; }
    });
  }

  fetch("docs/blind-challenge.json")
    .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then((data) => {
      manifest = data;
      const param = new URLSearchParams(location.search).get("challenge");
      const fromUrl = param !== null && /^\d+$/.test(param);
      start(fromUrl ? Number(param) : Math.floor(Math.random() * 1e9));
    })
    .catch(() => {
      status.textContent = "Challenge data could not be loaded (needs HTTP); " +
        "the pairs and gates are in docs/blind-challenge.md.";
    });
})();
