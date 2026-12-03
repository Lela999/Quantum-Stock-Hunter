"""Experimental walk-forward strategy gate. No broker orders."""
import math, random, statistics

STRATEGIES=('cash','trend','defensive','quantum')
def simulate(prices,budget,pct,method):
    if len(prices)<22 or any(not math.isfinite(p) or p<=0 for p in prices): raise ValueError('Need 22 positive prices')
    cash=float(budget); qty=0.; peak=cash; dd=0.; trades=0; pending=None; high=0.; curve=[]
    for i,p in enumerate(prices):
        if pending=='buy':
            spend=min(cash,budget*pct/100,budget*.25); qty=spend/(p*1.001); cash-=spend; high=p; trades+=1
        elif pending=='sell' and qty:
            cash+=qty*p*.999; qty=0.; trades+=1
        pending=None; equity=cash+qty*p; peak=max(peak,equity); dd=max(dd,1-equity/peak); curve.append(round(equity,2))
        if i<19 or method=='cash': continue
        w=prices[i-19:i+1]; r=[b/a-1 for a,b in zip(w,w[1:])]; vol=statistics.pstdev(r); momentum=p/w[-6]-1; trend=p>statistics.mean(w); high=max(high,p)
        risk=1-(1-min(1,max(0,-momentum*10)))*(1-min(1,vol*20)) # exact two independent RY measurement union
        enter=trend and momentum>0 and (method=='trend' or vol<.015) and (method!='quantum' or risk<.2)
        exit_=not trend or p/high<.98 or (method!='trend' and momentum<0) or (method=='quantum' and risk>.35)
        if qty and (exit_ or equity<budget*.99): pending='sell'
        elif not qty and enter and equity>=budget*.99: pending='buy'
    return dict(ending_equity=round(equity,2),return_pct=round((equity/budget-1)*100,4),max_drawdown_pct=round(dd*100,4),executions=trades,equity_curve=curve)

def evaluate(train,holdout,budget,pct):
    scores={}
    for m in STRATEGIES:
        runs=[simulate(p,budget,pct,m) for p in train]
        scores[m]={'mean_return':statistics.mean(x['return_pct'] for x in runs),'worst_drawdown':max(x['max_drawdown_pct'] for x in runs),'loss_cases':sum(x['ending_equity']<budget for x in runs)}
    eligible=[m for m in STRATEGIES[1:] if scores[m]['mean_return']>0 and scores[m]['worst_drawdown']<=1 and scores[m]['loss_cases']==0]
    selected=max(eligible,key=lambda m:scores[m]['mean_return']) if eligible else 'cash'
    # Holdout never used to rank candidates. Failed holdout is reported, not retuned.
    result=simulate(holdout,budget,pct,selected)
    return dict(selected=selected,training=scores,holdout=result,cash=simulate(holdout,budget,pct,'cash'),holdout_pass=result['ending_equity']>=budget and result['max_drawdown_pct']<=1, note='Experimental simulation only; no guarantee. Next-close fills, 0.1% cost per side, maximum 25% exposure; gaps can exceed loss targets.')

def scenario(seed,kind,n=90):
    rng=random.Random(seed); p=[100.]
    for i in range(1,n):
        drift={'rise':.003,'fall':-.003,'flat':0,'crash':.001}[kind]
        shock=-.25 if kind=='crash' and i==45 else 0
        p.append(p[-1]*math.exp(drift+shock+rng.gauss(0,.012)))
    return p

def demo(budget,pct):
    train=[scenario(i,k) for i in range(8) for k in ('rise','fall','flat','crash')]
    return evaluate(train,scenario(9001,'crash'),budget,pct)