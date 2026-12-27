"use strict";
/* Skyline Scout cast-timeline scrubbing (static demo), two modes:
 *
 * 1. AGGREGATE (default, public): docs/replay-aggregate.json — real
 *    cast-time distribution of the Sentinels/Lotus/defense slice in
 *    2s bins x sector x ability (counts only, committable). Scrubbing
 *    shows cumulative density across all rounds in the slice. It is
 *    NOT a single round and NOT a sequence any one round followed.
 *    If that file is unavailable, the older mean-time prototype
 *    (docs/replay-prototype.json, top-5 habits at avg cast time) is
 *    the fallback.
 *
 * 2. REAL ROUND (local-only): a file the visitor picks from their own
 *    disk, produced by `python3 tools/build_replay.py --real-round`
 *    into gitignored data/grid_local/. One actual round's utility
 *    casts, both teams, appearing at their cast moment. Positions are
 *    cast positions — NOT landing locations, NOT movement/trajectory.
 *    Nothing is uploaded; the file is parsed in the browser only.
 *
 * Pure helpers are exported for Node tests; DOM wiring only runs in
 * a browser. Zero dependencies. */

function clampTime(t, duration) {
  if (!Number.isFinite(t)) throw new Error("scrub time must be finite");
  if (!Number.isFinite(duration) || duration <= 0) {
    throw new Error("duration must be positive and finite");
  }
  return Math.min(duration, Math.max(0, t));
}

/* Events visible at scrub time t: cast time <= t (inclusive boundary,
 * mirroring analysis.events_visible_at). Input order is preserved;
 * events are expected pre-sorted by (t_s, ...). */
function visibleEvents(events, t, duration) {
  const clamped = clampTime(t, duration);
  if (t < 0) return [];
  return events.filter((e) => e.t_s <= clamped);
}

function formatTime(t) {
  return "t+" + clampTime(t, Number.MAX_SAFE_INTEGER).toFixed(1) + "s";
}

/* "Sector B1" -> {col: 1, row: 0}; anything else -> null. */
function sectorCell(zone) {
  const m = /^Sector ([ABC])([123])$/.exec(String(zone));
  if (!m) return null;
  return { col: "ABC".indexOf(m[1]), row: Number(m[2]) - 1 };
}

/* Cumulative aggregate counts for bins starting at or before t.
 * A bin is counted whole once the scrub reaches its start — no
 * prorating, so the label must say "bins starting by t+Xs". */
function cumulativeBins(bins, t, duration) {
  const clamped = clampTime(t, duration);
  const out = { count: 0, sectors: {}, abilities: {}, binsIncluded: 0 };
  if (t < 0) return out;
  for (const bin of bins) {
    if (bin.t0_s > clamped) continue;
    out.binsIncluded += 1;
    out.count += bin.count;
    for (const [k, v] of Object.entries(bin.sectors || {})) {
      out.sectors[k] = (out.sectors[k] || 0) + v;
    }
    for (const [k, v] of Object.entries(bin.abilities || {})) {
      out.abilities[k] = (out.abilities[k] || 0) + v;
    }
  }
  return out;
}

/* {name: count} -> [[name, count], ...] by count desc, name asc. */
function topEntries(counts, limit) {
  return Object.entries(counts)
    .sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1))
    .slice(0, limit);
}

function validateAggregateTimeline(payload) {
  if (!payload || typeof payload !== "object") {
    throw new Error("aggregate timeline is not a JSON object");
  }
  if (payload.is_real_round !== false ||
      payload.source_kind !== "aggregate_cast_time_bins") {
    throw new Error("aggregate timeline is missing its honesty labelling");
  }
  if (!Array.isArray(payload.bins) || payload.bins.length === 0 ||
      !Number.isFinite(payload.duration_s) || payload.duration_s <= 0 ||
      !payload.sample || !Number.isFinite(payload.sample.casts_in_window)) {
    throw new Error("aggregate timeline has no usable bins/sample");
  }
  const total = payload.bins.reduce((sum, b) => sum + (b.count || 0), 0);
  if (total !== payload.sample.casts_in_window) {
    throw new Error("aggregate bin counts do not sum to the sample size");
  }
  return payload;
}

