"""Adaptive long/cash simulation; no shorting, leverage or broker orders."""
import itertools, statistics
from protector import scenario
from evolution import features

def simulate(path,budget,pct,g,adaptive=True):
    exposure,threshold,stop,trail,vol=g
    cash=budget; qty=reserve=high=entry=0.; peak=budget; dd=0.; pending=None; trades=switches=0; last=None; halted=False
    for i,(p,m,t,v,c) in enumerate(path):
        if qty and (pending=='sell' or i==len(path)-1):
            cash+=qty*p*.999; qty=0.; trades+=1
            lock=int(max(0,cash-budget)*100)/100; cash-=lock; reserve+=lock
        elif pending=='buy' and i<len(path)-1 and not qty:
            spend=min(cash,budget*min(pct,exposure)/100); cash-=spend; qty=spend/(p*1.001); entry=high=p; trades+=1
        pending=None
        equity=cash+reserve+qty*p; peak=max(peak,equity); dd=max(dd,1-equity/peak)
        if equity<budget*.98: halted=True
        if i<15 or i==len(path)-1: continue
        mode='protect' if halted or m< -threshold or t< -threshold or v>vol else ('grow' if m>threshold and t>0 else 'wait')
        if last is not None and mode!=last: switches+=1
        last=mode
        if qty:
            high=max(high,p)
            if halted or p<entry*(1-stop) or p<high*(1-(trail/2 if adaptive and mode=='protect' else trail)) or (adaptive and mode=='protect'): pending='sell'
        elif not halted and (mode=='grow' if adaptive else m>threshold and t>0): pending='buy'
    return dict(net=cash+reserve-budget,drawdown=dd*100,trades=trades,reserve=reserve,switches=switches)

def score(paths,b,p,g,adaptive=True):
    r=[simulate(x,b,p,g,adaptive) for x in paths]; a=[x['net']/b*100 for x in r]
    return dict(mean=statistics.mean(a),worst=min(a),drawdown=max(x['drawdown'] for x in r),wins=sum(x>1e-8 for x in a),losses=sum(x< -1e-8 for x in a),cases=len(a),trades=sum(x['trades'] for x in r),switches=sum(x['switches'] for x in r),reserve=statistics.mean(x['reserve'] for x in r))

def demo(b,p):
    def paths(seed): return [features(scenario(i,k)) for i in range(seed,seed+8) for k in ('rise','fall','flat','crash')]
    train,valid,test=paths(8100),paths(9100),paths(10100)
    configs=list(itertools.product((10,25,40),(.002,.006,.012),(.01,.02),(.015,.03),(.015,.025)))
    def rank(s): return s['mean']-.5*s['drawdown'] if s['trades']>=16 else -1e9
    leaders=sorted(configs,key=lambda g:rank(score(train,b,p,g)),reverse=True)[:8]
    g=max(leaders,key=lambda g:rank(score(valid,b,p,g))); v=score(valid,b,p,g); f=score(test,b,p,g); base=score(test,b,p,g,False)
    return dict(directional=True,count=len(configs),final=f,baseline=base,validation=v,settings=g,passed=all(s['mean']>0 and s['drawdown']<=2 and s['trades']>=16 for s in (v,f)) and f['mean']>base['mean'] and f['drawdown']<=base['drawdown'])