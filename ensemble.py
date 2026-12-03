"""Independent selection and equal-capital ensemble of investor strategy variants."""
import statistics
import masters

def evaluate(paths,budget,pct,variants):
    results=[]
    for path in paths:
        # Separate sleeves; conservative drawdown upper bound is largest sleeve drawdown.
        r=[masters.simulate(path,budget/len(variants),pct,k,v) for k,v in variants]
        results.append((statistics.mean(x[0] for x in r),max(x[1] for x in r),sum(x[2] for x in r)))
    return dict(mean_return_pct=statistics.mean(x[0] for x in results),drawdown_upper_bound_pct=max(x[1] for x in results),wins=sum(x[0]>0 for x in results),cases=len(results),trades=sum(x[2] for x in results))

def demo(budget,pct):
    train=[masters.market(i) for i in range(23000,23016)]
    validation=[masters.market(i) for i in range(23100,23116)]
    final=[masters.market(i) for i in range(23200,23232)]
    baseline=[(11,False)]
    a=evaluate(train,budget,pct,baseline); b=evaluate(validation,budget,pct,baseline)
    selected=[]; details=[]
    for k in range(11):
        candidates=[]
        for v in (False,True):
            t=evaluate(train,budget,pct,[(k,v)]); s=evaluate(validation,budget,pct,[(k,v)])
            ok=all(x['mean_return_pct']>max(0,y['mean_return_pct']) and x['drawdown_upper_bound_pct']<=y['drawdown_upper_bound_pct'] for x,y in ((t,a),(s,b)))
            details.append(dict(strategy=masters.NAMES[k],tesla=v,qualified=ok,training=t,validation=s))
            if ok: candidates.append((t['mean_return_pct'],v))
        if candidates: selected.append((k,max(candidates)[1]))
    benchmark=evaluate(final,budget,pct,baseline)
    combined=evaluate(final,budget,pct,selected) if selected else None
    return dict(warning='Synthetic investor factor markets with assumed premiums; no orders. Separate equal-capital sleeves; drawdown is a conservative upper bound, not measured portfolio drawdown. Other incompatible laboratories are not combined.',selected=[masters.NAMES[k]+(' + Tesla' if v else '') for k,v in selected],combined=combined,baseline=benchmark,passed=bool(combined and combined['mean_return_pct']>max(0,benchmark['mean_return_pct']) and combined['drawdown_upper_bound_pct']<=benchmark['drawdown_upper_bound_pct']),details=details)