"use strict";
/* Skyline Scout dashboard: filters -> /api/report -> heatmap + tendencies. */

const $ = (id) => document.getElementById(id);
let lastReport = null;

function fillSelect(sel, values, allLabel) {
  const current = sel.value;
  sel.innerHTML = "";
  const all = document.createElement("option");
  all.value = ""; all.textContent = allLabel;
  sel.appendChild(all);
  values.forEach((v) => {
    const o = document.createElement("option");
    o.value = v; o.textContent = v;
    sel.appendChild(o);
  });
  if (values.includes(current)) sel.value = current;
}

function pct(x) { return Math.round(x * 100) + "%"; }

function drawMap(report) {
  const canvas = $("mapCanvas");
  const ctx = canvas.getContext("2d");
  const W = canvas.width, H = canvas.height;
  ctx.clearRect(0, 0, W, H);

  // Zone outlines + labels (original abstract callouts).
  ctx.font = "600 15px system-ui";
  report.zones.forEach((z) => {
    const x = z.x / 100 * W, y = z.y / 100 * H;
    const w = z.w / 100 * W, h = z.h / 100 * H;
    ctx.strokeStyle = "#2a4a73"; ctx.lineWidth = 1.5;
    ctx.strokeRect(x, y, w, h);
    ctx.fillStyle = "rgba(143,176,212,.9)";
    ctx.fillText(z.name, x + 8, y + 20);
  });

  // Heat cells with radial falloff for a smooth density look.
  const grid = report.heatmap;
  const bins = grid.length;
  const max = Math.max(1, ...grid.flat());
  for (let r = 0; r < bins; r++) {
    for (let c = 0; c < bins; c++) {
      const v = grid[r][c];
      if (!v) continue;
      const cx = (c + 0.5) / bins * W, cy = (r + 0.5) / bins * H;
      const radius = W / bins * 1.6;
      const strength = v / max;
      const grad = ctx.createRadialGradient(cx, cy, 0, cx, cy, radius);
      const hue = 210 - strength * 190; // blue -> red as density rises
      grad.addColorStop(0, `hsla(${hue}, 95%, 55%, ${0.25 + strength * 0.65})`);
      grad.addColorStop(1, `hsla(${hue}, 95%, 55%, 0)`);
      ctx.fillStyle = grad;
      ctx.beginPath(); ctx.arc(cx, cy, radius, 0, Math.PI * 2); ctx.fill();
    }
  }

  // Operator setups as diamonds.
  report.operator_points.forEach((p) => {
    const x = p.x / 100 * W, y = p.y / 100 * H, s = 6;
    ctx.fillStyle = "#ffb340";
    ctx.beginPath();
    ctx.moveTo(x, y - s); ctx.lineTo(x + s, y); ctx.lineTo(x, y + s);
    ctx.lineTo(x - s, y); ctx.closePath(); ctx.fill();
  });
}

function renderTendencies(report) {
  const box = $("tendencyList");
  if (!report.tendencies.length) {
    box.innerHTML = "<p class='meta'>No utility events match these filters.</p>";
    return;
  }
  box.innerHTML = report.tendencies.map((t) => `
    <div class="tendency">
      <div class="head">
        <span><strong>${t.ability}</strong> → ${t.zone}</span>
        <span class="share">${pct(t.share)}</span>
      </div>
      <div class="bar">
        <div class="fill" style="width:${t.share * 100}%"></div>
        <div class="ci" style="left:${t.ci_low * 100}%;width:${(t.ci_high - t.ci_low) * 100}%"></div>
      </div>
      <div class="meta">${t.hits}/${t.sample} events (${t.hit_rounds} distinct rounds) · 95% CI ${pct(t.ci_low)}–${pct(t.ci_high)}
        · set at ~t+${t.avg_time_s}s · round win rate ${pct(t.round_win_rate)}</div>
    </div>`).join("");
}

function renderBrief(report) {
  const box = $("briefCard");
  const card = report.brief_card;
  if (!card || !card.top_tendencies.length) {
    box.innerHTML = "<p class='meta'>No tendencies yet — scout more rounds.</p>";
    return;
  }
  const rows = card.top_tendencies.map((t, i) => `
    <div class="brief-row">
      <div class="head"><span><strong>#${i + 1} ${t.ability} → ${t.zone}</strong></span>
        <span class="share">${pct(t.share)}</span></div>
      <div class="meta">${t.hits}/${t.sample} events (${t.hit_rounds} rounds) ·
        95% CI ${pct(t.ci_low)}–${pct(t.ci_high)} · confidence: ${t.confidence}</div>
      <div class="brief-action">▶ ${t.action}</div>
      ${t.warning ? `<div class="brief-warn">⚠ ${t.warning}</div>` : ""}
    </div>`).join("");
  const weaknesses = report.filters.mode === "self"
    ? `<h3>Our predictability weaknesses</h3><ul class="brief-list">` +
      card.self_scout_weaknesses.map((w) => `<li>${w}</li>`).join("") + "</ul>"
    : "";
  box.innerHTML = rows +
    `<h3>Recommended adjustments</h3><ul class="brief-list">` +
    card.adjustments.map((a) => `<li>${a}</li>`).join("") + "</ul>" +
    weaknesses;
}

