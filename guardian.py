"""Classical simulation of a two-qubit risk circuit; heuristic, not calibrated probability."""
import math, statistics, random

def assess(p):
    if len(p)<20 or any(not math.isfinite(x) or x<=0 for x in p): raise ValueError('Need 20 valid positive prices')
    r=[b/a-1 for a,b in zip(p[-20:-1],p[-19:])]
    momentum=p[-1]/p[-4]-1
    draw=1-p[-1]/max(p[-10:])
    vol=statistics.pstdev(r)
    a=min(1,max(0,-momentum*15+draw*5)); b=min(1,vol*20)
    # RY rotations on |00>, followed by CNOT; exact statevector amplitudes.
    x,y=math.asin(math.sqrt(a)),math.asin(math.sqrt(b))
    state=[math.cos(x)*math.cos(y),math.cos(x)*math.sin(y),math.sin(x)*math.sin(y),math.sin(x)*math.cos(y)]
    score=sum(v*v for v in state[1:]); rng=random.Random(42)
    mu=statistics.mean(r[-5:]); losses=sum(sum(rng.gauss(mu,vol) for _ in range(3))<-.03 for _ in range(256))/256
    risk=max(score,losses)
    return {'risk_score':round(risk*100,2),'signal':'SELL REVIEW' if risk>=.55 or draw>=.025 else 'HOLD / MONITOR','momentum_pct':round(momentum*100,3),'drawdown_pct':round(draw*100,3),'simulated_decline_frequency':round(losses*100,2),'note':'Heuristic score; not a calibrated probability. Classical two-qubit simulation.'}

def simulate(prices,budget,pct):
    cash=float(budget); qty=0.; peak=cash; high=0.; entry=0.; pending=None; trades=0; curve=[]; dd=0.; cap=budget*pct/100
    for i,p in enumerate(prices):
        if pending=='buy' and cash>=1:
            spend=min(cash,cap); qty=spend/(p*1.001); cash-=spend; entry=high=p; trades+=1
        elif pending=='sell' and qty:
            cash+=qty*p*.999; qty=0.; trades+=1
        pending=None; equity=cash+qty*p; peak=max(peak,equity); dd=max(dd,1-equity/peak); curve.append(round(equity,2))
        if i<19: continue
        s=assess(prices[i-19:i+1]); high=max(high,p)
        if qty and (s['signal']=='SELL REVIEW' or p/high<=.98 or p/entry<=.97): pending='sell'
        elif not qty and equity>=budget*.98 and s['risk_score']<35 and p>prices[i-3] and p<statistics.mean(prices[i-19:i+1]): pending='buy'
    return {'ending_equity':round(equity,2),'return_pct':round((equity/budget-1)*100,3),'max_drawdown_pct':round(dd*100,3),'executions':trades,'equity_curve':curve,'note':'Simulated automatic exits at next close; 0.1% cost per side. Gaps can exceed loss targets.'}