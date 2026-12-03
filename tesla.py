"""Tesla-inspired asymmetric signal filter, synthetic long/cash experiment only."""
import itertools, statistics
from protector import scenario
from evolution import features

def simulate(path,budget,pct,g,asymmetric=True):
    stages,strength,threshold,exposure=g
    cash=budget; qty=reserve=0.; peak=budget; dd=0.; trades=0; pending=None; flow=0.; halted=False
    for i,(p,m,t,v,c) in enumerate(path):
        if qty and (pending=='sell' or i==len(path)-1):
            cash+=qty*p*.999; qty=0.; trades+=1
            lock=int(max(0,cash-budget)*100)/100; cash-=lock; reserve+=lock
        elif pending=='buy' and i<len(path)-1 and not qty:
            spend=min(cash,budget*min(pct,exposure)/100); cash-=spend; qty=spend/(p*1.001); trades+=1
        pending=None
        equity=cash+reserve+qty*p; peak=max(peak,equity); dd=max(dd,1-equity/peak)
        halted=halted or equity<budget*.98
        if i<15 or i==len(path)-1: continue
        signal=(m+t)/2
        flow=.65*flow+.35*signal
        resistance=(1+strength*(max(0,-m)+max(0,-t)+v))**stages if asymmetric else 1
        if qty and (halted or flow< -threshold or m< -2*threshold): pending='sell'
        elif not qty and not halted and flow/resistance>threshold: pending='buy'
    return dict(net=cash+reserve-budget,drawdown=dd*100,trades=trades,reserve=reserve)

def score(paths,b,p,g,a=True):
    r=[simulate(x,b,p,g,a) for x in paths]; returns=[x['net']/b*100 for x in r]
    return dict(mean=statistics.mean(returns),drawdown=max(x['drawdown'] for x in r),wins=sum(x>0 for x in returns),losses=sum(x<0 for x in returns),trades=sum(x['trades'] for x in r),cases=len(r))

def demo(b,p):
    def paths(seed): return [features(scenario(i,k)) for i in range(seed,seed+8) for k in ('rise','fall','flat','crash')]
    train,valid,test=paths(18100),paths(18200),paths(18300)
    configs=list(itertools.product((1,3,6,10),(5,15,30),(.001,.003,.006),(10,25,40)))
    def rank(s): return s['mean']-.5*s['drawdown'] if s['trades']>=16 else -1e9
    leaders=sorted(configs,key=lambda g:rank(score(train,b,p,g)),reverse=True)[:8]
    g=max(leaders,key=lambda g:rank(score(valid,b,p,g))); v=score(valid,b,p,g); f=score(test,b,p,g); base=score(test,b,p,g,False)
    return dict(tesla=True,count=len(configs),settings=g,validation=v,final=f,baseline=base,passed=v['mean']>0 and f['mean']>0 and f['mean']>base['mean'] and f['drawdown']<=base['drawdown'] and f['trades']>=16)