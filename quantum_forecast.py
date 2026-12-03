"""Classical state-vector probability encoding and next-close synthetic experiment."""
import math, statistics
from protector import scenario

def forecast(prices):
    r=[b/a-1 for a,b in zip(prices[-21:],prices[-20:])] if len(prices)>=21 else []
    if not r: raise ValueError('Need 21 prices')
    # empirical scenarios, shrunk toward zero drift; one qubit per binary event
    drift=statistics.mean(r)*.5
    outcomes=[x-statistics.mean(r)+drift-.002 for x in r]
    p=(sum(x>0 for x in outcomes)+1)/(len(outcomes)+2)
    theta=2*math.asin(math.sqrt(p))
    state=(math.cos(theta/2),math.sin(theta/2)) # RY(theta)|0>
    return state[1]**2,statistics.mean(outcomes),statistics.pstdev(outcomes)

def simulate(prices,budget,pct,valves=True):
    cash=float(budget); reserve=qty=0.; peak=budget; dd=0.; pending=None; trades=0; high=0.; forecasts=[]; halted=False
    for i,p in enumerate(prices):
        if qty and (pending=='sell' or i==len(prices)-1):
            cash+=qty*p*.999; qty=0.; trades+=1
            if valves:
                lock=max(0,cash+reserve-budget-reserve); cash-=lock; reserve+=lock
        elif pending=='buy' and i<len(prices)-1 and not qty:
            spend=min(cash,budget*min(pct,25)/100); cash-=spend; qty=spend/(p*1.001); high=p; trades+=1
        pending=None; equity=cash+reserve+qty*p; peak=max(peak,equity); dd=max(dd,1-equity/peak)
        if i<20 or i==len(prices)-1: continue
        prob,edge,vol=forecast(prices[:i+1]); forecasts.append((prob,prices[i+1]/p-1>.002))
        resistance=(1+10*vol+max(0,-edge)*30)**3 if valves else 1
        high=max(high,p) if qty else p
        halted=halted or (valves and equity<peak*.97)
        if qty and (prob<.48 or edge<0 or (valves and (p<high*.97 or halted))): pending='sell'
        elif not qty and not halted and prob>.55 and edge/resistance>.0005: pending='buy'
    return dict(net=cash+reserve-budget,drawdown=dd*100,reserve=reserve,trades=trades,brier=statistics.mean((p-y)**2 for p,y in forecasts))

def demo(b,p):
    paths=[scenario(i,k) for i in range(22000,22008) for k in ('rise','fall','flat','crash')]
    def summarize(v):
        r=[simulate(x,b,p,v) for x in paths]
        return dict(mean_return_pct=statistics.mean(x['net']/b*100 for x in r),max_drawdown_pct=max(x['drawdown'] for x in r),wins=sum(x['net']>0 for x in r),losses=sum(x['net']<0 for x in r),trades=sum(x['trades'] for x in r),mean_reserve=statistics.mean(x['reserve'] for x in r),brier=statistics.mean(x['brier'] for x in r))
    a,z=summarize(True),summarize(False)
    return dict(quantum_forecast=True,cases=len(paths),protected=a,baseline=z,passed=a['mean_return_pct']>max(0,z['mean_return_pct']) and a['max_drawdown_pct']<=z['max_drawdown_pct'],warning='Synthetic next-period estimates; classical one-qubit RY state simulation, not quantum hardware or proven forecasting advantage. No orders.')