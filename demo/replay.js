"use strict";
/* Skyline Scout round-replay scrubbing prototype (static demo).
 *
 * Honesty contract: this is NOT a real round and NOT frame-by-frame
 * replay. The repo publishes aggregates only, so each marker sits at
 * that ability's MEAN cast time across many rounds (avg_time_s from
 * docs/grid-sentinels-lotus-aggregate.json, via
 * docs/replay-prototype.json) in its modal 3x3 sector. Scrubbing
 * reveals habits in mean-time order; it does not reconstruct any
 * single round's sequence, positions, or player movement.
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

/* Events visible at scrub time t: mean cast time <= t (inclusive
 * boundary, mirroring analysis.events_visible_at). Input order is
 * preserved; events are expected pre-sorted by (t_s, ability). */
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

if (typeof module !== "undefined" && module.exports) {
  module.exports = { clampTime, visibleEvents, formatTime, sectorCell };
}

if (typeof document !== "undefined") {
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s).replace(/[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  let timeline = null;   // docs/replay-prototype.json payload
  let playing = false;
  let rafId = null;
  let lastStamp = null;

  function render() {
    if (!timeline) return;
    const duration = timeline.duration_s;
    const t = clampTime(Number($("replaySlider").value), duration);
    $("replayTime").textContent = formatTime(t) + " / " + formatTime(duration);
    const visible = visibleEvents(timeline.events, t, duration);

    // 3x3 sector grid: one chip per visible habit in its modal sector.
    const cells = Array.from({ length: 9 }, () => []);
    visible.forEach((e) => {
      const cell = e.sector_cell
        ? { col: e.sector_cell[0], row: e.sector_cell[1] }
        : sectorCell(e.zone);
      if (cell) cells[cell.row * 3 + cell.col].push(e);
    });
    $("replayGrid").innerHTML = cells.map((chips, i) => {
      const label = "ABC"[i % 3] + (Math.floor(i / 3) + 1);
      const inner = chips.map((e) =>
        `<span class="replay-chip" title="${esc(e.ability)} — modal sector ` +
        `${esc(e.zone)}, ${e.hits}/${e.sample} events, mean cast ${formatTime(e.t_s)}">` +
        `${esc(e.ability)}</span>`).join("");
      return `<div class="replay-cell${chips.length ? " active" : ""}">` +
        `<span class="replay-cell-label">${label}</span>${inner}</div>`;
    }).join("");

    $("replayEvents").innerHTML = timeline.events.map((e) => {
      const shown = e.t_s <= t;
      return `<li class="${shown ? "shown" : "pending"}">` +
        `<span class="replay-event-time">~${formatTime(e.t_s)} mean</span> ` +
        `<strong>${esc(e.ability)}</strong> → ${esc(e.zone)} ` +
        `<span class="meta">${e.hits}/${e.sample} events ` +
        `(${Math.round(e.share * 100)}% in modal sector)</span></li>`;
    }).join("");
    $("replayCount").textContent =
      visible.length + " of " + timeline.events.length +
      " habits revealed at " + formatTime(t);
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
    if (!playing || !timeline) return;
    if (lastStamp !== null) {
      const speed = Number($("replaySpeed").value) || 4;
      const slider = $("replaySlider");
      const next = Number(slider.value) + ((stamp - lastStamp) / 1000) * speed;
      slider.value = String(clampTime(next, timeline.duration_s));
      render();
      if (next >= timeline.duration_s) { setPlaying(false); return; }
    }
    lastStamp = stamp;
    rafId = requestAnimationFrame(step);
  }

  async function initReplay() {
    try {
      const res = await fetch("docs/replay-prototype.json");
      if (!res.ok) throw new Error("HTTP " + res.status);
      timeline = await res.json();
      if (timeline.is_real_round !== false ||
          timeline.source_kind !== "aggregate_mean_cast_times") {
        throw new Error("replay data is missing its honesty labelling");
      }
      const slider = $("replaySlider");
      slider.max = String(timeline.duration_s);
      slider.disabled = false;
      $("replayPlay").disabled = false;
      $("replayRestart").disabled = false;
      $("replayStatus").textContent =
        timeline.team + " — " + timeline.map + ", " + timeline.side +
        ": top-" + timeline.events.length +
        " tendencies by share, placed at mean cast time.";
      render();
    } catch (err) {
      $("replayStatus").textContent =
        "Replay prototype data could not be loaded (" + err.message +
        "). It reads docs/replay-prototype.json over HTTP, like the cards above.";
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    $("replaySlider").addEventListener("input", () => { setPlaying(false); render(); });
    $("replayPlay").addEventListener("click", () => {
      if (!playing && timeline &&
          Number($("replaySlider").value) >= timeline.duration_s) {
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
    initReplay();
  });
}
