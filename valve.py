"""Simulation only: segregate realized net gains above initial trading capital."""
from decimal import Decimal, ROUND_DOWN
from protector import scenario
D=lambda x: Decimal(str(x))
CENT=D('.01')
def simulate(prices,budget,pct):
    initial=D(budget); cash=initial; reserve=D(0); qty=D(0); pending=None; events=[]; curve=[]; high=D(0)
    def sell(p,i):
        nonlocal cash,qty,reserve
        cash+=qty*p*D('.999'); qty=D(0)
        gain=max(D(0),cash-initial).quantize(CENT,rounding=ROUND_DOWN)
        cash-=gain; reserve+=gain
        events.append(dict(day=i+1,locked=float(gain),reserve=float(reserve)))
    for i,raw in enumerate(prices):
        p=D(raw)
        if not p.is_finite() or p<=0: raise ValueError('Invalid price')
        if pending=='buy':
            spend=min(cash,initial*min(D(pct),D(25))/100)
            if spend>=CENT: cash-=spend; qty=spend/(p*D('1.001')); high=p
        elif pending=='sell' and qty: sell(p,i)
        pending=None
        if i==len(prices)-1 and qty: sell(p,i)
        curve.append(dict(day=i+1,reserve=float(reserve),total=float(cash+qty*p+reserve)))
        if i<10 or i==len(prices)-1: continue
        avg=sum(D(x) for x in prices[i-10:i])/10
        high=max(high,p)
        if qty and (p<avg or p<high*D('.98')): pending='sell'
        elif not qty and p>avg and p>D(prices[i-5]) and cash>=initial*D('.99'): pending='buy'
    return dict(start=float(initial),reserve=float(reserve),trading_cash=float(cash),total=float(cash+reserve),net=float(cash+reserve-initial),events=events,curve=curve)
def demo(budget,pct):
    paths={'Rising then crashing': [100*1.012**i for i in range(30)]+[130,125,90,70,60,55], 'Steady rise':scenario(12,'rise'), 'Falling market':scenario(12,'fall'), 'Sudden crash':scenario(12,'crash')}
    return dict(valve=True,runs={k:simulate(p,budget,pct) for k,p in paths.items()})