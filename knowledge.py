"""V36: cost stress, chronological validation, cash and passive benchmarks. Research only."""
import math, statistics
from historical import run
from universal import NAMES

def evaluate(prices,budget,pct):
    if len(prices)<240 or any(not math.isfinite(p) or p<=0 for p in prices):
        raise ValueError('Need 240 positive finite daily prices.')
    n=len(prices); a=n//2; b=n*3//4; mid=(a+b)//2
    configs=[([k],rev,stop) for k in range(11) for rev in (False,True) for stop in (.03,.06)]
    configs += [([0,1,4,10],rev,.03) for rev in (False,True)]
    def score(cfg,s,e):
        ids,rev,stop=cfg
        r=run(prices,s,e,budget,pct,ids,rev,stop)
        # Conservative extra cost allowance equal to baseline fees (not a separate execution simulation).
        r['stress_net']=r['net']-r['fees']; return r
    def qualifies(r): return r['stress_net']>1e-8 and r['drawdown']<=5 and r['trades']>=2
    eligible=[]
    for cfg in configs:
        rows=[score(cfg,s,e) for s,e in [(34,a),(a,mid),(mid,b)]]
        if all(qualifies(r) for r in rows): eligible.append((min(r['stress_net'] for r in rows),cfg))
    best=max(eligible,key=lambda x:x[0],default=None)
    final=score(best[1],b,n) if best else score(([],False,.03),b,n)
    passive=score(([11],False,1.),b,n)
    passed=bool(best and qualifies(final) and final['stress_net']>max(0,passive['stress_net']))
    name='None' if not best else ' + '.join(NAMES[k] for k in best[1][0])+(' reversed' if best[1][1] else ' original')
    return dict(start=budget,selected_ending=final['ending'] if passed else budget,candidate=name,qualified=passed,final=final,benchmark=passive,configurations=len(configs),eligible=len(eligible),rejected_count=len(configs)-len(eligible),decision='Historical research pass only; no orders enabled' if passed else 'No qualified winner; keep practice cash',note='Three chronological selection windows; untouched final window; extra fee allowance; passive signal benchmark uses the same risk engine, not buy and hold. Repeated use of the same history can overfit.')

def demo(budget,pct):
    from protector import scenario
    rows=[]
    for i,k in enumerate(('rise','fall','flat','crash')):
        p=scenario(36000+i,k)
        # Generate a continuous synthetic series if legacy scenario is shorter than 240.
        if len(p)<240:
            import random
            rng=random.Random(36000+i); p=[100.]
            for j in range(319):
                drift={'rise':.002,'fall':-.002,'flat':0,'crash':.001}[k]
                p.append(p[-1]*math.exp(drift+rng.gauss(0,.012)-(0.18 if k=='crash' and j in (120,250) else 0)))
        r=evaluate(p,budget,pct); rows.append(dict(market=k,**r))
    return dict(rows=rows,start=budget,passed=sum(r['qualified'] for r in rows),note='Synthetic scenarios only. No real money or broker orders.')