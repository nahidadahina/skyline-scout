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

function pdDistinctLabel(c) {
  if (c.distinctiveness === "different from league modal zone")
    return "differs from league modal zone — opponent-specific signal";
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
    lines.push(`#${i + 1} ${c.side} ${c.ability} — cast from ${c.zone}`);
    lines.push(`WATCH: ${c.watch}`);
    lines.push(`EVIDENCE: ${c.evidence}; ${pdDistinctLabel(c)}`);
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
      <span class="prep-zone">cast from ${pdEsc(c.zone)}</span>
      <span class="prep-share">${pdPct(c.train_share)}</span></div>
    <div class="bar" aria-hidden="true"><div class="fill" style="width:${c.train_share * 100}%"></div>
      <div class="ci" style="left:${c.train_ci_low * 100}%;width:${Math.max(0, (1 - c.train_ci_low)) * 100}%"></div></div>
    <dl class="prep-fields">
      <dt>Watch</dt><dd>${pdEsc(c.watch)}</dd>
      <dt>Evidence</dt><dd>${pdEsc(c.evidence)} · ${pdEsc(pdDistinctLabel(c))}</dd>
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
  let html = head + ws.cards.map(pdCardHtml).join("");
  for (let i = ws.cards.length; i < 3; i++)
    html += `<p class="prep-withheld">Slot ${i + 1} — withheld: no further read cleared the evidence bar.</p>`;
  return html;
}

async function pdInit() {
  const teamSel = document.getElementById("prepTeam");
  const mapSel = document.getElementById("prepMap");
  const out = document.getElementById("prepSheet");
  const status = document.getElementById("prepStatus");
  if (!teamSel || !mapSel || !out) return;
  let data;
  try {
    const res = await fetch("docs/watchcards.json");
    if (!res.ok) throw new Error("HTTP " + res.status);
    data = await res.json();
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
  if (!sheets.some((w) => w.team === team && w.map === map)) { team = "Sentinels"; map = "Lotus"; }
  teamSel.value = team;

  function fillMaps() {
    const maps = sheets.filter((w) => w.team === teamSel.value).map((w) => w.map).sort();
    mapSel.innerHTML = maps.map((m) => `<option>${pdEsc(m)}</option>`).join("");
    if (maps.includes(map)) mapSel.value = map;
  }
  function current() {
    return sheets.find((w) => w.team === teamSel.value && w.map === mapSel.value);
  }
  function deepLink() {
    return location.origin + location.pathname +
      "?team=" + encodeURIComponent(teamSel.value) +
      "&map=" + encodeURIComponent(mapSel.value) + "#prep-desk";
  }
  function show(push) {
    const ws = current();
    if (!ws) return;
    map = ws.map;
    out.innerHTML = pdRender(ws);
    if (push) history.replaceState(null, "", deepLink());
    status.textContent = `${ws.team} on ${ws.map}: ${ws.cards.length} of 3 prep slots filled.`;
  }
  fillMaps(); show(false);
  teamSel.addEventListener("change", () => { fillMaps(); show(true); });
  mapSel.addEventListener("change", () => show(true));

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
if (typeof module !== "undefined") module.exports = { pdSheetText, pdRender, pdDistinctLabel };
