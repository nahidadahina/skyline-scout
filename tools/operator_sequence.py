#!/usr/bin/env python3
"""Round 31: Operator economy profile + sequence tendencies.

GPT-set frozen gates (gpt-6.3-astra, relay-claimed, set before results):
B: economy known >=90% eligible team-rounds; displayed bucket >=30
rounds; no inferred buy/carry/pickup (only Operator damage/kill
engagements observable); predictive check: (side,economy-diff bucket)
vs side-only log-loss on chronological holdout, SHIP iff >=0.5%
relative improvement. C: paths opening-duel winner side -> plant
yes/no -> attack round win; train path >=100 rounds, holdout >=30;
SHIP iff Brier improves >=5% relative vs plant-stage baseline and
max path probability error <=10pp. No causal claims.
Sample: series in >=8-series team x map slices, chronological split
first ceil(2n/3) series train. Aggregates only.
"""
from __future__ import annotations
import argparse, json, math, sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent; sys.path.insert(0,str(ROOT/'tools')); sys.path.insert(0,str(ROOT))
import corpus
from grid_adapter import SIDE_MAP, stream_zst
from feature_model_v2 import economy_bucket, truncate_envelope
import subprocess

def parse_series(data_dir, sid):
    rounds={}  # (game,round)->dict
    cur=None; game=''; rno=0; teams={}; net={}; sides={}
    feed=Path(data_dir)/'val'/f'events_{sid}_grid.jsonl.zst'
    proc=subprocess.Popen(['zstd','-dc',str(feed)],stdout=subprocess.PIPE)
    keys=tuple(k.encode() for k in ('game-started-round','player-killed-player','player-damaged-player','player-completed-plantBomb','team-won-round'))
    for line in proc.stdout:
        head=line[:line.find(b',"seriesStateDelta":')] if b',"seriesStateDelta":' in line else line
        if not any(k in head for k in keys): continue
        if b'player-damaged-player' in head and b'operator' not in head and not any(k in head for k in keys[:2]+keys[3:]): continue
        env=truncate_envelope(line) or json.loads(line)
        for ev in env['events']:
            kind=ev['type']; actor=ev.get('actor',{}); state=actor.get('state',{})
            if kind=='game-started-round':
                game=state.get('id','')
                for seg in state.get('segments',[]):
                    if seg.get('type')=='round' and seg.get('started') and not seg.get('finished'):
                        rno=seg.get('sequenceNumber',rno+1)
                teams={str(t.get('id')):t for t in state.get('teams',[])}
                net={str(t.get('id')):t.get('netWorth') for t in state.get('teams',[])}
                # side per team from players if present
                sides={}
                for t in state.get('teams',[]):
                    for p in t.get('players',[]) or []:
                        if p.get('side'): sides[str(t.get('id'))]=SIDE_MAP.get(p['side'])
                cur={'game':game,'round':rno,'net':dict(net),'sides':dict(sides),'op':set(),'first_kill_team':None,'plant':False,'winner':None,'map':state.get('map',{}).get('name','')}
                rounds[(game,rno)]=cur
            elif cur is None: continue
            elif kind in ('player-killed-player','player-damaged-player'):
                delta=actor.get('stateDelta',{}).get('round',{}) or {}
                is_op=bool((delta.get('weaponKills') or {}).get('operator')) or any((s.get('source') or {}).get('name')=='operator' for s in (actor.get('stateDelta',{}).get('game',{}).get('damageDealtSources') or []))
                tid=str(state.get('teamId'))
                if state.get('side'): cur['sides'].setdefault(tid,SIDE_MAP.get(state['side']))
                if is_op and tid!='None': cur['op'].add(tid)
                if kind=='player-killed-player' and cur['first_kill_team'] is None and tid!='None':
                    cur['first_kill_team']=tid
            elif kind=='player-completed-plantBomb':
                cur['plant']=True
            elif kind=='team-won-round':
                cur['winner']=str(state.get('id'))
    proc.wait()
    out=[]
    for r in rounds.values():
        if r['winner'] and len(r['net'])==2:
            r=dict(r); r['op']=sorted(r['op']); out.append(r)
    return sid,out

