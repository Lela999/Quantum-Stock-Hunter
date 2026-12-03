"""All investor variants, including losing outcomes; equal-capital sleeves."""
import math
import masters

def demo(budget,pct):
    variants=[(k,v) for k in range(11) for v in (False,True)]+[(11,False)]
    sleeve=budget/len(variants)
    paths=[masters.market(i) for i in range(23200,23232)]
    rows=[]; totals=[0.0]*len(paths)
    for k,v in variants:
        changes=[sleeve*masters.simulate(p,sleeve,pct,k,v)[0]/100 for p in paths]
        for i,x in enumerate(changes): totals[i]+=x
        rows.append(dict(strategy=masters.NAMES[k],tesla=v,wins=sum(x>0 for x in changes),losses=sum(x<0 for x in changes),flat=sum(x==0 for x in changes),gross_wins=math.fsum(max(x,0) for x in changes),gross_losses=math.fsum(max(-x,0) for x in changes),net=math.fsum(changes)))
    gains=math.fsum(r['gross_wins'] for r in rows); losses=math.fsum(r['gross_losses'] for r in rows); net=math.fsum(totals)
    return dict(warning='Synthetic investor variants only, including passive comparator. No orders. Each market starts fresh with the selected budget split across 23 sleeves. Gross totals are terminal sleeve gains/losses across independent markets, not realized trade P&L or broker history. Other laboratories are not pooled.',budget=budget,variants=len(variants),markets=len(paths),wins=sum(r['wins'] for r in rows),losses=sum(r['losses'] for r in rows),flat=sum(r['flat'] for r in rows),gross_wins=gains,gross_losses=losses,net=net,average_change=net/len(paths),average_ending=budget+net/len(paths),portfolio_wins=sum(x>0 for x in totals),portfolio_losses=sum(x<0 for x in totals),portfolio_flat=sum(x==0 for x in totals),best=max(totals),worst=min(totals),details=rows)