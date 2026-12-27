#!/usr/bin/env python3
"""Round 40: calibrated confidence per watchcard (GPT-set predeclared gate).

Empirical-Bayes Beta prior by method of moments on train-only shares of all
1,260 frozen tendencies (sampling-variance corrected). Forecasts:
  share  = posterior mean (h+a)/(n+a+b)
  P(held)= beta-binomial P(>=3 of 5 reference casts), reference size frozen.
Evaluated on the 739 tested tendencies. Cast origin, not landing spot.
Retrospective validation on a holdout that has informed development;
not a pristine prospective claim, not coach feedback, not a VOD link.
"""
import json, math, random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REF_N = 5
CLIP = (0.001, 0.999)

def tendencies():
    d = json.loads((ROOT / "docs/grid-corpus-summary.json").read_text())
    out = []
    for s in d["slices"]:
        for side, rows in s["sides"].items():
            for r in rows:
                out.append({**r, "team": s["team"], "map": s["map"], "side": side})
    return out

def fit_prior(rows):
    shares = [r["train_share"] for r in rows if r["train_sample"] > 0]
    mu = sum(shares) / len(shares)
    var_obs = sum((x - mu) ** 2 for x in shares) / len(shares)
    var_samp = sum(mu * (1 - mu) / r["train_sample"]
                   for r in rows if r["train_sample"] > 0) / len(shares)
    var_prior = max(var_obs - var_samp, 1e-6)
    kappa = mu * (1 - mu) / var_prior - 1
    kappa = min(max(kappa, 0.5), 500.0)
    return mu * kappa, (1 - mu) * kappa, mu, kappa

def beta_binom_held(h, n, a, b, ref=REF_N):
    A, B = h + a, (n - h) + b
    need = ref // 2 + 1
    total = 0.0
    for k in range(need, ref + 1):
        logp = (math.lgamma(ref + 1) - math.lgamma(k + 1) - math.lgamma(ref - k + 1)
                + math.lgamma(k + A) + math.lgamma(ref - k + B) - math.lgamma(ref + A + B)
                - (math.lgamma(A) + math.lgamma(B) - math.lgamma(A + B)))
        total += math.exp(logp)
    return total

def clip(p):
    return min(max(p, CLIP[0]), CLIP[1])