function renderOperator(report) {
  const p = report.operator_profile;
  const box = $("operatorPanel");
  if (!p.sample) {
    box.innerHTML = "<p class='meta'>No Operator rounds match these filters.</p>";
    return;
  }
  const max = Math.max(...Object.values(p.timing_buckets));
  const buckets = Object.entries(p.timing_buckets).map(([name, count]) => `
    <div class="bucket"><span class="name">${name}</span>
      <div class="bar"><div class="fill" style="width:${count / max * 100}%"></div></div>
      <span class="count">${count} (${pct(count / p.sample)})</span></div>`).join("");
  const zones = p.top_zones.map((z) => `${z.zone} ${pct(z.share)}`).join(" · ");
  box.innerHTML = `
    <p class="meta" style="margin-top:0">Primary holder: <strong>${p.primary_role}</strong> ·
      style: <strong>${p.style}</strong> · ${p.sample} Operator rounds ·
      round win rate ${pct(p.round_win_rate)}</p>
    ${buckets}
    <p class="meta">Favourite angles: ${zones}</p>`;
}

function renderPlayers(report) {
  const box = $("playerPanel");
  if (!report.has_player_identity) {
    box.innerHTML = "<p class='meta'>No player identity in this dataset — " +
      "profiles above are role-level only. Add a player/player_id column " +
      "to the CSV for per-player profiles.</p>";
    return;
  }
  if (!report.operator_profiles_by_player.length) {
    box.innerHTML = "<p class='meta'>No per-player Operator rounds match.</p>";
    return;
  }
  box.innerHTML = "<h3>Per-player Operator profiles</h3>" +
    report.operator_profiles_by_player.map((p) => `
      <div class="tendency"><div class="head">
        <span><strong>${p.player}</strong> (${p.team} · ${p.role})</span>
        <span class="share">${pct(p.early_share)} early</span></div>
      <div class="meta">${p.sample} Operator rounds · ${p.style} ·
        favourite ${p.top_zones[0].zone} ${pct(p.top_zones[0].share)} ·
        round win rate ${pct(p.round_win_rate)}</div></div>`).join("");
}

function renderComparison(report) {
  const comparison = report.cross_team_comparison;
  const sel = $("abilitySel"), box = $("comparisonPanel");
  const current = sel.value;
  const abilities = Array.isArray(comparison?.abilities) ? comparison.abilities : [];
  sel.innerHTML = "";
  abilities.forEach((item) => {
    if (!item?.ability) return;
    const option = document.createElement("option");
    const count = item.teams_with_sample;
    option.value = item.ability;
    option.textContent = `${item.ability} (${count} ${count === 1 ? "team" : "teams"} · n=${item.pooled_sample})`;
    sel.appendChild(option);
  });
  const values = Array.from(sel.options, (option) => option.value);
  const selected = current || comparison?.ability || "";
  if (selected && !values.includes(selected)) {
    const option = document.createElement("option");
    option.value = selected; option.textContent = `${selected} (no sample)`;
    sel.appendChild(option);
  } else if (!selected) {
    const option = document.createElement("option");
    option.value = ""; option.textContent = "No abilities available";
    sel.appendChild(option);
  }
  sel.value = selected;
  sel.disabled = !selected && !values.length;

  const teams = Array.isArray(comparison?.teams) ? comparison.teams
    : Array.isArray(comparison?.rows) ? comparison.rows : [];
  const pooled = comparison?.pooled;
  if (!teams.length && !pooled) {
    box.innerHTML = "<p class='meta'>No cross-team comparison available for these filters.</p>";
    return;
  }
  function row(t, isPooled) {
    const name = t.team || (isPooled ? "All teams (pooled)" : "Unknown team");
    if (!Number.isFinite(t.sample) || t.sample <= 0 || !Number.isFinite(t.share)) {
      const message = t.sample === 0 ? "No sample for this ability — not 0%." : "Comparison data unavailable.";
      return `<div class="tendency comparison-row${isPooled ? " pooled" : ""}">
        <div class="head"><strong>${name}</strong></div>
        <div class="meta">${message}</div></div>`;
    }
    const share = Math.max(0, Math.min(1, t.share));
    const hasCI = Number.isFinite(t.ci_low) && Number.isFinite(t.ci_high);
    const low = hasCI ? Math.max(0, Math.min(1, t.ci_low)) : 0;
    const high = hasCI ? Math.max(low, Math.min(1, t.ci_high)) : 0;
    const rounds = Number.isFinite(t.hit_rounds)
      ? ` (${t.hit_rounds}${Number.isFinite(t.sample_rounds) ? `/${t.sample_rounds}` : ""} distinct rounds)` : "";
    const delta = Number.isFinite(t.delta_vs_pooled)
      ? ` · Δ vs pooled ${t.delta_vs_pooled > 0 ? "+" : ""}${(t.delta_vs_pooled * 100).toFixed(1)} pp` : "";
    return `<div class="tendency comparison-row${isPooled ? " pooled" : ""}">
      <div class="head"><span><strong>${name}</strong> → ${t.zone || "Unknown zone"}</span>
        <span class="share">${pct(share)}</span></div>
      <div class="bar"><div class="fill" style="width:${share * 100}%"></div>
        ${hasCI ? `<div class="ci" style="left:${low * 100}%;width:${(high - low) * 100}%"></div>` : ""}</div>
      <div class="meta">${Number.isFinite(t.hits) ? t.hits : "–"}/${t.sample} events${rounds} ·
        ${hasCI ? `95% CI ${pct(low)}–${pct(high)}` : "CI unavailable"}${delta}</div></div>`;
  }
  box.innerHTML = teams.filter((t) => t && typeof t === "object").map((t) => row(t, false)).join("") +
    (pooled && typeof pooled === "object" ? row(pooled, true) : "");
  if (!box.innerHTML) box.innerHTML = "<p class='meta'>No cross-team comparison available for these filters.</p>";
}

