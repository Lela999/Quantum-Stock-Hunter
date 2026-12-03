"""Paired synthetic loss experiment, no broker access."""
import random
from evolution import features, score
from protector import scenario
SPACE=10**6

def genes(n):
    a=[int(x) for x in f'{n:06d}']
    # Six adjustable loss controls; remaining entry/profit settings fixed.
    return (a[0],9,a[1],a[2],a[3],a[4],5,1,1,a[5],8,1)

def demo(budget,pct):
    def paths(seed): return [features(scenario(i,k)) for i in range(seed,seed+8) for k in ('rise','fall','flat','crash')]
    train,valid,test=paths(5100),paths(6100),paths(7100)
    baseline=genes(555555)
    ids=random.Random(1501).sample(range(SPACE),512)
    def rank(s): return s['mean']-0.5*s['drawdown']-0.05*s['losses'] if s['trades']>=16 else -1e9
    leaders=sorted(((n,score(train,genes(n),budget,pct)) for n in ids),key=lambda x:rank(x[1]),reverse=True)[:12]
    n,v=max(((n,score(valid,genes(n),budget,pct)) for n,_ in leaders),key=lambda x:rank(x[1]))
    f=score(test,genes(n),budget,pct); b=score(test,baseline,budget,pct)
    passed=all(s['mean']>0 and s['trades']>=16 and s['drawdown']<=2 for s in (v,f)) and f['drawdown']<b['drawdown'] and f['losses']<=b['losses']
    return dict(loss_lab=True,space=SPACE,count=len(ids),evaluations=(len(ids)+12+2)*32,configuration=n,final=f,baseline=b,validation=v,passed=passed)