function validateRealRound(payload) {
  if (!payload || typeof payload !== "object") {
    throw new Error("real-round file is not a JSON object");
  }
  if (payload.source_kind !== "real_round_local_only" ||
      payload.is_real_round !== true || payload.local_only !== true) {
    throw new Error("not a local-only real-round file " +
      "(expected source_kind real_round_local_only from " +
      "tools/build_replay.py --real-round)");
  }
  if (!Array.isArray(payload.events) || payload.events.length === 0 ||
      !Number.isFinite(payload.duration_s) || payload.duration_s <= 0) {
    throw new Error("real-round file has no casts");
  }
  for (const e of payload.events) {
    if (!Number.isFinite(e.t_s) || e.t_s < 0 ||
        typeof e.ability !== "string" || typeof e.team !== "string" ||
        typeof e.side !== "string" ||
        !Number.isFinite(e.x) || e.x < 0 || e.x > 100 ||
        !Number.isFinite(e.y) || e.y < 0 || e.y > 100) {
      throw new Error("real-round cast is missing time/ability/team/" +
        "side or has coordinates outside 0-100");
    }
  }
  return payload;
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { clampTime, visibleEvents, formatTime, sectorCell,
    cumulativeBins, topEntries, validateAggregateTimeline,
    validateRealRound };
}

