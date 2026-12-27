"use strict";
/* Opponent Map-Pool Prep Planner (round 25, GPT-proposed).
   Allocates 15/30/45/60 analyst minutes across an opponent's candidate
   maps from train-side watchcards only. 5-minute blocks are a planning
   assumption, not measured prep time. Not optimal, not a map-veto or
   map-strength claim; holdout outcomes never select tasks; unused
   capacity is left unused. Mirrors tools/prep_planner.py. */

const ppEsc = (s) => String(s).replace(/[&<>"']/g,
  (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function ppTier(c) {
  if (c.league_same_zone === false) return 0;
  if (c.train_ci_low >= 0.70) return 1;
  return 2;
}
function ppTask(c) {
  return ppTier(c) < 2 ? "Prepare contingency" : "Verify before committing";
}
function ppEligible(worksheets, team, maps) {
  const tasks = [];
  for (const ws of worksheets) {
    if (ws.team !== team || (maps && !maps.includes(ws.map))) continue;
    for (const c of ws.cards) tasks.push({ ...c, tier: ppTier(c), task: ppTask(c) });
  }
  tasks.sort((a, b) => a.tier - b.tier || b.train_ci_low - a.train_ci_low ||
    a.map.localeCompare(b.map) || a.side.localeCompare(b.side) ||
    a.ability.localeCompare(b.ability) || a.zone.localeCompare(b.zone));
  return tasks;
}
function ppAllocate(worksheets, team, minutes, pinned, maps) {
  const capacity = minutes / 5;
  const tasks = ppEligible(worksheets, team, maps);
  const scheduled = [], perMap = {};
  const take = (c) => { scheduled.push(c); perMap[c.map] = (perMap[c.map] || 0) + 1; };
  if (pinned && capacity) {
    const first = tasks.find((c) => c.map === pinned);
    if (first) take(first);
  }
  for (const cap of [1, 2, 3]) {
    for (const c of tasks) {
      if (scheduled.length >= capacity) break;
      if (scheduled.includes(c) || (perMap[c.map] || 0) >= cap) continue;
      take(c);
    }
  }
  return { team, minutes, capacity, scheduled,
    displaced: tasks.filter((c) => !scheduled.includes(c)),
    unused: capacity - scheduled.length };
}
function ppAgendaText(plan) {
  const lines = [
    `SKYLINE SCOUT | Map-Pool Prep Plan — ${plan.team}`,
    `Budget: ${plan.minutes} min (${plan.capacity} x 5-min blocks, planning assumption) | Scheduled: ${plan.scheduled.length} | Unused: ${plan.unused * 5} min`,
    "",
  ];
  plan.scheduled.forEach((c, i) => {
    lines.push(`${i * 5}-${(i + 1) * 5} min · ${c.map} · [${c.task}] ${c.side} ${c.ability} cast from ${c.zone} (${c.evidence}; ${c.distinctiveness})`);
  });
  if (!plan.scheduled.length)
    lines.push("No eligible evidence-qualified tasks for the selected maps — plan left blank rather than padded.");
  if (plan.displaced.length)
    lines.push("", `Displaced by the budget (${plan.displaced.length}): ` +
      plan.displaced.map((c) => `${c.map} ${c.ability}`).join(", "));
  lines.push("", "Allocation is a planning aid, not optimal and not a map-veto or map-strength claim. Cast origin only; verify in VOD.");
  return lines.join("\n");
}
function ppHtml(plan) {
  const rows = plan.scheduled.map((c, i) =>
    `<tr><td>${i * 5}-${(i + 1) * 5} min</td><td>${ppEsc(c.map)}</td>` +
    `<td>${ppEsc(c.task)}</td><td>${ppEsc(c.side)} ${ppEsc(c.ability)} · ${ppEsc(c.zone)}</td>` +
    `<td>${ppEsc(c.evidence)} · ${ppEsc(c.distinctiveness)}</td></tr>`).join("");
  const empty = plan.scheduled.length ? "" :
    `<p class="meta">No eligible tasks for the selected maps — honest blank, nothing padded.</p>`;
  return `${empty}<div class="table-wrap"><table><thead><tr><th>Block</th><th>Map</th>` +
    `<th>Task</th><th>Read</th><th>Evidence</th></tr></thead><tbody>${rows}</tbody></table></div>` +
    `<p class="meta">${plan.scheduled.length} of ${plan.capacity} blocks scheduled · ` +
    `${plan.unused * 5} min unused (left unused, not filled with weaker reads) · ` +
    `${plan.displaced.length} eligible tasks displaced by this budget. ` +
    `Why this allocation? Differs-from-league reads first, then CI-low &ge; 70% prepare tasks, ` +
    `then verify tasks, spread across maps before doubling up.</p>`;
}

if (typeof document !== "undefined") {
  const $ = (id) => document.getElementById(id);
  let worksheets = [];
  function ppRender() {
    const team = $("ppTeam").value, minutes = Number($("ppMinutes").value);
    const pinned = $("ppPin").value || null;
    const maps = [...document.querySelectorAll(".pp-map:checked")].map((el) => el.value);
    const plan = ppAllocate(worksheets, team, minutes, pinned, maps);
    $("ppBoard").innerHTML = ppHtml(plan);
    $("ppStatus").textContent =
      `${team}: ${plan.scheduled.length} tasks across ` +
      `${new Set(plan.scheduled.map((c) => c.map)).size} maps in ${minutes} minutes.`;
    $("ppCopy").onclick = () => navigator.clipboard &&
      navigator.clipboard.writeText(ppAgendaText(plan));
  }
  function ppMaps() {
    const team = $("ppTeam").value;
    const maps = [...new Set(worksheets.filter((w) => w.team === team)
      .map((w) => w.map))].sort();
    $("ppMaps").innerHTML = maps.map((m) =>
      `<label><input type="checkbox" class="pp-map" value="${ppEsc(m)}" checked> ${ppEsc(m)}</label>`).join(" ");
    $("ppPin").innerHTML = `<option value="">No pinned map</option>` +
      maps.map((m) => `<option>${ppEsc(m)}</option>`).join("");
    document.querySelectorAll(".pp-map").forEach((el) =>
      el.addEventListener("change", ppRender));
    ppRender();
  }
  fetch("docs/watchcards.json").then((r) => r.json()).then((d) => {
    worksheets = d.worksheets;
    const teams = [...new Set(worksheets.map((w) => w.team))].sort();
    $("ppTeam").innerHTML = teams.map((t) => `<option>${ppEsc(t)}</option>`).join("");
    $("ppTeam").value = teams.includes("Made In Brazil") ? "Made In Brazil" : teams[0];
    $("ppTeam").addEventListener("change", ppMaps);
    $("ppMinutes").addEventListener("change", ppRender);
    $("ppPin").addEventListener("change", ppRender);
    ppMaps();
  }).catch(() => { $("ppStatus").textContent = "Planner data failed to load (needs HTTP)."; });
}
if (typeof module !== "undefined") module.exports = { ppTier, ppAllocate, ppAgendaText, ppHtml };