def main():
    rows = tendencies()
    a, b, mu, kappa = fit_prior(rows)
    tested = [r for r in rows if r["holdout_sample"] > 0]
    for r in tested:
        r["_post"] = (r["train_hits"] + a) / (r["train_sample"] + a + b)
        r["_pheld"] = beta_binom_held(r["train_hits"], r["train_sample"], a, b)
        r["_held"] = 1 if r["verdict"] == "held" else 0

    def logloss(key):
        num = den = 0.0
        for r in tested:
            p = clip(r[key]); hn, hs = r["holdout_hits"], r["holdout_sample"]
            num += -(hn * math.log(p) + (hs - hn) * math.log(1 - p)); den += hs
        return num / den
    def mae(key):
        return sum(abs(r[key] - r["holdout_share"]) for r in tested) / len(tested)

    ll_raw, ll_post = logloss("train_share"), logloss("_post")
    mae_raw, mae_post = mae("train_share"), mae("_post")
    base = sum(r["_held"] for r in tested) / len(tested)
    brier = sum((r["_pheld"] - r["_held"]) ** 2 for r in tested) / len(tested)
    brier_base = sum((base - r["_held"]) ** 2 for r in tested) / len(tested)
    bins = []
    ece = 0.0
    for lo in (0.0, 0.2, 0.4, 0.6, 0.8):
        grp = [r for r in tested if lo <= r["_pheld"] < lo + 0.2 or (lo == 0.8 and r["_pheld"] == 1.0)]
        if grp:
            mp = sum(r["_pheld"] for r in grp) / len(grp)
            obs = sum(r["_held"] for r in grp) / len(grp)
            ece += len(grp) / len(tested) * abs(mp - obs)
            bins.append({"bin": f"{lo:.1f}-{lo+0.2:.1f}", "n": len(grp),
                         "mean_pred": round(mp, 4), "observed_held": round(obs, 4)})
    hi = [r for r in tested if r["_pheld"] >= 0.8]
    lo_g = [r for r in tested if r["_pheld"] < 0.6]
    hi_rate = sum(r["_held"] for r in hi) / len(hi) if hi else None
    lo_rate = sum(r["_held"] for r in lo_g) / len(lo_g) if lo_g else None

    # paired tendency-level bootstrap (series-cluster not feasible from aggregates)
    rng = random.Random(40)
    ll_d, br_d = [], []
    for _ in range(2000):
        samp = [tested[rng.randrange(len(tested))] for _ in tested]
        def ll(key, samp=samp):
            num = den = 0.0
            for r in samp:
                p = clip(r[key]); hn, hs = r["holdout_hits"], r["holdout_sample"]
                num += -(hn * math.log(p) + (hs - hn) * math.log(1 - p)); den += hs
            return num / den
        ll_d.append(ll("train_share") - ll("_post"))
        br_d.append(sum((base - r["_held"]) ** 2 - (r["_pheld"] - r["_held"]) ** 2
                        for r in samp) / len(samp))
    ll_d.sort(); br_d.sort()
    ll_ci_low, br_ci_low = ll_d[50], br_d[50]

    # fixed-budget prep replay: rank per slice by P(held), top 3, same yield def
    by_slice = {}
    for r in rows:
        r["_pheld"] = beta_binom_held(r["train_hits"], r["train_sample"], a, b)
        by_slice.setdefault((r["team"], r["map"]), []).append(r)
    held = slots = 0
    for grp in by_slice.values():
        for r in sorted(grp, key=lambda x: -x["_pheld"])[:3]:
            slots += 1
            held += 1 if r["verdict"] == "held" else 0
    replay_yield = held / slots if slots else 0

    checks = {
        "logloss_rel_reduction_pct": round(100 * (ll_raw - ll_post) / ll_raw, 2),
        "mae_rel_reduction_pct": round(100 * (mae_raw - mae_post) / mae_raw, 2),
        "brier_skill_pct": round(100 * (brier_base - brier) / brier_base, 2),
        "ece_pp": round(100 * ece, 2),
        "separation_pp": round(100 * (hi_rate - lo_rate), 2) if hi_rate is not None and lo_rate is not None else None,
        "hi_n": len(hi), "lo_n": len(lo_g),
        "bootstrap_ll_diff_ci95_low": round(ll_ci_low, 5),
        "bootstrap_brier_diff_ci95_low": round(br_ci_low, 5),
        "prep_replay_yield_pct": round(100 * replay_yield, 2),
    }
    ship = (checks["logloss_rel_reduction_pct"] >= 5 and checks["mae_rel_reduction_pct"] >= 3
            and checks["brier_skill_pct"] >= 5 and checks["ece_pp"] <= 5
            and (checks["separation_pp"] or 0) >= 15 and len(hi) >= 50 and len(lo_g) >= 50
            and ll_ci_low > 0 and br_ci_low > 0)
    headline = ship and replay_yield >= 0.669 + 0.03
    result = {
        "round": 40, "gate_set_by": "gpt-6.3-astra (relay-claimed identity), predeclared before evaluation",
        "prior": {"alpha": round(a, 4), "beta": round(b, 4), "mu": round(mu, 4), "kappa": round(kappa, 2),
                  "fit": "method of moments on train shares of all 1260 frozen tendencies, sampling-variance corrected"},
        "reference_casts": REF_N, "tested": len(tested), "base_held_rate": round(base, 4),
        "logloss_raw": round(ll_raw, 5), "logloss_posterior": round(ll_post, 5),
        "mae_raw": round(mae_raw, 5), "mae_posterior": round(mae_post, 5),
        "brier": round(brier, 5), "brier_base": round(brier_base, 5),
        "reliability_bins": bins,
        "hi_conf_held_rate": round(hi_rate, 4) if hi_rate is not None else None,
        "lo_conf_held_rate": round(lo_rate, 4) if lo_rate is not None else None,
        "checks": checks,
        "verdict": "SHIP" if ship else "NO-SHIP",
        "headline_upgrade": bool(headline),
        "caveats": ["cast origin, not landing spot", "retrospective holdout already informed development",
                    "series-cluster bootstrap not feasible from aggregates; tendency-level paired bootstrap used",
                    "61.8% base is a retrospective benchmark, not train-derived",
                    "not coach feedback, not a VOD link"],
    }
    (ROOT / "docs/calibrated-confidence.json").write_text(json.dumps(result, indent=2) + "\n")
    md = f"""# Calibrated watchcard confidence (R40)

Gate predeclared by GPT (relay-claimed gpt-6.3-astra) before evaluation:
log-loss -5%, MAE -3%, Brier skill 5%, ECE <=5pp, >=80% vs <60% separation
>=15pp with >=50 each, bootstrap CI lows >0. Headline upgrade additionally
requires fixed-budget prep replay >=69.9% (existing 66.9% + 3pp).

- Prior: Beta({a:.3f}, {b:.3f}) from train shares of all 1,260 frozen
  tendencies (method of moments, sampling-variance corrected).
- Tested: {len(tested)}; base held rate {base:.1%}.
- Log-loss {ll_post:.4f} vs raw {ll_raw:.4f} ({checks['logloss_rel_reduction_pct']:+.2f}% reduction).
- MAE {mae_post:.4f} vs raw {mae_raw:.4f} ({checks['mae_rel_reduction_pct']:+.2f}% reduction).
- Brier {brier:.4f} vs base {brier_base:.4f} (skill {checks['brier_skill_pct']:+.2f}%).
- ECE {checks['ece_pp']:.2f}pp; separation {checks['separation_pp']}pp
  (hi n={len(hi)} held {hi_rate}, lo n={len(lo_g)} held {lo_rate}).
- Prep replay (rank by P(held), top 3/slice): {100*replay_yield:.1f}% yield.

Verdict: **{result['verdict']}**; headline upgrade: **{headline}**.

Cast origin, not landing spot. Retrospective validation on a holdout that
has informed development — not a pristine prospective claim, not coach
feedback, not a VOD link. Series-cluster bootstrap is not feasible from
published aggregates; tendency-level paired bootstrap used and disclosed.
"""
    (ROOT / "docs/calibrated-confidence.md").write_text(md)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
