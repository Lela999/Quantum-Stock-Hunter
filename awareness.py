"""Read-only live account access and conservative hypothetical risk estimates."""
import math, statistics, re, json, urllib.request, urllib.error
from datetime import datetime, timezone
LIVE='https://api.alpaca.markets/v2'
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

def live_get(path,key,secret):
    if path not in ('/account','/positions'): raise ValueError('Read-only endpoint not allowed.')
    if not all(isinstance(x,str) and re.fullmatch('[A-Za-z0-9]{8,128}',x) for x in (key,secret)) or key.startswith('PK'): raise ValueError('Use separate live credentials, not paper keys.')
    req=urllib.request.Request(LIVE+path,headers={'APCA-API-KEY-ID':key,'APCA-API-SECRET-KEY':secret},method='GET')
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=10) as r: return json.loads(r.read(4_000_000))
    except (OSError,ValueError): raise ValueError('Live account read failed. Check credentials and connectivity.') from None

def number(x):
    v=float(x)
    if not math.isfinite(v): raise ValueError('Invalid financial data.')
    return v

def snapshot(key,secret):
    a=live_get('/account',key,secret); p=live_get('/positions',key,secret)
    cash=number(a['cash']); equity=number(a['equity']); pl=[number(x['unrealized_pl']) for x in p]
    return {'mode':'LIVE ACCOUNT — READ ONLY','cash':cash,'equity':equity,'unrealized_wins':sum(max(0,x) for x in pl),'unrealized_losses':sum(max(0,-x) for x in pl),'positions':len(p),'blocked':bool(a.get('trading_blocked')) or a.get('status')!='ACTIVE','note':'Open-position unrealized results only; not lifetime or realized profit. No orders sent.'}

def risk(prices,budget,pct,spread=20,slippage=10,fee=0):
    prices=[number(x) for x in prices]; budget=number(budget)
    if len(prices)<21 or min(prices)<=0 or budget<=0 or not 0<pct<=100: raise ValueError('Invalid risk inputs.')
    spread,slippage,fee=map(number,(spread,slippage,fee))
    if not 0<=spread<=1000 or not 0<=slippage<=1000 or not 0<=fee<=budget: raise ValueError('Invalid expense assumptions.')
    vol=statistics.pstdev([b/a-1 for a,b in zip(prices[-21:-1],prices[-20:])]); exposure=budget*min(.25,pct/100)*min(1,.01/max(vol,1e-9)); cost=exposure*(spread+2*slippage)/10000+2*fee
    win=max(0,exposure*.05-cost); loss=exposure*.05+cost
    return dict(mode='HYPOTHETICAL RISK — NO ORDERS',start=budget,exposure=exposure,estimated_round_trip_cost=cost,daily_volatility_pct=vol*100,simulated_wins=win,simulated_losses=loss,up_net=exposure*.05-cost,down_net=-loss,up_ending=budget+exposure*.05-cost,down_ending=budget-loss,blocked=exposure<1 or cost>=exposure*.05,note='Separate +5% and -5% price scenarios, not forecasts. Spread, slippage and fees are assumptions, not broker quotes. Losses can exceed this scenario.')