"use strict";
/* Skyline Scout static demo: renders the committed GRID aggregate JSON.
   No backend — the same files the Python pipeline produced. */

const $ = (id) => document.getElementById(id);
const pct = (x) => Math.round(x * 100) + "%";
const esc = (s) => String(s).replace(/[&<>"']/g,
  (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

/* Same 95% Wilson interval as analysis.wilson_interval. */
function wilson(hits, total, z = 1.96) {
  if (!total) return [0, 0];
  const p = hits / total, denom = 1 + z * z / total;
  const centre = (p + z * z / (2 * total)) / denom;
  const margin = z * Math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denom;
  return [Math.max(0, centre - margin), Math.min(1, centre + margin)];
}

/* Same label rule as analysis._confidence_label. */
function confidence(sample, ciLow, ciHigh) {
  const width = ciHigh - ciLow;
  if (sample >= 50 && width <= 0.25) return "high";
  if (sample >= 12 && width <= 0.40) return "medium";
  return "low";
}

function cardHtml(t) {
  const meta = [`${t.hits}/${t.sample} events`];
  if (t.hit_rounds != null) meta.push(`${t.hit_rounds} distinct rounds`);
  meta.push(`95% CI ${pct(t.ci_low)}–${pct(t.ci_high)}`);
  if (t.avg_time_s != null) meta.push(`cast at ~t+${t.avg_time_s}s`);
  if (t.round_win_rate != null) meta.push(`round win rate ${pct(t.round_win_rate)}`);
  if (t.side) meta.push(t.side);
  return `<div class="tendency">
    <div class="head"><span><strong>${esc(t.ability)}</strong> → ${esc(t.zone)}
      <span class="conf ${esc(t.confidence)}">${esc(t.confidence)} confidence</span></span>
      <span class="share">${pct(t.share)}</span></div>
    <div class="bar" aria-hidden="true"><div class="fill" style="width:${t.share * 100}%"></div>
      <div class="ci" style="left:${t.ci_low * 100}%;width:${(t.ci_high - t.ci_low) * 100}%"></div></div>
    <div class="meta">${meta.join(" · ")}</div>
    ${t.warning ? `<div class="warn-line">⚠ ${esc(t.warning)}</div>` : ""}
  </div>`;
}

function renderSentinels(agg) {
  const defense = agg.defense;
  const cards = defense.brief_card.top_tendencies.map((t) => {
    const full = defense.tendencies.find((x) => x.ability === t.ability) || {};
    return { ...t, avg_time_s: full.avg_time_s, round_win_rate: full.round_win_rate };
  });
  // Keep one thin-sample habit visible, flagged — not dressed up as a finding.
  const pit = defense.tendencies.find((x) => x.ability === "viper's-pit");
  if (pit) {
    cards.push({ ...pit, confidence: confidence(pit.sample, pit.ci_low, pit.ci_high),
      warning: `Low sample (${pit.sample} events): treat as a hypothesis, ` +
               "scout more rounds before committing." });
  }
  $("senCards").innerHTML = cards.map(cardHtml).join("");
}

/* Side-split cards from validation train + holdout counts. Missing picks are
   skipped rather than crashing the whole card column. */
function validationCards(validation, team, picks) {
  const slice = validation.slices.find((x) => x.team === team);
  if (!slice) return [];
  return picks.flatMap(([side, ability]) => {
    const r = slice.sides[side]?.results.find((x) => x.ability === ability);
    if (!r) return [];
    const hits = r.train_hits + (r.holdout_hits || 0);
    const sample = r.train_sample + (r.holdout_sample || 0);
    if (!sample) return [];
    const [lo, hi] = wilson(hits, sample);
    return [{ ability: r.ability, zone: r.zone, side, hits, sample,
              share: hits / sample, ci_low: lo, ci_high: hi,
              confidence: confidence(sample, lo, hi), warning: "" }];
  });
}

function renderCloud9(validation) {
  const picks = [["defense", "toxic-screen"], ["attack", "shear"], ["attack", "toxic-screen"]];
  $("c9Cards").innerHTML = validationCards(validation, "Cloud9", picks).map(cardHtml).join("");
}

function renderG2(validation) {
  // G2 poison-cloud is an attack-side habit in the validation slice.
  const picks = [["defense", "toxic-screen"], ["attack", "toxic-screen"], ["attack", "poison-cloud"]];
  $("g2Cards").innerHTML = validationCards(validation, "G2 Esports", picks).map(cardHtml).join("");
}

function verdict(r) {
  if (!r.holdout_sample) return ["untested", "untested"];
  return r.holdout_share >= 0.5 ? ["held", "held ✓"] : ["collapsed", "collapsed ✗"];
}

function renderValidation(validation) {
  const highlight = new Set(["Sentinels|defense|poison-cloud", "Cloud9|defense|boom-bot"]);
  $("validationTables").innerHTML = validation.slices.map((slice) =>
    Object.entries(slice.sides).map(([side, sd]) => {
      const rows = sd.results.map((r) => {
        const [cls, label] = verdict(r);
        const key = `${slice.team}|${side}|${r.ability}`;
        const rowCls = cls === "collapsed" ? "collapsed"
          : highlight.has(key) ? "highlight" : "";
        const holdout = r.holdout_sample
          ? `${r.holdout_hits}/${r.holdout_sample} (${pct(r.holdout_share)}, ` +
            `95% CI ${pct(r.holdout_ci_low)}–${pct(r.holdout_ci_high)})`
          : "no holdout casts";
        return `<tr class="${rowCls}"><td><strong>${esc(r.ability)}</strong></td>
          <td>${esc(r.zone)}</td>
          <td>${r.train_hits}/${r.train_sample} (${pct(r.train_share)})</td>
          <td>${holdout}</td>
          <td>${r.series_with_habit_majority}/${r.series_observed}</td>
          <td>${r.cast_rounds}/${r.eligible_rounds}</td>
          <td class="verdict ${cls}">${label}</td></tr>`;
      }).join("");
      return `<h3>${esc(slice.team)} — ${esc(slice.map)}, ${esc(side)}
        <span class="hint">train ${sd.train_series.length} series → holdout ${sd.holdout_series.length}</span></h3>
        <div class="table-wrap" tabindex="0" role="region"
          aria-label="${esc(slice.team)} ${esc(side)} holdout table, scrollable horizontally"><table>
        <caption>${esc(slice.team)} — ${esc(slice.map)}, ${esc(side)}: train vs holdout</caption>
        <thead><tr><th scope="col">Ability</th><th scope="col">Zone</th><th scope="col">Train</th><th scope="col">Holdout</th>
        <th scope="col">Series majority</th><th scope="col">Cast rounds / eligible</th><th scope="col">Verdict</th></tr></thead>
        <tbody>${rows}</tbody></table></div>`;
    }).join("")
  ).join("");
}

const SOURCES = [
  ["sen", "docs/grid-sentinels-lotus-aggregate.json"],
  ["c9", "docs/grid-cloud9-lotus-aggregate.json"],
  ["g2", "docs/grid-g2-esports-lotus-aggregate.json"],
  ["validation", "docs/grid-validation.json"],
];
const REGIONS = ["senCards", "g2Cards", "c9Cards", "validationTables"];

async function fetchJson(url, timeoutMs = 10000) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(url, { signal: ctrl.signal });
    if (!res.ok) throw new Error(url + " \u2192 HTTP " + res.status);
    return await res.json();
  } catch (err) {
    if (err.message.startsWith(url)) throw err;
    throw new Error(err.name === "AbortError" ? url + " timed out"
      : url + " (" + err.message + ")");
  } finally { clearTimeout(timer); }
}

function setBusy(busy) {
  REGIONS.forEach((id) => $(id).setAttribute("aria-busy", String(busy)));
}
function placeholder(id, text) {
  $(id).innerHTML = `<p class="meta" role="status">${esc(text)}</p>`;
}

/* Partial-failure friendly: render whatever loaded, name what did not,
   and never blank the page — headline numbers are static HTML. */
async function load() {
  $("loadError").hidden = true;
  setBusy(true);
  placeholder("senCards", "Loading Sentinels tendencies\u2026");
  placeholder("g2Cards", "Loading G2 tendencies\u2026");
  placeholder("c9Cards", "Loading Cloud9 tendencies\u2026");
  placeholder("validationTables", "Loading holdout validation\u2026");
  const settled = await Promise.allSettled(SOURCES.map(([, url]) => fetchJson(url)));
  const data = {}, failures = [];
  settled.forEach((r, i) => {
    if (r.status === "fulfilled") data[SOURCES[i][0]] = r.value;
    else failures.push(r.reason.message);
  });
  const ev = (a) => `${a.team} ${a.map}: ${a.evidence.matches} series \u00b7 ` +
    `${a.evidence.rounds} rounds \u00b7 ${a.evidence.events.toLocaleString("en-US")} events`;
  const loaded = [data.sen, data.c9, data.g2].filter(Boolean);
  if (loaded.length) {
    const el = $("evidenceLine");
    el.textContent = el.textContent.trim() + " Headline evidence: " +
      loaded.map(ev).join("  |  ") + " (GRID starter data, aggregates only).";
  }
  const tryRender = (fn, id, label) => {
    try { fn(); } catch (err) {
      failures.push(label + ": " + err.message);
      placeholder(id, "Could not render \u2014 see the note above.");
    }
  };
  if (data.sen) tryRender(() => renderSentinels(data.sen), "senCards", "Sentinels cards");
  else placeholder("senCards", "Not loaded \u2014 see the note above.");
  if (data.validation) {
    tryRender(() => renderG2(data.validation), "g2Cards", "G2 cards");
    tryRender(() => renderCloud9(data.validation), "c9Cards", "Cloud9 cards");
    tryRender(() => renderValidation(data.validation), "validationTables", "Validation table");
  } else {
    ["g2Cards", "c9Cards", "validationTables"].forEach((id) =>
      placeholder(id, "Not loaded \u2014 see the note above."));
  }
  setBusy(false);
  if (failures.length) {
    console.error("Skyline Scout demo load failures:", failures);
    $("loadErrorDetail").textContent = failures.join("; ");
    $("loadError").hidden = false;
  }
}

$("retryLoad").addEventListener("click", load);
load();