let refreshId = 0;
async function refresh() {
  const id = ++refreshId;
  const params = new URLSearchParams({
    team: $("teamSel").value, map: $("mapSel").value, side: $("sideSel").value,
    player: $("playerSel").value, mode: $("modeSel").value, ability: $("abilitySel").value,
  });
  const report = await (await fetch("/api/report?" + params)).json();
  if (id !== refreshId) return;
  lastReport = report;
  $("datasetLabel").textContent = report.dataset;
  fillSelect($("teamSel"), report.facets.teams, "All opponents");
  fillSelect($("mapSel"), report.facets.maps, "All maps");
  fillSelect($("sideSel"), report.facets.sides, "Both sides");
  fillSelect($("playerSel"), report.facets.players || [], "All players");
  if (!$("teamSel").value && report.facets.teams.length) {
    $("teamSel").value = report.facets.teams[0];
  }
  if (!$("mapSel").value && report.facets.maps.length) {
    $("mapSel").value = report.facets.maps.includes("Harbor")
      ? "Harbor" : report.facets.maps[0];
  }
  const e = report.evidence;
  $("evidenceLine").textContent =
    `Evidence: ${e.events} events · ${e.rounds} rounds · ${e.matches} matches · ` +
    `${e.utility_events} utility placements · ${e.operator_events} Operator setups`;
  drawMap(report);
  renderBrief(report);
  renderTendencies(report);
  renderComparison(report);
  renderOperator(report);
  renderPlayers(report);
  $("antiTitle").textContent = report.filters.mode === "self"
    ? "Predictability risks (self-scout)" : "Anti-strat calls";
  $("teamLabel").firstChild.textContent =
    report.filters.mode === "self" ? "Our team " : "Opponent ";
  $("methodNote").textContent = report.methodology_note || "";
  $("antiList").innerHTML = report.anti_strat.map((c) => `<li>${c}</li>`).join("");
}

["teamSel", "mapSel", "sideSel", "playerSel", "modeSel", "abilitySel"].forEach((id) =>
  $(id).addEventListener("change", refresh));

$("csvInput").addEventListener("change", async (ev) => {
  const file = ev.target.files[0];
  if (!file) return;
  const res = await fetch("/api/upload", { method: "POST", body: await file.text() });
  const data = await res.json();
  if (!res.ok) { alert("Import failed: " + data.error); return; }
  $("teamSel").value = ""; $("mapSel").value = ""; $("sideSel").value = "";
  $("playerSel").value = ""; $("abilitySel").value = "";
  await refresh();
  $("abilitySel").value = "";
  refresh();
});

$("exportBtn").addEventListener("click", () => {
  const blob = new Blob([JSON.stringify(lastReport, null, 2)],
                        { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "skyline-scout-report.json";
  a.click();
  URL.revokeObjectURL(a.href);
});

refresh().then(() => { // second pass applies default team/map selection
  $("abilitySel").value = "";
  return refresh();
});

$("pngBtn").addEventListener("click", () => {
  // Compose a shareable brief image: heatmap + provenance footer.
  const src = $("mapCanvas");
  const out = document.createElement("canvas");
  out.width = src.width; out.height = src.height + 64;
  const ctx = out.getContext("2d");
  ctx.fillStyle = "#081426"; ctx.fillRect(0, 0, out.width, out.height);
  ctx.drawImage(src, 0, 0);
  ctx.fillStyle = "#e8f1fc"; ctx.font = "600 16px system-ui";
  const f = lastReport ? lastReport.filters : {};
  ctx.fillText(`Skyline Scout · ${f.mode || "opponent"} · ${f.team || "all teams"} · ` +
    `${f.map || "all maps"} · ${f.side || "both sides"}`, 14, src.height + 26);
  ctx.fillStyle = "#ffb340"; ctx.font = "14px system-ui";
  ctx.fillText(($("datasetLabel").textContent || "") + " · " +
    ($("evidenceLine").textContent || ""), 14, src.height + 50);
  out.toBlob((blob) => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "skyline-scout-heatmap.png";
    a.click();
    URL.revokeObjectURL(a.href);
  });
});

$("printBtn").addEventListener("click", () => window.print());
