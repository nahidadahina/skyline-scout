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
      <div class="meta">${t.hits}/${t.sample} rounds · 95% CI ${pct(t.ci_low)}–${pct(t.ci_high)}
        · set at ~t+${t.avg_time_s}s · round win rate ${pct(t.round_win_rate)}</div>
    </div>`).join("");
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

async function refresh() {
  const params = new URLSearchParams({
    team: $("teamSel").value, map: $("mapSel").value, side: $("sideSel").value,
  });
  const report = await (await fetch("/api/report?" + params)).json();
  lastReport = report;
  $("datasetLabel").textContent = report.dataset;
  fillSelect($("teamSel"), report.facets.teams, "All opponents");
  fillSelect($("mapSel"), report.facets.maps, "All maps");
  fillSelect($("sideSel"), report.facets.sides, "Both sides");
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
  renderTendencies(report);
  renderOperator(report);
  $("antiList").innerHTML = report.anti_strat.map((c) => `<li>${c}</li>`).join("");
}

["teamSel", "mapSel", "sideSel"].forEach((id) =>
  $(id).addEventListener("change", refresh));

$("csvInput").addEventListener("change", async (ev) => {
  const file = ev.target.files[0];
  if (!file) return;
  const res = await fetch("/api/upload", { method: "POST", body: await file.text() });
  const data = await res.json();
  if (!res.ok) { alert("Import failed: " + data.error); return; }
  $("teamSel").value = ""; $("mapSel").value = ""; $("sideSel").value = "";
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

refresh().then(refresh); // second pass applies default team/map selection
