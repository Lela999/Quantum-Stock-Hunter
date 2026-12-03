"""Experimental Fibonacci filter; classical simulation, not quantum advantage."""
import math, statistics
from protector import scenario
from quantum_calculus import algebra, simulate as baseline
RATIOS=(.236,.382,.5,.618,.786)
def fibonacci(prices):
    f=algebra(prices)
    window=prices[-21:]; lo,hi=min(window),max(window)
    levels=[hi-(hi-lo)*r for r in RATIOS]
    # Favor proximity to a retracement during a positive short-term trend.
    distance=min(abs(prices[-1]-x) for x in levels)/max(hi-lo,1e-12)
    p=max(0.,min(1.,1-distance*4)) if hi>lo and prices[-1]>prices[-3] else 0.
    # RY rotation on a single qubit: Born probability of state |1>.
    theta=2*math.asin(math.sqrt(p)); state=(math.cos(theta/2),math.sin(theta/2))
    f.update(fib_probability=state[1]**2,fib_levels=levels,fib_norm=sum(x*x for x in state))
    return f

def simulate(prices,budget,pct):
    cash=float(budget); reserve=qty=0.; peak=budget; dd=0.; high=0.; pending=0.; sell=False; halted=False; trades=0
    for i,price in enumerate(prices):
        if qty and (sell or i==len(prices)-1):
            cash+=qty*price*.999; qty=0.; trades+=1
            lock=max(0,cash-budget); cash-=lock; reserve+=lock
        elif pending and not qty and i<len(prices)-1:
            spend=min(cash,budget*pending); cash-=spend; qty=spend/(price*1.001); high=price; trades+=1
        pending=0.; sell=False
        equity=cash+reserve+qty*price; peak=max(peak,equity); dd=max(dd,1-equity/peak)
        halted=halted or equity<peak*.97
        if i<20 or i==len(prices)-1: continue
        f=fibonacci(prices[:i+1]); high=max(high,price) if qty else price
        if qty: sell=halted or price<high*.97 or f['mu']<=0 or f['prob']<.48
        elif not halted and f['prob']>.55 and f['trend_probability']>.5 and f['agreement']>.5 and f['fib_probability']>.5:
            pending=min(pct/100,f['weight'])*f['fib_probability']
    return dict(net=cash+reserve-budget,drawdown=100*dd,reserve=reserve,trades=trades)

def demo(budget,pct):
    paths=[scenario(i,k) for i in range(29000,29008) for k in ('rise','fall','flat','crash')]
    def summary(fn):
        rows=[fn(x,budget,pct) for x in paths]
        return dict(mean_return_pct=statistics.mean(x['net']/budget*100 for x in rows),max_drawdown_pct=max(x['drawdown'] for x in rows),wins=sum(x['net']>0 for x in rows),losses=sum(x['net']<0 for x in rows),trades=sum(x['trades'] for x in rows),mean_reserve=statistics.mean(x['reserve'] for x in rows))
    a,b=summary(simulate),summary(baseline)
    return dict(cases=len(paths),fibonacci=a,baseline=b,passed=a['mean_return_pct']>max(0,b['mean_return_pct']) and a['max_drawdown_pct']<=b['max_drawdown_pct'],warning='Synthetic prices only; Fibonacci proximity encoded by classical RY simulation. No demonstrated quantum advantage or future profit. No orders.')