if (typeof document !== "undefined") {
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s).replace(/[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  let mode = "aggregate";  // "aggregate" | "prototype" | "real"
  let aggregate = null;    // docs/replay-aggregate.json payload
  let prototype = null;    // docs/replay-prototype.json fallback payload
  let real = null;         // user-picked local real-round payload
  let playing = false;
  let rafId = null;
  let lastStamp = null;

  const current = () =>
    mode === "real" ? real : mode === "aggregate" ? aggregate : prototype;

  function renderGridCells(cells) {
    // cells: array of 9 HTML strings, row-major (A1..C3).
    $("replayGrid").innerHTML = cells.map((inner, i) => {
      const label = "ABC"[i % 3] + (Math.floor(i / 3) + 1);
      return `<div class="replay-cell${inner ? " active" : ""}">` +
        `<span class="replay-cell-label">${label}</span>${inner}</div>`;
    }).join("");
  }

  function renderAggregate(t) {
    const cum = cumulativeBins(aggregate.bins, t, aggregate.duration_s);
    const cells = Array.from({ length: 9 }, () => "");
    for (const [sector, count] of Object.entries(cum.sectors)) {
      const cell = sectorCell(sector);
      if (!cell) continue;
      const share = cum.count ? Math.round((count / cum.count) * 100) : 0;
      cells[cell.row * 3 + cell.col] =
        `<span class="replay-chip" title="${esc(sector)}: ${count} of ` +
        `${cum.count} cumulative casts (${share}%)">${count} casts · ${share}%</span>`;
    }
    renderGridCells(cells);
    const total = aggregate.sample.casts_in_window;
    $("replayEvents").innerHTML = topEntries(cum.abilities, 8).map(
      ([ability, count]) =>
        `<li class="shown"><strong>${esc(ability)}</strong> ` +
        `<span class="meta">${count} casts so far ` +
        `(${Math.round((count / total) * 100)}% of the slice's ` +
        `${total} in-window casts)</span></li>`).join("") ||
      `<li class="pending">No bins yet — scrub forward.</li>`;
    $("replayCount").textContent =
      cum.count + " of " + total + " casts across " +
      aggregate.sample.rounds + " rounds in bins starting by " +
      formatTime(t) + " (aggregate density, not a single round)";
  }

  function renderPrototype(t) {
    const visible = visibleEvents(prototype.events, t, prototype.duration_s);
    const cells = Array.from({ length: 9 }, () => []);
    visible.forEach((e) => {
      const cell = e.sector_cell
        ? { col: e.sector_cell[0], row: e.sector_cell[1] }
        : sectorCell(e.zone);
      if (cell) cells[cell.row * 3 + cell.col].push(e);
    });
    renderGridCells(cells.map((chips) => chips.map((e) =>
      `<span class="replay-chip" title="${esc(e.ability)} — modal sector ` +
      `${esc(e.zone)}, ${e.hits}/${e.sample} events, mean cast ${formatTime(e.t_s)}">` +
      `${esc(e.ability)}</span>`).join("")));
    $("replayEvents").innerHTML = prototype.events.map((e) => {
      const shown = e.t_s <= t;
      return `<li class="${shown ? "shown" : "pending"}">` +
        `<span class="replay-event-time">~${formatTime(e.t_s)} mean</span> ` +
        `<strong>${esc(e.ability)}</strong> → ${esc(e.zone)} ` +
        `<span class="meta">${e.hits}/${e.sample} events ` +
        `(${Math.round(e.share * 100)}% in modal sector)</span></li>`;
    }).join("");
    $("replayCount").textContent =
      visible.length + " of " + prototype.events.length +
      " habits revealed at " + formatTime(t) +
      " (mean cast times, not a single round)";
  }

  function renderReal(t) {
    const visible = visibleEvents(real.events, t, real.duration_s);
    // Dots at normalised cast coordinates over a faint 3x3 sector grid.
    // y grows downward to match sector rows (row 1 at top), as in the
    // aggregate grid. Colour = side; tooltip carries the details.
    const labels = Array.from({ length: 9 }, (_, i) => {
      const col = i % 3, row = Math.floor(i / 3);
      return `<span style="position:absolute;left:${col * 33.33 + 1}%;` +
        `top:${row * 33.33 + 1}%;font-size:11px;opacity:.55">` +
        `${"ABC"[col]}${row + 1}</span>`;
    }).join("");
    const dots = visible.map((e) => {
      const colour = e.side === "defense" ? "#35b6ff" : "#ffb35c";
      return `<span title="${esc(e.ability)} — ${esc(e.team)} (${esc(e.side)}), ` +
        `${formatTime(e.t_s)}, cast position ${esc(e.sector)} ` +
        `(${e.x}, ${e.y})" style="position:absolute;left:${e.x}%;top:${e.y}%;` +
        `width:11px;height:11px;border-radius:50%;background:${colour};` +
        `border:1px solid rgba(0,0,0,.45);transform:translate(-50%,-50%)"></span>`;
    }).join("");
    $("replayGrid").innerHTML =
      `<div role="img" aria-label="Cast positions revealed so far on a ` +
      `3 by 3 sector grid" style="position:relative;height:320px;grid-column:1/-1;` +
      `border:1px solid rgba(128,128,128,.4);border-radius:8px;` +
      `background:linear-gradient(to right,transparent 33.2%,rgba(128,128,128,.35) 33.2%,rgba(128,128,128,.35) 33.5%,transparent 33.5%,transparent 66.5%,rgba(128,128,128,.35) 66.5%,rgba(128,128,128,.35) 66.8%,transparent 66.8%),` +
      `linear-gradient(to bottom,transparent 33.2%,rgba(128,128,128,.35) 33.2%,rgba(128,128,128,.35) 33.5%,transparent 33.5%,transparent 66.5%,rgba(128,128,128,.35) 66.5%,rgba(128,128,128,.35) 66.8%,transparent 66.8%)">` +
      labels + dots + `</div>`;
    $("replayEvents").innerHTML = real.events.map((e) => {
      const shown = e.t_s <= t;
      return `<li class="${shown ? "shown" : "pending"}">` +
        `<span class="replay-event-time">${formatTime(e.t_s)}</span> ` +
        `<strong>${esc(e.ability)}</strong> — ${esc(e.team)} ` +
        `(${esc(e.side)})${e.player ? " · " + esc(e.player) : ""} ` +
        `<span class="meta">cast from ${esc(e.sector)} (${e.x}, ${e.y})</span></li>`;
    }).join("");
    $("replayCount").textContent =
      visible.length + " of " + real.events.length +
      " casts revealed at " + formatTime(t) +
      " (real round, cast positions only — not landing spots, " +
      "not movement)";
  }

  function render() {
    const data = current();
    if (!data) return;
    const t = clampTime(Number($("replaySlider").value), data.duration_s);
    $("replayTime").textContent =
      formatTime(t) + " / " + formatTime(data.duration_s);
    if (mode === "real") renderReal(t);
    else if (mode === "aggregate") renderAggregate(t);
    else renderPrototype(t);
  }

  function setPlaying(next) {
    playing = next;
    $("replayPlay").textContent = playing ? "Pause" : "Play";
    $("replayPlay").setAttribute("aria-pressed", String(playing));
    lastStamp = null;
    if (playing) rafId = requestAnimationFrame(step);
    else if (rafId !== null) cancelAnimationFrame(rafId);
  }

  function step(stamp) {
    const data = current();
    if (!playing || !data) return;
    if (lastStamp !== null) {
      const speed = Number($("replaySpeed").value) || 4;
      const slider = $("replaySlider");
      const next = Number(slider.value) + ((stamp - lastStamp) / 1000) * speed;
      slider.value = String(clampTime(next, data.duration_s));
      render();
      if (next >= data.duration_s) { setPlaying(false); return; }
    }
    lastStamp = stamp;
    rafId = requestAnimationFrame(step);
  }

  function setMode(next) {
    mode = next;
    setPlaying(false);
    const data = current();
    if (!data) return;
    const slider = $("replaySlider");
    slider.max = String(data.duration_s);
    slider.value = "0";
    slider.disabled = false;
    $("replayPlay").disabled = false;
    $("replayRestart").disabled = false;
    $("replayBack").hidden = mode !== "real";
    if (mode === "real") {
      $("replayModeBadge").textContent =
        "REAL ROUND · local file only (not published data)";
      $("replaySliderLabel").textContent =
        "Scrub round time (seconds since freezetime end; setup casts at t+0.0s)";
      $("replayStatus").textContent =
        real.teams.join(" vs ") + " — " + real.map + ", round " +
        real.round_no + " (series " + real.series + "), " +
        real.cast_count + " utility casts, both teams" +
        (real.winner ? ", round won by " + real.winner : "") +
        ". Blue = defense, orange = attack. Dots are cast positions, " +
        "not landing locations and not a movement trajectory.";
    } else if (mode === "aggregate") {
      $("replayModeBadge").textContent =
        "AGGREGATE · public counts, not a single round";
      $("replaySliderLabel").textContent =
        "Scrub round time (2s bins of real cast times, seconds since freezetime end)";
      $("replayStatus").textContent =
        aggregate.team + " — " + aggregate.map + ", " + aggregate.side +
        ": " + aggregate.sample.casts_in_window + " utility casts " +
        "across " + aggregate.sample.rounds + " rounds (" +
        aggregate.sample.series + " series), binned by cast time. " +
        "The first bin spikes because setup utility clamps to t+0s.";
    } else {
      $("replayModeBadge").textContent =
        "AGGREGATE FALLBACK · mean cast times, not a single round";
      $("replaySliderLabel").textContent =
        "Scrub round time (mean cast times, seconds)";
      $("replayStatus").textContent =
        prototype.team + " — " + prototype.map + ", " + prototype.side +
        ": top-" + prototype.events.length +
        " tendencies by share, placed at mean cast time " +
        "(aggregate timeline file unavailable, showing fallback).";
    }
    render();
  }

  async function fetchJson(url) {
    const res = await fetch(url);
    if (!res.ok) throw new Error("HTTP " + res.status);
    return res.json();
  }

  async function initReplay() {
    try {
      aggregate = validateAggregateTimeline(
        await fetchJson("docs/replay-aggregate.json"));
      setMode("aggregate");
      return;
    } catch (aggErr) {
      try {
        prototype = await fetchJson("docs/replay-prototype.json");
        if (prototype.is_real_round !== false ||
            prototype.source_kind !== "aggregate_mean_cast_times") {
          throw new Error("replay data is missing its honesty labelling");
        }
        setMode("prototype");
      } catch (err) {
        $("replayModeBadge").textContent = "AGGREGATE · unavailable";
        $("replayStatus").textContent =
          "Aggregate replay data could not be loaded (" + err.message +
          "). It reads docs/replay-aggregate.json over HTTP, like the " +
          "cards above. You can still load a local real-round file below.";
      }
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    $("replaySlider").addEventListener("input",
      () => { setPlaying(false); render(); });
    $("replayPlay").addEventListener("click", () => {
      const data = current();
      if (!playing && data &&
          Number($("replaySlider").value) >= data.duration_s) {
        $("replaySlider").value = "0";  // replay from the start
      }
      setPlaying(!playing);
      render();
    });
    $("replayRestart").addEventListener("click", () => {
      setPlaying(false);
      $("replaySlider").value = "0";
      render();
    });
    $("replayBack").addEventListener("click", () =>
      setMode(aggregate ? "aggregate" : "prototype"));
    $("replayFile").addEventListener("change", async (event) => {
      const file = event.target.files && event.target.files[0];
      if (!file) return;  // picker cancelled: keep current mode, no error
      try {
        real = validateRealRound(JSON.parse(await file.text()));
        setMode("real");
      } catch (err) {
        $("replayStatus").textContent =
          "That file was not loaded (" + err.message + "). Still " +
          "showing the " + (mode === "real" ? "previous real round" :
            "public aggregate") + ". Generate one locally with: " +
          "python3 tools/build_replay.py --real-round";
      } finally {
        event.target.value = "";  // allow re-picking the same file
      }
    });
    initReplay();
  });
}
