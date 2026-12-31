"use strict";
/* Interactive Opponent Prep Desk (round 23).
   Turns the 311 precomputed watchcards (docs/watchcards.json, aggregates
   only) into the product the headline promises: pick any of 126
   opponent x map matchups, get up to 3 evidence-qualified prep slots —
   or an honest blank. No backend, no raw GRID data, no landing-spot or
   intent claims: cast origin only, verify in VOD. */

const pdEsc = (s) => String(s).replace(/[&<>\"']/g,
  (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const pdPct = (x) => Math.round(x * 100) + "%";
/* Round 29: callout naming + round evidence references
   (docs/callout-evidence.json). Modal nearest-anchor callout over the
   card's train casts; representative/counterexample are series/round/
   round-relative-time references only -- evidence reference, not a
   VOD link (no VOD URL exists in the source data). */
let PD_EVIDENCE = null;
function pdKey(c) { return [c.team, c.map, c.side, c.ability].join("|"); }
function pdEv(c) {
  return PD_EVIDENCE && PD_EVIDENCE.byKey ? PD_EVIDENCE.byKey[pdKey(c)] : null;
}
function pdPlace(c) {
  const e = pdEv(c);
  return e ? `nearest ${e.callout} (${c.zone})` : c.zone;
}
function pdRefText(r) {
  if (!r) return "none in train data";
  const t = r.round_time_s == null ? `event ${r.event_utc || "time n/a"}` : `t=${r.round_time_s}s after freezetime`;
  return `series ${r.series}, round ${r.round}, ${t}, cast nearest ${r.callout} — evidence reference, not a VOD link`;
}
function pdEvidenceText(c) {
  const e = pdEv(c);
  if (!e) return "callout evidence unavailable";
  const counter = e.counterexample ? pdRefText(e.counterexample)
    : "no counterexample in train data (no cast outside the modal callout)";
  return `callout ${e.callout} ${e.callout_train_hits}/${e.callout_train_sample} train casts; representative: ${pdRefText(e.representative)}; counterexample: ${counter}`;
}
function pdSchematicHtml(ws) {
  if (!PD_EVIDENCE || !PD_EVIDENCE.schematic_layout || !ws.cards.length) return "";
  const layout = PD_EVIDENCE.schematic_layout[ws.map] || [];
  const hot = {};
  ws.cards.forEach((c, i) => { const e = pdEv(c); if (e) hot[e.callout] = i + 1; });
  const dots = layout.map((a) => {
    const slot = hot[a.label];
    return `<span class="pd-callout-dot${slot ? " pd-callout-hot" : ""}" style="left:${a.u * 100}%;top:${a.v * 100}%" title="${pdEsc(a.label)}">${slot ? slot + " · " : ""}${pdEsc(a.label)}</span>`;
  }).join("");
  return `<div class="pd-schematic" role="img" aria-label="Neutral schematic callout layout for ${pdEsc(ws.map)}, numbered slots mark this matchup's watchcard callouts">
    <p class="meta"><strong>${pdEsc(ws.map)} callout schematic</strong> — original neutral layout from public callout anchor positions, not a map image, not to scale. Numbered labels are this matchup's watchcard callouts (cast origin, nearest anchor).</p>
    <div class="pd-schematic-box">${dots}</div></div>`;
}

function pdDistinctLabel(c) {
  if (c.distinctiveness === "different from league modal zone")
    return "differs from league modal zone — fragility warning: different-zone reads held 31.6% vs 79.7% league-default on unseen series (+30.8pp when matched by train-sample size); verify in VOD before prepping";
  if (c.distinctiveness === "no league baseline")
    return "no league baseline — distinctiveness unknown";
  return "league-default zone — default confirmation, generic prep covers it";
}

/* Plain-text prep sheet for Discord/Notion/coach docs. Pure function so
   the format is testable without a DOM. */
function pdSheetText(ws, url) {
  const lines = [
    `SKYLINE SCOUT | ${ws.team} — ${ws.map}`,
    `Review budget: 3 | Filled: ${ws.cards.length} of 3`,
    "",
  ];
  if (!ws.cards.length) {
    lines.push("No qualified watchcards for this matchup (0 of 3 slots filled).");
    lines.push("No candidate read met the evidence bar (train Wilson CI low >= 50%, n >= 12).");
    lines.push("Sheet left blank rather than padded with low-confidence filler (5 of 126 matchups ship blank).");
  }
  ws.cards.forEach((c, i) => {
    lines.push(`#${i + 1} ${c.side} ${c.ability} — cast from ${pdPlace(c)}`);
    lines.push(`WATCH: ${c.watch}`);
    lines.push(`EVIDENCE: ${c.evidence}; ${pdDistinctLabel(c)}`);
    lines.push(`CALLOUT EVIDENCE: ${pdEvidenceText(c)}`);
    lines.push(`VOD CHECK: ${c.check}`);
    lines.push(`PREP IF CONFIRMED: ${c.response}`);
    lines.push("LIMIT: cast origin only — not the landing spot, not intent.");
    lines.push("");
  });
  for (let i = ws.cards.length; i < 3; i++)
    lines.push(`#${i + 1} — withheld: no further read cleared the evidence bar.`);
  lines.push("Source: GRID aggregate cast evidence (817 series). Scope: cast origins only; verify in VOD.");
  if (url) lines.push(url);
  return lines.join("\n");
}

function pdCardHtml(c, i) {
  return `<article class="prep-card">
    <div class="prep-card-head"><span class="prep-slot">Slot ${i + 1}</span>
      <strong>${pdEsc(c.side)} ${pdEsc(c.ability)}</strong>
      <span class="prep-zone">cast from ${pdEsc(pdPlace(c))}</span>
      <span class="prep-share">${pdPct(c.train_share)}</span></div>
    <div class="bar" aria-hidden="true"><div class="fill" style="width:${c.train_share * 100}%"></div>
      <div class="ci" style="left:${c.train_ci_low * 100}%;width:${Math.max(0, (1 - c.train_ci_low)) * 100}%"></div></div>
    <dl class="prep-fields">
      <dt>Watch</dt><dd>${pdEsc(c.side + " " + c.ability + " cast from " + pdPlace(c))}</dd>
      <dt>Evidence</dt><dd>${pdEsc(c.evidence)} · ${pdEsc(pdDistinctLabel(c))}</dd>
      <dt>Callout + rounds</dt><dd>${pdEsc(pdEvidenceText(c))}</dd>
      <dt>VOD check</dt><dd>${pdEsc(c.check)}</dd>
      <dt>Prep if confirmed</dt><dd>${pdEsc(c.response)}</dd>
      <dt>Limit</dt><dd>Cast origin only — not the landing spot, not intent.</dd>
    </dl></article>`;
}

function pdRender(ws) {
  const head = `<h3>${pdEsc(ws.team)} — ${pdEsc(ws.map)}
    <span class="hint">${ws.cards.length} of 3 slots filled</span></h3>`;
  if (!ws.cards.length) {
    return head + `<div class="prep-blank" role="status">
      <p><strong>No qualified watchcards for this matchup (0 of 3 slots filled).</strong></p>
      <p>No candidate read met the evidence bar (train Wilson CI low ≥ 50%, n ≥ 12).
      Leaving this sheet blank rather than padding it with low-confidence filler
      (5 of 126 matchups ship blank).</p></div>`;
  }
  let html = head + pdSchematicHtml(ws) + ws.cards.map(pdCardHtml).join("");
  for (let i = ws.cards.length; i < 3; i++)
    html += `<p class="prep-withheld">Slot ${i + 1} — withheld: no further read cleared the evidence bar.</p>`;
  return html;
}

/* Counterplay Board (round 24, GPT-designed, Gemini narrative placement).
   Coach-owned decision layer over the same watchcards: Observe / Verify /
   Discuss / Abandon-the-read, manual Monitor / Prepare contingency / Pass
   (default Undecided — never an algorithmic recommendation). */
const PD_DECISIONS = { u: "Undecided", m: "Monitor", p: "Prepare contingency", x: "Pass" };

function pdBoardBlocks(c) {
  const discuss = c.distinctiveness === "different from league modal zone"
    ? "Fragility warning: different-zone reads held only 31.6% on unseen series (vs 79.7% league-default). Discuss only after the VOD check confirms recurrence; do not spend a prep slot on distinctiveness alone."
    : c.distinctiveness === "no league baseline"
    ? "Distinctiveness unknown: discuss information gathering first; do not build a counter on this read alone."
    : "League-default zone: generic prep covers it — discuss only whether your default already answers it before spending a slot.";
  return {
    observe: `${c.side} ${c.ability} cast from ${pdPlace(c)} (${c.evidence}). ${pdEvidenceText(c)}.`,
    verify: c.check,
    discuss,
    abandon: "Abandon the read if the cast origin does not recur in VOD, or current-round information contradicts it. Cast origin only — not the landing spot, not intent.",
  };
}

function pdBoardHtml(ws, decisions) {
  if (!ws.cards.length)
    return `<h3>Counterplay Board</h3><p class="prep-withheld">No board to build: this matchup ships an honest blank, so there is nothing to decide on.</p>`;
  const active = decisions.filter((d) => d !== "x").length;
  let html = `<h3>Counterplay Board <span class="hint">${active} of ${ws.cards.length} priorities active — evidence-backed observations, coach-selected responses</span></h3>`;
  html += ws.cards.map((c, i) => {
    const b = pdBoardBlocks(c);
    const btns = ["m", "p", "x"].map((k) =>
      `<button type="button" class="retry-btn pd-decision${decisions[i] === k ? " pd-chosen" : ""}" data-slot="${i}" data-decision="${k}" aria-pressed="${decisions[i] === k}">${PD_DECISIONS[k]}</button>`).join(" ");
    return `<article class="prep-card pd-board-card">
      <div class="prep-card-head"><span class="prep-slot">Priority ${i + 1}</span>
        <strong>${pdEsc(c.side)} ${pdEsc(c.ability)}</strong>
        <span class="prep-zone">cast from ${pdEsc(c.zone)}</span>
        <span class="prep-share">${pdPct(c.train_share)}</span></div>
      <dl class="prep-fields">
        <dt>Observe</dt><dd>${pdEsc(b.observe)}</dd>
        <dt>Verify</dt><dd>${pdEsc(b.verify)}</dd>
        <dt>Discuss</dt><dd>${pdEsc(b.discuss)}</dd>
        <dt>Abandon the read if</dt><dd>${pdEsc(b.abandon)}</dd>
        <dt>Decision</dt><dd><strong>${PD_DECISIONS[decisions[i]]}</strong> (manual, coach-owned) ${btns}</dd>
      </dl></article>`;
  }).join("");
  return html;
}

function pdBriefText(ws, decisions, url) {
  const lines = [`SKYLINE SCOUT TEAM BRIEF | ${ws.team} — ${ws.map}`, ""];
  if (!ws.cards.length) {
    lines.push("Honest blank: no qualified watchcards for this matchup (0 of 3). Nothing to prep; do not pad.");
  }
  ws.cards.forEach((c, i) => {
    if (decisions[i] === "x") return; /* Passed cards are excluded */
    const b = pdBoardBlocks(c);
    lines.push(`#${i + 1} [${PD_DECISIONS[decisions[i]]}] ${c.side} ${c.ability} — cast from ${pdPlace(c)}`);
    lines.push(`OBSERVE: ${b.observe}`);
    lines.push(`VERIFY: ${b.verify}`);
    lines.push(`DISCUSS: ${b.discuss}`);
    lines.push(`ABANDON IF: ${b.abandon}`);
    lines.push("");
  });
  lines.push("Decisions are manual and coach-owned, not algorithmic recommendations. Cast origin only; verify in VOD first.");
  if (url) lines.push(url);
  return lines.join("\n");
}

async function pdInit() {
  const teamSel = document.getElementById("prepTeam");
  const mapSel = document.getElementById("prepMap");
  const out = document.getElementById("prepSheet");
  const status = document.getElementById("prepStatus");
  const board = document.getElementById("prepBoard");
  if (!teamSel || !mapSel || !out) return;
  let data;
  try {
    const res = await fetch("docs/watchcards.json");
    if (!res.ok) throw new Error("HTTP " + res.status);
    data = await res.json();
    try {
      const er = await fetch("docs/callout-evidence.json");
      if (er.ok) {
        const ev = await er.json();
        ev.byKey = {};
        ev.entries.forEach((e) => { ev.byKey[e.key] = e; });
        PD_EVIDENCE = ev;
      }
    } catch { /* sector labels remain as fallback */ }
  } catch (err) {
    out.innerHTML = `<p class="meta" role="status">Prep Desk data could not load (${pdEsc(err.message)}).
      The same worksheets are in <a href="docs/watchcards.md">docs/watchcards.md</a>.</p>`;
    return;
  }
  const sheets = data.worksheets;
  const teams = [...new Set(sheets.map((w) => w.team))].sort();
  teamSel.innerHTML = teams.map((t) => `<option>${pdEsc(t)}</option>`).join("");
  const params = new URLSearchParams(location.search);
  let team = params.get("team"), map = params.get("map");
  /* Default "golden slice" when no deep-link params are given (presentation
     choice, disclosed): 3/3 slots filled, one different-from-league
     fragility card plus league-default cards on the same screen, a
     counterexample reference on all three cards, and the same slice the
     hero two-tier board already features, so landing matches the pitch.
     Explicit ?team=&map= deep links (including older ones) are untouched. */
  if (!sheets.some((w) => w.team === team && w.map === map)) { team = "Gentle Mates (2)"; map = "Haven"; }
  teamSel.value = team;

  function fillMaps() {
    const maps = sheets.filter((w) => w.team === teamSel.value).map((w) => w.map).sort();
    mapSel.innerHTML = maps.map((m) => `<option>${pdEsc(m)}</option>`).join("");
    if (maps.includes(map)) mapSel.value = map;
  }
  function current() {
    return sheets.find((w) => w.team === teamSel.value && w.map === mapSel.value);
  }
  let decisions = ["u", "u", "u"];
  const dParam = params.get("d") || "";
  if (/^[mpxu]{1,3}$/.test(dParam)) decisions = dParam.padEnd(3, "u").split("");
  function deepLink() {
    let u = location.origin + location.pathname +
      "?team=" + encodeURIComponent(teamSel.value) +
      "&map=" + encodeURIComponent(mapSel.value);
    if (decisions.some((d) => d !== "u")) u += "&d=" + decisions.join("");
    return u + "#prep-desk";
  }
  function show(push) {
    const ws = current();
    if (!ws) return;
    map = ws.map;
    out.innerHTML = pdRender(ws);
    if (board) board.innerHTML = pdBoardHtml(ws, decisions);
    if (push) history.replaceState(null, "", deepLink());
    status.textContent = `${ws.team} on ${ws.map}: ${ws.cards.length} of 3 prep slots filled.`;
  }
  fillMaps(); show(false);
  teamSel.addEventListener("change", () => { decisions = ["u", "u", "u"]; fillMaps(); show(true); });
  mapSel.addEventListener("change", () => { decisions = ["u", "u", "u"]; show(true); });
  if (board) board.addEventListener("click", (ev) => {
    const btn = ev.target.closest(".pd-decision");
    if (!btn) return;
    const slot = Number(btn.dataset.slot);
    decisions[slot] = decisions[slot] === btn.dataset.decision ? "u" : btn.dataset.decision;
    show(true);
    status.textContent = `Priority ${slot + 1}: ${PD_DECISIONS[decisions[slot]]} (manual decision, saved in the deep link).`;
  });
  const briefBtn = document.getElementById("prepBrief");
  if (briefBtn) briefBtn.addEventListener("click", async () => {
    const text = pdBriefText(current(), decisions, deepLink());
    try { await navigator.clipboard.writeText(text); status.textContent = "Team brief copied (Passed cards excluded) ✓"; }
    catch { status.textContent = text; }
  });

  document.getElementById("prepBlankExample").addEventListener("click", () => {
    const blank = sheets.find((w) => !w.cards.length);
    if (!blank) return;
    teamSel.value = blank.team; map = blank.map; fillMaps(); show(true);
  });
  document.getElementById("prepCopy").addEventListener("click", async () => {
    const text = pdSheetText(current(), deepLink());
    try { await navigator.clipboard.writeText(text); status.textContent = "Prep sheet copied ✓"; }
    catch {
      const ta = document.createElement("textarea");
      ta.value = text; document.body.appendChild(ta); ta.select();
      document.execCommand("copy"); ta.remove();
      status.textContent = "Prep sheet copied ✓";
    }
  });
  document.getElementById("prepShare").addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(deepLink()); status.textContent = "Deep link copied ✓"; }
    catch { status.textContent = deepLink(); }
  });
  document.getElementById("prepPrint").addEventListener("click", () => window.print());
}

if (typeof document !== "undefined") pdInit();
if (typeof module !== "undefined") module.exports = { pdSheetText, pdRender, pdDistinctLabel, pdBoardHtml, pdBriefText, pdBoardBlocks, PD_DECISIONS, pdPlace, pdEvidenceText, pdSchematicHtml, setEvidence: (ev) => { ev.byKey = {}; ev.entries.forEach((e) => { ev.byKey[e.key] = e; }); PD_EVIDENCE = ev; } };
