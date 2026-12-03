"""Offline research only; next-close fills and fixed costs, no orders."""
import itertools, statistics, math
from protector import scenario

def simulate(prices,budget,pct,spec):
    family,w,stop=spec; cash=float(budget); qty=0.; peak=cash; dd=0.; high=0.; pending=None; trades=0
    for i,p in enumerate(prices):
        if pending=='buy':
            spend=min(cash,budget*min(pct,25)/100); qty=spend/(p*1.001); cash-=spend; high=p; trades+=1
        elif pending=='sell' and qty:
            cash+=qty*p*.999; qty=0.; trades+=1
        pending=None; equity=cash+qty*p; peak=max(peak,equity); dd=max(dd,1-equity/peak)
        if family=='cash' or i<w: continue
        window=prices[i-w:i]; avg=statistics.mean(window); mom=p/prices[i-5]-1; high=max(high,p)
        vol=statistics.pstdev([b/a-1 for a,b in zip(window,window[1:])]); risk=1-(1-min(1,max(0,-mom*10)))*(1-min(1,vol*20))
        enter,exit_={'trend':(p>avg and mom>0,p<avg),'breakout':(p>max(window),p<avg),'reversion':(p<avg*.98,p>=avg),'defensive':(p>avg and mom>0 and vol<.012,p<avg or mom<0),'quantum':(p>avg and mom>0 and risk<.2,p<avg or risk>.35),'momentum':(mom>.015,mom<0)}[family]
        if qty and (exit_ or p<high*(1-stop) or equity<budget*.99): pending='sell'
        elif not qty and enter and equity>=budget*.99: pending='buy'
    equity=cash+qty*prices[-1]*.999; dd=max(dd,1-equity/peak)
    return (100*(equity/budget-1),100*dd,trades)

def score(paths,budget,pct,spec):
    r=[simulate(p,budget,pct,spec) for p in paths]; returns=[x[0] for x in r]
    return dict(name=f'{spec[0]} / {spec[1]} days / {spec[2]*100:.0f}% stop',mean=statistics.mean(returns),worst=min(returns),drawdown=max(x[1] for x in r),wins=sum(x>1e-8 for x in returns),losses=sum(x< -1e-8 for x in returns),cases=len(r),trades=sum(x[2] for x in r))

def discover(train,validation,test,budget,pct):
    specs=list(itertools.product(('trend','breakout','reversion','defensive','quantum','momentum'),(10,20,30),(.01,.02,.04)))
    ranked=sorted([(score(train,budget,pct,s),s) for s in specs],key=lambda x:x[0]['mean'],reverse=True)
    shortlist=[(a,score(validation,budget,pct,s),s) for a,s in ranked[:8]]
    eligible=[x for x in shortlist if x[1]['mean']>0 and x[1]['drawdown']<=1 and x[1]['losses']==0 and x[1]['trades']>0]
    chosen=max(eligible,key=lambda x:x[1]['mean']) if eligible else None
    spec=chosen[2] if chosen else ('cash',10,.01)
    final=score(test,budget,pct,spec); passed=bool(chosen and final['mean']>0 and final['drawdown']<=1 and final['losses']==0)
    return dict(discovery=True,count=len(specs),leaderboard=[dict(training=a,validation=b) for a,b,s in shortlist],final=final,passed=passed,decision=spec[0] if passed else 'cash',budget=budget,training_cases=len(train),validation_cases=len(validation),test_cases=len(test))

def demo(budget,pct):
    def paths(start): return [scenario(i,k) for i in range(start,start+8) for k in ('rise','fall','flat','crash')]
    return discover(paths(100),paths(200),paths(300),budget,pct)