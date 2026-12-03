"""Fictional division names, real classical research algorithms; no broker access."""
import math, random, statistics as st
from universal import signals, NAMES

def donation(net,percent):
    if not math.isfinite(net) or not math.isfinite(percent) or not 0<=percent<=100: raise ValueError('Invalid contribution inputs.')
    return max(0,net)*percent/100

def evaluate(prices,budget,pct,percent=25,spread=20,slippage=10,fee=0):
    prices=list(map(float,prices)); budget=float(budget)
    if len(prices)<240 or any(not math.isfinite(p) or p<=0 for p in prices) or not math.isfinite(budget) or budget<=0 or not 0<pct<=100: raise ValueError('Need 240 valid prices and positive budget.')
    if not 0<=spread<=1000 or not 0<=slippage<=1000 or not 0<=fee<=budget: raise ValueError('Invalid costs.')
    donation(0,percent)
    n=len(prices); a=n//2; b=n*3//4
    features=[None]*34+[signals(tuple(prices[max(0,i-63):i+1])) for i in range(34,n)]
    vols=[0]*34+[st.pstdev([y/x-1 for x,y in zip(prices[i-20:i],prices[i-19:i+1])]) for i in range(34,n)]
    rate=(spread/2+slippage)/10000
    def run(cfg,s,e,stress=1):
        ids,rev,stop=cfg; cash=budget; qty=0.; target=0.; high=0.; peak=budget; prev=budget; wins=losses=fees=dd=0.; trades=0; halt=False
        for i in range(s,e):
            p=prices[i]; eq=cash+qty*p; delta=(0 if i==e-1 else eq*target)-qty*p; r=rate*stress; f=fee*stress
            if delta>1e-8 and cash>2*f:
                value=min(delta,(cash-2*f)/(1+r)); qty+=value/p; cash-=value*(1+r)+f; fees+=value*r+f; trades+=1
            elif delta< -1e-8:
                value=min(-delta,qty*p); qty-=value/p; cash+=value*(1-r)-f; fees+=value*r+f; trades+=1
            eq=cash+qty*p; change=eq-prev; wins+=max(0,change); losses+=max(0,-change); prev=eq; peak=max(peak,eq); dd=max(dd,1-eq/peak)
            high=max(high,p) if qty>1e-10 else p; halt=halt or dd>=.05
            vote=sum(bool(features[i][k])!=rev for k in ids)/len(ids) if ids else 0
            target=min(.25,pct/100)*vote*min(1,.01/max(vols[i],1e-9))
            if halt or p<high*(1-stop): target=0
        return dict(ending=cash,net=cash-budget,gross_gains=wins,gross_losses=losses,fees=fees,drawdown=dd*100,trades=trades)
    # Aurum: price strategies; Quantaria: inherited quantum-inspired signals.
    configs=[((k,),rev,stop) for k in range(11) for rev in (False,True) for stop in (.03,.06)]
    # Eden: seeded mutation and crossover on training only; Cognitia: voting ensembles.
    rng=random.Random(3900); cache={}
    def train(c):
        if c not in cache: cache[c]=run(c,34,a,2)
        return cache[c]['net'] if cache[c]['drawdown']<=5 else -budget
    for _ in range(3):
        parents=sorted(set(configs),key=lambda c:(train(c),c),reverse=True)[:8]
        for _ in range(12):
            x,y=rng.choices(parents,k=2); ids=tuple(sorted(set(x[0]+y[0]+(rng.randrange(11),))))[:5]; configs.append((ids,x[1] if rng.random()<.8 else not x[1],rng.choice((.03,.06))))
    configs=list(dict.fromkeys(configs)); eligible=[]
    # Fortunia: double-cost stress and drawdown; Sapientia: chronological isolation.
    def ok(r): return r['net']>1e-8 and r['drawdown']<=5 and r['trades']>=2
    for c in configs:
        t=run(c,34,a,2); v=run(c,a,b,2)
        if ok(t) and ok(v): eligible.append((min(t['net'],v['net']),c))
    best=max(eligible,default=None); cfg=best[1] if best else ((),False,.03)
    final=run(cfg,b,n); stressed=run(cfg,b,n,2); passive=run(((11,),False,1),b,n,2)
    passed=bool(best and ok(final) and ok(stressed) and stressed['net']>max(0,passive['net']))
    # Humanitaria: hypothetical donation from qualified positive net only.
    gift=donation(final['net'] if passed else 0,percent)
    return dict(start=budget,final=final,stressed=stressed,benchmark=passive,qualified=passed,candidate=' + '.join(NAMES[k] for k in cfg[0])+(' reversed' if cfg[1] else ' original') if best else 'None',configurations=len(configs),eligible=len(eligible),selected_ending=final['ending'] if passed else budget,contribution=gift,after_contribution=(final['ending'] if passed else budget)-gift,decision='Research pass only; no orders' if passed else 'Rejected; retain practice cash',note='Daily equity changes, costs included. Fictional division names; classical computation. Final window not used for selection. Passive benchmark uses same risk engine. No actual donations or orders.')

def demo(budget,pct,**kwargs):
    rows=[]
    for i,k in enumerate(('rise','fall','flat','crash')):
        rng=random.Random(39000+i); p=[100.]
        for j in range(319): p.append(p[-1]*math.exp({'rise':.002,'fall':-.002,'flat':0,'crash':.001}[k]+rng.gauss(0,.012)-(0.25 if k=='crash' and j in (120,260) else 0)))
        rows.append(dict(market=k,**evaluate(p,budget,pct,**kwargs)))
    return dict(rows=rows,note='Four independent artificial markets; not one account.')