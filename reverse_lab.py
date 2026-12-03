"""Long-only inverse signal research, not short selling or live trading."""
import universal as u
from protector import scenario

def demo(budget,pct):
    groups=[[scenario(seed+j,k) for j in range(3) for k in ('rise','fall','flat','crash')] for seed in (32100,32200,32300)]
    def evaluate(g,ids,rev,protect):
        return u.summary([u.run(p,budget,pct,ids,protect,rev) for p in g],budget)
    rows=[]
    for rev in (False,True):
        for protect in (False,True):
            for ids in [[i] for i in range(11)]+[list(range(11))]:
                name=(u.NAMES[ids[0]] if len(ids)==1 else 'All 11 signals combined')+(' reversed' if rev else ' original')+(' protected' if protect else ' unprotected')
                a,b=[evaluate(g,ids,rev,protect) for g in groups[:2]]
                rows.append(dict(name=name,ids=ids,reverse=rev,protected=protect,training=a,validation=b))
    eligible=[r for r in rows if all(r[k]['mean_return_pct']>0 and r[k]['max_drawdown_pct']<=5 for k in ('training','validation'))]
    best=max(eligible,key=lambda r:r['validation']['mean_return_pct'],default=None)
    final=evaluate(groups[2],best['ids'],best['reverse'],best['protected']) if best else evaluate(groups[2],[],False,True)
    qualified=bool(best and final['mean_return_pct']>0 and final['max_drawdown_pct']<=5)
    return dict(start=budget,ending=budget*(1+final['mean_return_pct']/100),candidate=best['name'] if best else 'Cash',decision='Qualified for further paper research' if qualified else 'Stay in cash — no independently qualified winner',final=final,qualified=qualified,candidates=rows,eligible=len(eligible),cases=12,warning='Artificial markets only. Reversal means buy when original signal is false, otherwise exit; no short selling. Costs 0.1% per side. No real orders.')