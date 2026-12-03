"""Common price-only test engine; no orders, no quantum hardware."""
import math, statistics as st
from functools import lru_cache
from protector import scenario
from quantum_calculus import algebra
from quantum_fibonacci import fibonacci
from quantum_forecast import forecast

@lru_cache(maxsize=8192)
def signals(p):
    r=[b/a-1 for a,b in zip(p[-34:-1],p[-33:])]; v=st.pstdev(r); m=st.mean(r); a=algebra(p); f=fibonacci(p)
    z=(p[-1]-st.mean(p[-21:]))/max(st.pstdev(p[-21:]),1e-9)
    return [p[-1]>st.mean(p[-21:]),st.mean(p[-5:])>st.mean(p[-21:]),z<-1 and r[-1]>0,p[-1]>max(p[-21:-1]),m>0 and v<.025,a['prob']>.55 and a['mu']>0,a['agreement']>.5 and a['weight']>0,f['fib_probability']>.5 and a['mu']>0,forecast(p)[0]>.55,st.mean(r[-5:])>st.mean(r[-13:-5]),sum(x>0 for x in r)>len(r)*.6,True]
NAMES=['Trend','Moving average','Mean reversion','Breakout','Low volatility momentum','Quantum probability','Quantum algebra/calculus','Quantum Fibonacci','Empirical amplitude encoding','Acceleration','Directional agreement','Passive exposure benchmark']
def run(p,budget,pct,ids,protected=True, reverse=False):
    cash=float(budget); qty=reserve=0.; peak=budget; dd=0.; target=0.; high=0.; halt=False; trades=0
    for i,price in enumerate(p):
        equity=cash+reserve+qty*price
        desired=0 if i==len(p)-1 else min(cash+qty*price,equity*target)
        delta=desired-qty*price
        if delta>0.000001:
            spend=min(cash,delta*1.001); qty+=spend/(price*1.001); cash-=spend; trades+=1
        elif delta<-.000001:
            sold=min(qty,-delta/price); qty-=sold; cash+=sold*price*.999; trades+=1
            if protected and qty<1e-10:
                lock=max(0,cash-budget); cash-=lock; reserve+=lock
        equity=cash+reserve+qty*price; peak=max(peak,equity); dd=max(dd,1-equity/peak)
        if i<33 or i==len(p)-1: continue
        high=max(high,price) if qty>1e-10 else price
        halt=halt or (protected and equity<peak*.95)
        s=signals(tuple(p[:i+1])); vote=sum((not bool(s[k]) if reverse else bool(s[k])) for k in ids)/len(ids) if ids else 0
        target=min(.25,pct/100)*vote
        if protected and (halt or price<high*.97 or st.pstdev([b/a-1 for a,b in zip(p[max(0,i-20):i],p[max(0,i-20)+1:i+1])])>.05): target=0
    return dict(net=cash+reserve-budget,drawdown=dd*100,trades=trades,reserve=reserve)
def summary(rows,b):
    return dict(mean_return_pct=100*st.mean(x['net'] for x in rows)/b, max_drawdown_pct=max(x['drawdown'] for x in rows),wins=sum(x['net']>1e-8 for x in rows),losses=sum(x['net']<-1e-8 for x in rows),gross_gains=sum(max(0,x['net']) for x in rows),gross_losses=sum(max(0,-x['net']) for x in rows),trades=sum(x['trades'] for x in rows))
def demo(budget,pct):
    groups=[[scenario(i,k) for i in range(seed,seed+3) for k in ('rise','fall','flat','crash')] for seed in (30100,30200,30300)]
    candidates=[]; selected=[]
    for i,name in enumerate(NAMES[:-1]):
        for protect in (False,True):
            a,b=[summary([run(p,budget,pct,[i],protect) for p in g],budget) for g in groups[:2]]
            candidates.append(dict(name=name,protected=protect,training=a,validation=b))
        eligible=[x for x in candidates[-2:] if x['protected'] and all(x[k]['mean_return_pct']>0 and x[k]['max_drawdown_pct']<=5 for k in ('training','validation'))]
        if eligible: selected.append(i)
    final=summary([run(p,budget,pct,selected) for p in groups[2]],budget)
    passive=summary([run(p,budget,pct,[11],False) for p in groups[2]],budget)
    return dict(warning='Synthetic price-only experiments; no historical evidence, orders or quantum advantage. Independent seeds, next-close execution, 0.1% each side. Combined engine always uses protection.',selected=[NAMES[i] for i in selected],candidates=candidates,combined=final,passive=passive,final_cases=len(groups[2]),qualified=bool(selected) and final['mean_return_pct']>0 and final['max_drawdown_pct']<=5)