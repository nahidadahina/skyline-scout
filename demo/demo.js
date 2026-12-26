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
    <div class="bar"><div class="fill" style="width:${t.share * 100}%"></div>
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

function renderCloud9(validation) {
  const slice = validation.slices.find((s) => s.team === "Cloud9");
  // Headline side habits; full counts = validation train + holdout.
  const picks = [["defense", "toxic-screen"], ["attack", "shear"], ["attack", "toxic-screen"]];
  const cards = picks.map(([side, ability]) => {
    const r = slice.sides[side].results.find((x) => x.ability === ability);
    const hits = r.train_hits + (r.holdout_hits || 0);
    const sample = r.train_sample + (r.holdout_sample || 0);
    const [lo, hi] = wilson(hits, sample);
    return { ability: r.ability, zone: r.zone, side, hits, sample,
             share: hits / sample, ci_low: lo, ci_high: hi,
             confidence: confidence(sample, lo, hi), warning: "" };
  });
  $("c9Cards").innerHTML = cards.map(cardHtml).join("");
}

function renderG2(validation) {
  const slice = validation.slices.find((s) => s.team === "G2 Esports");
  const picks = [["defense", "toxic-screen"], ["attack", "toxic-screen"], ["defense", "poison-cloud"]];
  const cards = picks.map(([side, ability]) => {
    const r = slice.sides[side].results.find((x) => x.ability === ability);
    const hits = r.train_hits + (r.holdout_hits || 0);
    const sample = r.train_sample + (r.holdout_sample || 0);
    const [lo, hi] = wilson(hits, sample);
    return { ability: r.ability, zone: r.zone, side, hits, sample,
             share: hits / sample, ci_low: lo, ci_high: hi,
             confidence: confidence(sample, lo, hi), warning: "" };
  });
  $("g2Cards").innerHTML = cards.map(cardHtml).join("");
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
        <div class="table-wrap"><table>
        <thead><tr><th>Ability</th><th>Zone</th><th>Train</th><th>Holdout</th>
        <th>Series majority</th><th>Cast rounds / eligible</th><th>Verdict</th></tr></thead>
        <tbody>${rows}</tbody></table></div>`;
    }).join("")
  ).join("");
}

async function load() {
  const [sen, c9, g2, validation] = await Promise.all([
    "docs/grid-sentinels-lotus-aggregate.json",
    "docs/grid-cloud9-lotus-aggregate.json",
    "docs/grid-g2-esports-lotus-aggregate.json",
    "docs/grid-validation.json",
  ].map(async (url) => {
    const res = await fetch(url);
    if (!res.ok) throw new Error(url + " → HTTP " + res.status);
    return res.json();
  }));
  const ev = (a) => `${a.team} ${a.map}: ${a.evidence.matches} series · ` +
    `${a.evidence.rounds} rounds · ${a.evidence.events.toLocaleString("en-US")} events`;
  $("evidenceLine").textContent =
    `${ev(sen)}  |  ${ev(c9)}  |  ${ev(g2)} (GRID starter data, aggregates only)`;
  renderSentinels(sen);
  renderCloud9(validation);
  renderG2(validation);
  renderValidation(validation);
}

load().catch((err) => {
  console.error(err);
  $("loadError").hidden = false;
  ["senCards", "c9Cards", "g2Cards", "validationTables"].forEach((id) => {
    $(id).innerHTML = "<p class='meta'>Not loaded — see the note above.</p>";
  });
});
