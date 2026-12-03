"""Chronological, long-only historical strategy selection. No broker orders."""
import math, statistics as st
from universal import signals, NAMES

def run(prices,start,end,budget,pct,ids,reverse=False,stop=.03,cap=.05):
    cash=float(budget); qty=0.; peak=cash; high=0.; dd=0.; target=0.; halted=False; fees=0.; trades=0; gains=0.; losses=0.; previous=cash
    for i in range(start,end):
        p=prices[i]; equity=cash+qty*p
        desired=0 if i==end-1 else equity*target
        delta=desired-qty*p
        if delta>1e-8:
            value=min(delta,cash/1.001); qty+=value/p; cash-=value*1.001; fees+=value*.001; trades+=1
        elif delta< -1e-8:
            value=min(-delta,qty*p); qty-=value/p; cash+=value*.999; fees+=value*.001; trades+=1
        equity=cash+qty*p; change=equity-previous; gains+=max(0.,change); losses+=max(0.,-change); previous=equity; peak=max(peak,equity); dd=max(dd,1-equity/peak)
        high=max(high,p) if qty>1e-10 else p
        halted=halted or equity<peak*(1-cap)
        if i==end-1: break
        votes=signals(tuple(prices[max(0,i-63):i+1]))
        vote=sum(bool(votes[k]) != reverse for k in ids)/len(ids) if ids else 0
        returns=[b/a-1 for a,b in zip(prices[i-20:i],prices[i-19:i+1])]
        risk=st.pstdev(returns)
        target=min(.25,pct/100)*vote*min(1,.02/max(risk,1e-9))
        if halted or p<high*(1-stop): target=0
    return dict(net=cash-budget,ending=cash,fees=fees,gross_gains=gains,gross_losses=losses,drawdown=dd*100,trades=trades)

def evaluate(prices,budget,pct):
    if len(prices)<240 or any(not math.isfinite(p) or p<=0 for p in prices): raise ValueError('Need at least 240 valid positive daily closing prices.')
    n=len(prices); a=n//2; b=n*3//4
    candidates=[]
    for k in range(11):
        for rev in (False,True):
            for stop in (.03,.06):
                train=run(prices,34,a,budget,pct,[k],rev,stop)
                val=run(prices,a,b,budget,pct,[k],rev,stop)
                candidates.append(dict(ids=[k],reverse=rev,stop=stop,train=train,validation=val,name=NAMES[k]+(' reversed' if rev else ' original')))
    eligible=[x for x in candidates if all(x[z]['net']>0 and x[z]['drawdown']<=5 for z in ('train','validation'))]
    for rev in (False,True):
        ids=list(dict.fromkeys(x['ids'][0] for x in sorted(eligible,key=lambda x:x['validation']['net'],reverse=True) if x['reverse']==rev))[:4]
        if len(ids)>1:
            t=run(prices,34,a,budget,pct,ids,rev); v=run(prices,a,b,budget,pct,ids,rev)
            if t['net']>0 and v['net']>0 and max(t['drawdown'],v['drawdown'])<=5: eligible.append(dict(ids=ids,reverse=rev,stop=.03,train=t,validation=v,name='Combined '+('reversed' if rev else 'original')))
    best=max(eligible,key=lambda x:x['validation']['net'],default=None)
    final=run(prices,b,n,budget,pct,best['ids'],best['reverse'],best['stop']) if best else run(prices,b,n,budget,pct,[])
    qualified=bool(best and final['net']>0 and final['drawdown']<=5)
    return dict(selected_ending=final['ending'] if qualified else budget, rejected_count=len(candidates)-sum(all(x[z]['net']>0 and x[z]['drawdown']<=5 for z in ('train','validation')) for x in candidates), candidate=best['name'] if best else 'None',qualified=qualified,final=final,start=budget,decision='Passed historical test only' if qualified else 'No qualified strategy; stay in practice cash',days=n,training_end=a,validation_end=b,candidates=candidates,benchmark=run(prices,b,n,budget,pct,[11]),note='Adjusted daily closes; next-close execution, 0.1% per side, no real orders. Final test is not used to select candidates. Repeated testing can overfit.')