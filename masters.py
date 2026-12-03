"""Educational synthetic factor laboratory. Not replicas of proprietary strategies."""
import random, statistics, math
NAMES=['Buffett value','Buffett moat proxy','Munger quality','Graham safety','Lynch growth/value','Dalio risk balance proxy','Soros trend proxy','Simons mean reversion proxy','Asness momentum','Asness value','Greenblatt formula proxy','Bogle equal-weight passive proxy']
def market(seed):
    r=random.Random(seed); rows=[]
    for t in range(36):
        common=r.gauss(.004,.045); stocks=[]
        for i in range(24):
            value=r.uniform(-1,1); quality=r.uniform(-1,1); growth=r.uniform(-1,1); momentum=r.uniform(-1,1); vol=r.uniform(.02,.12)
            # Artificial factor premiums are assumptions, not evidence.
            ret=max(-.95,common+.008*value+.006*quality+.004*momentum+r.gauss(0,vol))
            stocks.append((value,quality,growth,momentum,vol,ret))
        rows.append(stocks)
    return rows

def scores(x):
    v,q,g,m,s,_=x
    return (v+.4*q,q-.5*s,q+.3*g,v-.5*s,g+.5*v,-s,m+.3*g,-m,m,v,v+q,0)
def simulate(rows,budget,pct,k,valve=False):
    cash=budget; peak=budget; dd=0; trades=0; prior=set()
    for stocks in rows:
        ranked=sorted(range(len(stocks)),key=lambda i:scores(stocks[i])[k],reverse=True)
        chosen=set(ranked if k==11 else ranked[:6]); exposure=min(1,pct/100)
        if k==5: exposure*=.7
        if valve and k!=11:
            chosen={i for i in chosen if stocks[i][3]>-.35 and stocks[i][4]<.10}
        if not chosen: exposure=0
        turnover=len(chosen.symmetric_difference(prior))/max(1,len(chosen)+len(prior)); cost=cash*exposure*turnover*.002
        cash=cash-cost+cash*exposure*(statistics.mean(stocks[i][-1] for i in chosen) if chosen else 0)
        trades+=len(chosen.symmetric_difference(prior)); prior=chosen
        peak=max(peak,cash); dd=max(dd,1-cash/peak)
    return (100*(cash/budget-1),100*dd,trades)
def demo(budget,pct,selected=None):
    paths=[market(i) for i in range(19000,19032)]; results=[]
    for k,name in enumerate(NAMES):
        if selected is not None and k not in (selected,11): continue
        for valve in ([False] if k==11 else [False,True]):
            r=[simulate(p,budget,pct,k,valve) for p in paths]
            results.append(dict(strategy=name,tesla_inspired_filter=valve,mean_return_pct=round(statistics.mean(x[0] for x in r),4),max_drawdown_pct=round(max(x[1] for x in r),4),positive_cases=sum(x[0]>0 for x in r),cases=len(r)))
    return dict(warning='Synthetic independent monthly snapshots with assumed factor premiums; not historical evidence or exact investor methods. Passive comparator is equal-weight, not an actual index. No orders.',starting_money=budget,results=results)