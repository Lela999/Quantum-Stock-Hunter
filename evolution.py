"""Nature-inspired bounded genetic search; synthetic research only."""
import random, statistics, math
from protector import scenario

def features(prices):
    return [(p, p/prices[max(0,i-5)]-1, p/statistics.mean(prices[max(0,i-15):i+1])-1, statistics.pstdev([prices[j]/prices[j-1]-1 for j in range(max(1,i-9),i+1)]) if i else 0, p/max(prices[max(0,i-10):i+1])-1) for i,p in enumerate(prices)]

def simulate(path,g,budget,pct):
    cash=budget; reserve=qty=high=0.; peak=budget; dd=0.; pending=0; trades=0; entry=0.; halted=False; curve=[]
    for i,(p,m,t,v,c) in enumerate(path):
        if pending==1:
            spend=min(cash,budget*min(pct,5+2*g[0])/100); cash-=spend; qty=spend/(p*1.001); high=entry=p; trades+=1
        if qty and (pending==-1 or i==len(path)-1):
            cash+=qty*p*.999; qty=0; trades+=1
            lock=math.floor(max(0,cash-budget)*(g[1]+1)/10*100)/100; cash-=lock; reserve+=lock
        pending=0; equity=cash+reserve+qty*p; peak=max(peak,equity); dd=max(dd,1-equity/peak); curve.append(reserve)
        if equity<budget*(1-(g[2]+1)*.002): halted=True
        if i<15 or i==len(path)-1: continue
        high=max(high,p)
        if qty:
            if halted or p<high*(1-(g[3]+1)*.004) or m<-(g[4]+1)*.002 or t<-(g[5]+1)*.002 or p>entry*(1+(g[6]+1)*.008): pending=-1
        elif not halted and m>(g[7]+1)*.002 and t>(g[8]+1)*.001 and v<.005+g[9]*.003 and c>-(g[10]+1)*.005 and m> .002+g[11]*.001: pending=1
    return dict(net=cash+reserve-budget,reserve=reserve,drawdown=dd*100,trades=trades,curve=curve)

def score(paths,g,b,p):
    r=[simulate(x,g,b,p) for x in paths]; returns=[x['net']/b*100 for x in r]
    return dict(mean=statistics.mean(returns),worst=min(returns),losses=sum(x< -1e-8 for x in returns),wins=sum(x>1e-8 for x in returns),cases=len(r),drawdown=max(x['drawdown'] for x in r),trades=sum(x['trades'] for x in r),reserve=statistics.mean(x['reserve'] for x in r))

def demo(budget,pct):
    rng=random.Random(1401)
    def paths(seed): return [features(scenario(i,k)) for i in range(seed,seed+8) for k in ('rise','fall','flat','crash')]
    train,valid,test=paths(1400),paths(2400),paths(3400)
    cache={}; pop=[tuple(rng.randrange(10) for _ in range(12)) for _ in range(40)]
    def rank(s): return s['mean']-.5*s['drawdown']-.1*s['losses']
    for generation in range(12):
        for g in pop:
            if g not in cache: cache[g]=score(train,g,budget,pct)
        elite=sorted(pop,key=lambda g:rank(cache[g]),reverse=True)[:8]
        pop=list(elite)
        while len(pop)<40:
            a,b=rng.choices(elite,k=2); child=tuple(rng.randrange(10) if rng.random()<.2 else rng.choice((x,y)) for x,y in zip(a,b)); pop.append(child)
    leaders=sorted(cache,key=lambda g:rank(cache[g]),reverse=True)[:8]
    validation=[(g,score(valid,g,budget,pct)) for g in leaders]
    g,v=max(validation,key=lambda x:rank(x[1])); final=score(test,g,budget,pct)
    passed=all(s['mean']>0 and s['losses']==0 and s['drawdown']<=1 and s['trades']>0 for s in (v,final))
    return dict(evolution=True,space=10**12,count=len(cache),evaluations=(len(cache)+9)*32,genes=g,validation=v,final=final,passed=passed,decision='practice candidate' if passed else 'cash',budget=budget)