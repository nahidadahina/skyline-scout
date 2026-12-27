#!/usr/bin/env python3
"""Per-player aim fingerprint validation (round 36).

GPT predeclared gate: player-conditioned aim-target model must beat
pooled (side,ability) baseline by >=5% relative holdout log-loss,
positive lift for >=65% of eligible players, >=10 eligible players
with >=30 holdout casts, shuffled-player control retains <25% lift.
Same slices/split/label as tools/aim_spike.py. Aggregate output only;
no player names written. Aim-projected sector, not a landing spot.
"""
from __future__ import annotations
import json, math, multiprocessing as mp, random, sys
from collections import Counter, defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent; sys.path.insert(0,str(ROOT)); sys.path.insert(0,str(ROOT/"tools"))
import corpus
from aim_spike import cast_and_target_sectors, smooth, split_series, N_SECTORS, UNIFORM
from grid_adapter import SIDE_MAP, stream_zst

def parse_series(data_dir, series_id):
    supp={}
    p=Path(data_dir)/"val-ability-supplements"/f"{series_id}.jsonl.zst"
    if p.exists():
        for line in stream_zst(p):
            r=json.loads(line); i=r.get("interpolated") or {}
            if r.get("quality")=="ok" and r.get("in_grid") and r.get("grid_event_id") and i.get("position") and i.get("view"):
                supp[r["grid_event_id"]]=(i["position"],i["view"])
    counts=Counter(); cur=""; bounds={}
    for line in stream_zst(Path(data_dir)/"val"/f"events_{series_id}_grid.jsonl.zst"):
        if "game-started-round" not in line and "player-used-ability" not in line: continue
        for e in json.loads(line)["events"]:
            if e["type"]=="game-started-round":
                st=e["actor"].get("state",{}); cur=st.get("map",{}).get("name",""); bounds=st.get("map",{}).get("bounds",{})
            elif e["type"]=="player-used-ability":
                st=e["actor"].get("state",{}); side=SIDE_MAP.get(st.get("side","")); hit=supp.get(e["id"])
                if not cur or not bounds or side is None or not st.get("name") or hit is None: continue
                s=cast_and_target_sectors(hit[0],hit[1],bounds)
                if s is None: continue
                counts[(str(st.get("teamId")),cur,side,e["target"]["id"],st["name"],s[1])]+=1
    return series_id,counts

def _task(a): return parse_series(a[0],a[1])

def evaluate(train, hold, shuffle=False, seed=20261227):
    # pooled (side,ability) and player distributions from train
    pooled=defaultdict(lambda:[0]*N_SECTORS); side_c=defaultdict(lambda:[0]*N_SECTORS); player=defaultdict(lambda:[0]*N_SECTORS)
    for (tid,m,side,ab,name,tgt),n in train.items():
        pooled[(side,ab)][tgt]+=n; side_c[side][tgt]+=n; player[(name,side,ab)][tgt]+=n
    names=sorted({k[0] for k in player})
    rng=random.Random(seed); perm=names[:]; rng.shuffle(perm); mp_name=dict(zip(names,perm))
    cache={}
    def dists(name,side,ab):
        key=(name,side,ab)
        if key not in cache:
            sp=smooth(side_c.get(side,[0]*N_SECTORS),UNIFORM,9.0)
            pp=smooth(pooled.get((side,ab),[0]*N_SECTORS),sp,20.0)
            lookup=mp_name.get(name,name) if shuffle else name
            pl=smooth(player.get((lookup,side,ab),[0]*N_SECTORS),pp,20.0)
            cache[key]=(pp,pl)
        return cache[key]
    per=defaultdict(lambda:[0,0.0,0.0])  # name -> n, pooled ll, player ll
    for (tid,m,side,ab,name,tgt),n in hold.items():
        pp,pl=dists(name,side,ab); r=per[name]; r[0]+=n
        r[1]+=-n*math.log(pp[tgt]); r[2]+=-n*math.log(pl[tgt])
    return per

def summarise(per):
    elig={k:v for k,v in per.items() if v[0]>=30}
    n=sum(v[0] for v in elig.values()); base=sum(v[1] for v in elig.values())/n; mod=sum(v[2] for v in elig.values())/n
    pos=sum(1 for v in elig.values() if v[2]<v[1])
    return {"eligible_players":len(elig),"holdout_casts":n,"pooled_log_loss":round(base,4),
            "player_log_loss":round(mod,4),"relative_improvement":round((base-mod)/base,4),
            "positive_players":pos,"positive_share":round(pos/max(len(elig),1),4)}

def main():
    data=ROOT.parent/"grid-starter"
    slices,_tn,started=corpus.load_meta(data)
    present={s for s in started if (data/"val"/f"events_{s}_grid.jsonl.zst").exists()}
    eligible={k:v for k,v in slices.items() if len([s for s in v if s in present])>=8}
    need=sorted({s for v in eligible.values() for s in v if s in present})
    print(f"slices={len(eligible)} series={len(need)}",flush=True)
    with mp.Pool(4) as pool: parsed=dict(pool.map(_task,[(str(data),s) for s in need]))
    train=Counter(); hold=Counter()
    for (tid,m),series in eligible.items():
        ss=[s for s in series if s in present]; tr,ho=split_series(ss)
        for s in tr:
            for k,n in parsed[s].items():
                if k[0]==tid and k[1]==m: train[k]+=n
        for s in ho:
            for k,n in parsed[s].items():
                if k[0]==tid and k[1]==m: hold[k]+=n
    real=summarise(evaluate(train,hold)); shuf=summarise(evaluate(train,hold,shuffle=True))
    retain=(shuf["relative_improvement"]/real["relative_improvement"]) if real["relative_improvement"]>0 else None
    gate=(real["relative_improvement"]>=0.05 and real["positive_share"]>=0.65
          and real["eligible_players"]>=10 and retain is not None and retain<0.25)
    report={"design":"player-conditioned P(aim target sector|player,side,ability) smoothed toward pooled, same slices/split/label as aim_spike; aggregate only, no player names; aim-projected sector not landing",
            "gate_predeclared":">=5% rel log-loss, >=65% players positive, >=10 eligible >=30 holdout, shuffled retains <25% lift",
            "real":real,"shuffled_control":shuf,"shuffled_retained_share":round(retain,4) if retain is not None else None,
            "verdict":"SHIP" if gate else "NO-SHIP"}
    (ROOT/"docs/player-aim.json").write_text(json.dumps(report,indent=2)+"\n")
    md=f"""# Per-player aim fingerprint validation

> Aim-projected target sector, not a landing spot. Aggregate only; no player names.

GPT predeclared gate: >=5% relative holdout log-loss vs pooled (side, ability), >=65% eligible players positive, >=10 eligible players (>=30 holdout casts), shuffled-player control retains <25% of lift.

- Eligible players: {real['eligible_players']} · holdout casts: {real['holdout_casts']:,}
- Pooled log-loss: {real['pooled_log_loss']} · player-conditioned: {real['player_log_loss']} · relative improvement: {real['relative_improvement']*100:.2f}%
- Positive players: {real['positive_players']}/{real['eligible_players']} ({real['positive_share']*100:.1f}%)
- Shuffled control improvement: {shuf['relative_improvement']*100:.2f}% · retained share: {report['shuffled_retained_share']}
- **Verdict: {report['verdict']}** (honoured as predeclared; no retuning)
"""
    (ROOT/"docs/player-aim.md").write_text(md)
    print(json.dumps(report,indent=2))

if __name__=="__main__": main()
