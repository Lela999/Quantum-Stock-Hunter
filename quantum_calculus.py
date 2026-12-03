"""Classical two-qubit state-vector algebra and calculus-based exposure experiment."""
import math, statistics
from protector import scenario
from quantum_forecast import forecast, simulate as baseline

def algebra(prices):
    p,edge,vol=forecast(prices)
    r=[math.log(b/a) for a,b in zip(prices[-21:-1],prices[-20:])]
    slope=statistics.mean(r[-5:]); acceleration=slope-statistics.mean(r[-10:-5])
    # RY gates on two qubits followed by CNOT; normalized real amplitudes.
    q=1/(1+math.exp(-max(-30,min(30,(slope+.5*acceleration)/max(vol,.0001)))))
    a,b=math.sqrt(1-p),math.sqrt(p); c,d=math.sqrt(1-q),math.sqrt(q)
    state=(a*c,a*d,b*d,b*c)
    # Probability of original signals agreeing is probability of second bit zero after CNOT.
    agreement=state[0]**2+state[2]**2
    # Concave utility U(w)=w*mu - penalty*w^2/2; solve derivative=0.
    mu=edge+.25*slope+.125*acceleration
    penalty=max(.0001,8*vol**2)
    weight=max(0,min(.25,mu/penalty))
    return dict(prob=p,trend_probability=q,agreement=agreement,mu=mu,weight=weight,norm=sum(x*x for x in state),acceleration=acceleration)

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
        f=algebra(prices[:i+1]); high=max(high,price) if qty else price
        if qty: sell=halted or price<high*.97 or f['mu']<=0 or f['prob']<.48
        elif not halted and f['prob']>.55 and f['trend_probability']>.5 and f['agreement']>.5:
            pending=min(pct/100,f['weight'])
    return dict(net=cash+reserve-budget,drawdown=100*dd,reserve=reserve,trades=trades)

def demo(budget,pct):
    paths=[scenario(i,k) for i in range(28000,28008) for k in ('rise','fall','flat','crash')]
    def summary(fn):
        rows=[fn(x,budget,pct) for x in paths]
        return dict(mean_return_pct=statistics.mean(x['net']/budget*100 for x in rows),max_drawdown_pct=max(x['drawdown'] for x in rows),wins=sum(x['net']>0 for x in rows),losses=sum(x['net']<0 for x in rows),trades=sum(x['trades'] for x in rows),mean_reserve=statistics.mean(x['reserve'] for x in rows))
    a=summary(simulate); b=summary(baseline)
    return dict(cases=len(paths),calculus=a,baseline=b,passed=a['mean_return_pct']>max(0,b['mean_return_pct']) and a['max_drawdown_pct']<=b['max_drawdown_pct'],warning='Synthetic prices only; classical two-qubit algebra, finite differences and constrained utility optimization. No quantum advantage established; no orders.')