def _task(a): return parse_series(Path(a[0]),a[1])

def prob(counts,key,prior=0.5,strength=20):
    n,w=counts.get(key,(0,0)); return (w+strength*prior)/(n+strength)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--data-dir',default='../grid-starter'); ap.add_argument('--workers',type=int,default=4); a=ap.parse_args()
    data=Path(a.data_dir); slices,names,started=corpus.load_meta(data)
    eligible={k:v for k,v in slices.items() if len(v)>=8}
    series=sorted({s for v in eligible.values() for s in v},key=lambda s:(started[s],s))
    cut=math.ceil(2*len(series)/3); train=set(series[:cut])
    with Pool(a.workers) as p: parsed=dict(p.imap_unordered(_task,[(str(data),s) for s in series],chunksize=1))
    # B counters
    b_train=Counter(); b_train_w=Counter(); base_train=Counter(); base_train_w=Counter()
    bucket_all=Counter(); bucket_op=Counter(); econ_known=0; team_rounds=0
    hold=[]  # (side,bucket,op)
    # C counters path->(n,attack_wins)
    c_train=defaultdict(lambda:[0,0]); plant_train=defaultdict(lambda:[0,0]); c_hold=[]
    rounds_total=0
    for sid in series:
        is_train=sid in train
        for r in parsed[sid]:
            rounds_total+=1
            tids=list(r['net'].keys())
            for tid in tids:
                team_rounds+=1
                opp=[x for x in tids if x!=tid][0]
                own,oppnw=r['net'].get(tid),r['net'].get(opp)
                diff=own-oppnw if own is not None and oppnw is not None else None
                bucket=economy_bucket(diff); side=r['sides'].get(tid) or 'unknown'
                if bucket!='unknown': econ_known+=1
                op=1 if tid in r['op'] else 0
                bucket_all[(side,bucket)]+=1; bucket_op[(side,bucket)]+=op
                if is_train:
                    b_train[(side,bucket)]+=1; b_train_w[(side,bucket)]+=op
                    base_train[side]+=1; base_train_w[side]+=op
                else: hold.append((side,bucket,op))
            # sequence attacker perspective
            atk=[t for t,s in r['sides'].items() if s=='attack']
            if atk and r['first_kill_team']:
                fk='attack' if r['first_kill_team']==atk[0] else 'defense'
                path=(fk,'plant' if r['plant'] else 'no_plant')
                aw=1 if r['winner']==atk[0] else 0
                if is_train:
                    c_train[path][0]+=1; c_train[path][1]+=aw
                    plant_train[path[1]][0]+=1; plant_train[path[1]][1]+=aw
                else: c_hold.append((path,aw))
    def logloss(rows,pred):
        return -sum(y*math.log(max(pred(r),1e-9))+(1-y)*math.log(max(1-pred(r),1e-9)) for r in rows for y in [r[2]])/len(rows)
    base_counts={k:(base_train[k],base_train_w[k]) for k in base_train}
    b_counts={k:(b_train[k],b_train_w[k]) for k in b_train}
    base_ll=logloss(hold,lambda r:prob(base_counts,r[0]))
    b_ll=logloss(hold,lambda r:prob(b_counts,(r[0],r[1]),prob(base_counts,r[0])))
    b_rel=(base_ll-b_ll)/base_ll
    econ_cov=econ_known/team_rounds
    b_ship=econ_cov>=0.90 and b_rel>=0.005
    # C eval
    paths=[]
    for path in sorted(c_train):
        hn=sum(1 for p,y in c_hold if p==path); hw=sum(y for p,y in c_hold if p==path)
        tn,tw=c_train[path]; pp=prob({path:(tn,tw)},path)
        paths.append({'path':list(path),'train_rounds':tn,'train_attack_win_rate':round(tw/tn,4),'holdout_rounds':hn,'holdout_attack_win_rate':round(hw/hn,4) if hn else None,'prob_error_pp':round(abs(pp-hw/hn)*100,2) if hn else None})
    def brier(pred): return sum((pred(p)-y)**2 for p,y in c_hold)/len(c_hold)
    c_b=brier(lambda p:prob({p:tuple(c_train[p])},p))
    base_b=brier(lambda p:prob({p[1]:tuple(plant_train[p[1]])},p[1]))
    c_rel=(base_b-c_b)/base_b
    max_err=max(x['prob_error_pp'] or 0 for x in paths)
    support=all(x['train_rounds']>=100 and x['holdout_rounds']>=30 for x in paths)
    plant_aw=[y for p,y in c_hold if p[1]=='plant']; plant_rate=sum(plant_aw)/len(plant_aw) if plant_aw else 0
    c_ship=support and c_rel>=0.05 and max_err<=10 and plant_rate<=0.95  # validity: >95% post-plant attack wins = plant capture artifact
    report={'source':'GRID starter aggregates only','design':'GPT-set frozen gates; B economy-known>=90% and holdout log-loss >=0.5% vs side-only; C Brier >=5% vs plant baseline, max error<=10pp, support train>=100/holdout>=30 per path. Operator=damage/kill engagements only, not buy/carry. Sequence descriptive, not causal.',
    'population':{'series':len(series),'train_series':len(train),'holdout_series':len(series)-len(train),'rounds':rounds_total,'team_rounds':team_rounds},
    'operator_economy':{'verdict':'SHIP' if b_ship else 'NO-SHIP','economy_known_share':round(econ_cov,4),'holdout_team_rounds':len(hold),'baseline_log_loss':round(base_ll,6),'economy_log_loss':round(b_ll,6),'relative_improvement':round(b_rel,6),
      'buckets':[{'side':s,'economy_diff_bucket':b,'team_rounds':n,'operator_engagement_rounds':bucket_op[(s,b)],'engagement_rate':round(bucket_op[(s,b)]/n,4)} for (s,b),n in sorted(bucket_all.items()) if n>=30]},
    'sequence':{'verdict':'SHIP' if c_ship else 'NO-SHIP','holdout_rounds':len(c_hold),'baseline_brier':round(base_b,6),'sequence_brier':round(c_b,6),'relative_brier_improvement':round(c_rel,6),'max_prob_error_pp':max_err,'paths':paths}}
    (ROOT/'docs/operator-sequence.json').write_text(json.dumps(report,indent=2)+'\n')
    md=['# Operator economy profile + sequence tendencies (round 31)','',report['design'],'',
    f"Population: {len(series)} series ({len(train)} train / {len(series)-len(train)} holdout), {rounds_total:,} rounds, {team_rounds:,} team-rounds.",'',
    f"## B Operator economy — {report['operator_economy']['verdict']}",'',
    f"Economy known {econ_cov:.1%}; holdout log-loss {b_ll:.4f} vs side-only {base_ll:.4f} ({b_rel:+.2%} relative). Operator rows are damage/kill engagements only — not purchases, possession, carry or pickup; no engagement does not mean no Operator.",'',
    '| Side | Economy-diff bucket | Team-rounds | Engagement rounds | Rate |','|---|---|---:|---:|---:|']
    for x in report['operator_economy']['buckets']: md.append(f"| {x['side']} | {x['economy_diff_bucket']} | {x['team_rounds']:,} | {x['operator_engagement_rounds']:,} | {x['engagement_rate']:.1%} |")
    md+=['',f"## C Sequence tendencies — {report['sequence']['verdict']}",'',
    f"Brier {c_b:.4f} vs plant-stage baseline {base_b:.4f} ({c_rel:+.2%} relative); max path error {max_err:.1f}pp. Descriptive conditional rates, not causal.",'',
    '| Opening duel | Plant | Train rounds | Train attack win | Holdout rounds | Holdout attack win |','|---|---|---:|---:|---:|---:|']
    for x in paths: md.append(f"| {x['path'][0]} | {x['path'][1]} | {x['train_rounds']:,} | {x['train_attack_win_rate']:.1%} | {x['holdout_rounds']:,} | {x['holdout_attack_win_rate']:.1%} |")
    (ROOT/'docs/operator-sequence.md').write_text('\n'.join(md)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__': main()
