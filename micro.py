"""Small-account research only; no broker or order access."""
import math, random

def evaluate(prices, budget=5, pct=100, spread=20, slippage=10, fee=0, _configs=None, _screen=False):
    p=list(map(float,prices)); budget=float(budget)
    if len(p)<240 or any(not math.isfinite(x) or x<=0 for x in p) or not all(math.isfinite(x) for x in (budget,pct,spread,slippage,fee)) or not 1<=budget<=1e9 or not 0<pct<=100 or not 0<=spread<=1000 or not 0<=slippage<=1000 or not 0<=fee<=budget: raise ValueError('Invalid prices, budget or costs')
    n=len(p); a=n//2; b=3*n//4
    def run(cfg,s,e,stress=1):
        window,reverse,alloc=cfg; cash=budget; qty=0; wins=losses=costs=0.; prev=peak=budget; dd=0.; trades=0; halted=False
        r=(spread/2+slippage)*stress/10000; f=fee*stress
        for i in range(s,e):
            signal=p[i-1]>sum(p[i-window:i])/window
            want=(signal!=reverse) and not halted and i<e-1
            if qty and not want:
                value=qty*p[i]; cost=value*r+f; cash+=value-cost; qty=0; costs+=cost; trades+=1
            elif not qty and want:
                value=min(budget*min(alloc,pct/100), (cash-2*f)/(1+r))
                if value>=1 and value*r+f<=value*.02:
                    cost=value*r+f; cash-=value+cost; qty=value/p[i]; costs+=cost; trades+=1
            eq=cash+qty*p[i]; change=eq-prev; wins+=max(change,0); losses+=max(-change,0); prev=eq; peak=max(peak,eq); dd=max(dd,1-eq/peak); halted=halted or dd>=.05
        return dict(net=cash-budget,ending=cash,wins=wins,losses=losses,costs=costs,trades=trades,drawdown=dd)
    configs=[(w,r,x) for w in (5,10,20,30) for r in (False,True) for x in (.2,.25,.4)]
    if _configs is not None: configs=[c for c in configs if c in _configs]
    def ok(x): return x['net']>0 and x['drawdown']<=.05 and x['trades']>=2
    eligible=[]
    for c in configs:
        t=run(c,30,a,2); v=run(c,a,b,2)
        if ok(t) and ok(v): eligible.append((min(t['net'],v['net']),c))
    if _screen: return {c for _,c in eligible}
    best=max(eligible,default=None); final=run(best[1],b,n) if best else dict(net=0,ending=budget,wins=0,losses=0,costs=0,trades=0,drawdown=0)
    stressed=run(best[1],b,n,2) if best else final
    passed=bool(best and ok(final) and ok(stressed))
    return dict(start=budget,**final,qualified=passed,selected=final['ending'] if passed else budget,candidate=str(best[1]) if best else 'None',tested=len(configs),eligible=len(eligible),decision='Research pass only' if passed else 'Keep practice cash')

def markets(seed=4000):
    rows=[]
    for i,name in enumerate(('rising','falling','sideways','crash')):
        rng=random.Random(seed+i); p=[100.]
        for j in range(319): p.append(p[-1]*math.exp((.002,-.002,0,.001)[i]+rng.gauss(0,.012)-(.25 if i==3 and j in (120,260) else 0)))
        rows.append((name,p))
    return rows

def pool(budget=5,pct=100,**kw):
    sets=[evaluate(p,budget,pct,_screen=True,**kw) for _,p in markets()]
    return set.intersection(*sets)

def demo(budget=5,pct=100,**kw):
    allowed=pool(budget,pct,**kw)
    rows=[dict(market=name,**evaluate(p,budget,pct,_configs=allowed,**kw)) for name,p in markets(4100)]
    return {'rows':rows,'retained':len(allowed),'removed':24-len(allowed),'note':'Only configurations profitable in all four training and validation markets remain eligible. Fresh markets are research only.'}

def historical(prices,budget=5,pct=100,**kw):
    return evaluate(prices,budget,pct,_configs=pool(budget,pct,**kw),**kw)