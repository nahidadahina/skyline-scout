"use strict";
/* Round 31 productization: aim projection + Operator economy + sequence.
   Aim projection is not a landing spot; Operator rows are engagements,
   not buys/carry; sequence rates are descriptive, not causal. */
(function(){
 const el=document.getElementById("aimOperatorBoard"); if(!el) return;
 const pct=x=>(x*100).toFixed(1)+"%";
 Promise.all([fetch("docs/aim-spike.json").then(r=>r.json()),fetch("docs/operator-sequence.json").then(r=>r.json())])
 .then(([aim,op])=>{
  const buckets=op.operator_economy.buckets.filter(b=>b.side!=="unknown").map(b=>`<tr><td>${b.side}</td><td>${b.economy_diff_bucket}</td><td>${b.team_rounds.toLocaleString()}</td><td>${pct(b.engagement_rate)}</td></tr>`).join("");
  const paths=op.sequence.paths.map(p=>`<tr><td>${p.path[0]} opening</td><td>${p.path[1]}</td><td>${p.holdout_rounds.toLocaleString()}</td><td>${pct(p.holdout_attack_win_rate)}</td></tr>`).join("");
  el.innerHTML=`<p class="meta"><strong>Aim projection — not a landing spot.</strong> Cast + horizontal view projected 2,000 units: holdout log-loss ${aim.primary_cast_weighted.aim.log_loss.toFixed(3)} vs cast-sector ${aim.primary_cast_weighted.baseline.log_loss.toFixed(3)} (-${(aim.gate.relative_log_loss_improvement*100).toFixed(1)}%), top-1 ${pct(aim.primary_cast_weighted.aim.top1)} vs ${pct(aim.primary_cast_weighted.baseline.top1)} on ${aim.population.holdout_casts_scored.toLocaleString()} casts. Target sector differs from cast sector for 46.3% — prep the projected sector, verify landing in VOD.</p>
  <h3>Operator engagements by economy context (${op.operator_economy.verdict})</h3>
  <p class="meta">Damage/kill engagements only — not purchases, possession, carry or pickup; no engagement does not mean no Operator. Economy model holdout log-loss improvement ${(op.operator_economy.relative_improvement*100).toFixed(2)}% vs side-only.</p>
  <table><thead><tr><th>Side</th><th>Economy diff</th><th>Team-rounds</th><th>Engagement rate</th></tr></thead><tbody>${buckets}</tbody></table>
  <h3>Sequence tendencies (${op.sequence.verdict})</h3>
  <p class="meta">Opening duel → plant → attack win, descriptive not causal. Brier improvement ${(op.sequence.relative_brier_improvement*100).toFixed(2)}% vs plant-stage baseline.</p>
  <table><thead><tr><th>Opening duel</th><th>Plant</th><th>Holdout rounds</th><th>Attack win</th></tr></thead><tbody>${paths}</tbody></table>`;
 }).catch(()=>{el.innerHTML='<p class="meta">Aim/Operator aggregates in docs/aim-spike.md and docs/operator-sequence.md.</p>';});
})();
