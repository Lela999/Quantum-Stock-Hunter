import micro
import galactic
import awareness
import knowledge
import historical
import reverse_lab
import universal
"""Paper-only WSGI application; no persistent credentials. Python 3.10+."""
import guardian
import protector
import discovery
import valve
import evolution
import loss_lab
import directional
import tesla
import quantum_forecast
import quantum_calculus
import quantum_fibonacci
import masters
import ensemble
import all_results
import ai_review
import os, json, re, math, threading, datetime as dt, statistics, urllib.request, urllib.parse, urllib.error, uuid, hashlib, time
from decimal import Decimal, ROUND_DOWN
from wsgiref.simple_server import make_server
from pathlib import Path
BASE='https://paper-api.alpaca.markets/v2'
DATA='https://data.alpaca.markets/v2'
SYMBOLS='SPY VOO VTI QQQ AAPL MSFT KO WMT JNJ PG AMZN GOOGL META NVDA COST BRK.B XOM JPM UNH DIA'.split()
LOCK=threading.Lock()
PAGE=Path(__file__).with_name('index.html').read_bytes()
class Problem(Exception): pass
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
OPENER=urllib.request.build_opener(NoRedirect())
def api(path,c,body=None,market=False):
    req=urllib.request.Request((DATA if market else BASE)+path, data=None if body is None else json.dumps(body).encode(), headers={'APCA-API-KEY-ID':c[0],'APCA-API-SECRET-KEY':c[1],'Content-Type':'application/json'})
    try:
        with OPENER.open(req,timeout=10) as r: return json.loads(r.read(4_000_000))
    except urllib.error.HTTPError as e: raise Problem('Broker HTTP '+str(e.code)+'. Check credentials, permissions or broker status.') from None
    except (OSError,ValueError): raise Problem('Broker unavailable. For orders, check broker order history before retrying.') from None

def money(x):
    v=Decimal(str(x))
    if not v.is_finite(): raise Problem('Invalid financial value.')
    return v

def allocation(budget,pct):
    if type(budget) not in (int,float) or not math.isfinite(budget) or not 1<=budget<=1_000_000_000 or money(budget)!=money(budget).quantize(Decimal('.01')):
        raise Problem('Enter a budget from $1 to $1,000,000,000, with at most two decimal places.')
    if type(pct) is not int or not 1<=pct<=100: raise Problem('Enter a whole allocation percentage from 1 to 100.')
    n=(money(budget)*pct/100).quantize(Decimal('.01'),rounding=ROUND_DOWN)
    if n<1: raise Problem('Allocation below $1; increase percentage.')
    return n

def signal(closes):
    if len(closes)<20 or any(not math.isfinite(x) or x<=0 for x in closes): return None
    avg=statistics.mean(closes[-20:]); discount=100*(avg-closes[-1])/avg
    return round(discount,4)

def bars(c,s,days=65):
    # Exclude current UTC day conservatively, even after market close.
    end=dt.datetime.now(dt.timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0)
    q=urllib.parse.urlencode({'timeframe':'1Day','start':(end-dt.timedelta(days=days)).isoformat(),'end':end.isoformat(),'feed':'iex','adjustment':'all','limit':1000})
    raw=api('/stocks/'+s+'/bars?'+q,c,market=True)
    if raw.get('next_page_token'): raise Problem('Incomplete history; pagination required.')
    return [float(b['c']) for b in raw.get('bars') or [] if dt.datetime.fromisoformat(b['t'].replace('Z','+00:00'))<end]

def scan(c):
    # Batch request avoids one network round trip per ticker.
    end=dt.datetime.now(dt.timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0)
    q=urllib.parse.urlencode({'symbols':','.join(SYMBOLS),'timeframe':'1Day','start':(end-dt.timedelta(days=65)).isoformat(),'end':end.isoformat(),'feed':'iex','adjustment':'all','limit':10000})
    raw=api('/stocks/bars?'+q,c,market=True)
    if raw.get('next_page_token'): raise Problem('Incomplete scan; no recommendation.')
    rows=[]
    for s in SYMBOLS:
        seq=[float(b['c']) for b in (raw.get('bars') or {}).get(s,[]) if dt.datetime.fromisoformat(b['t'].replace('Z','+00:00'))<end]
        d=signal(seq)
        if d is not None: rows.append({'symbol':s,'close':seq[-1],'discount_pct':d,'candidate':0<d<=8})
    return sorted(rows,key=lambda x:x['discount_pct'],reverse=True)

def backtest(prices,budget=100000,pct=5):
    # Signal at close, execution at next close, 0.1% cost each side.
    if len(prices)<22 or any(not math.isfinite(p) or p<=0 for p in prices): raise Problem('Need 22+ valid daily closes.')
    cap=float(allocation(budget,pct)); cash=float(budget); qty=0.; entry=0.; peak=cash; dd=0.; trades=0; curve=[]; pending=None
    for i,p in enumerate(prices):
        if pending=='buy':
            spend=min(cap,cash); qty=spend/(p*1.001); cash-=spend; entry=p; trades+=1
        elif pending=='sell': cash+=qty*p*.999; qty=0.; trades+=1
        pending=None
        equity=cash+qty*p; peak=max(peak,equity); dd=max(dd,1-equity/peak); curve.append(round(equity,2))
        if qty and (p/entry-1>=.05 or p/entry-1<=-.03): pending='sell'
        elif not qty and i>=19:
            d=signal(prices[i-19:i+1]); pending='buy' if d is not None and 0<d<=8 else None
    return {'ending_equity':round(curve[-1],2),'return_pct':round((curve[-1]/budget-1)*100,3),'max_drawdown_pct':round(dd*100,3),'executions':trades,'equity_curve':curve,'note':'Next-close fills, 0.1% each side; open holdings marked to market; no guarantee.'}

def demo(budget,pct):
    prices=[100.0]*20+[96,95,94,90,70,65,80,95,100,105,110,100,96,95,100,106]
    return backtest(prices,budget,pct)

def trade(c,d,amount):
    if os.getenv('ENABLE_PAPER_ORDERS')!='yes': raise Problem('Orders disabled by administrator. Demo and read-only features remain available.')
    if d.get('confirmed') is not True: raise Problem('Explicit confirmation required.')
    symbol=d.get('symbol'); action=d['action']
    if symbol not in SYMBOLS: raise Problem('Choose a listed symbol.')
    try: token=uuid.UUID(d.get('order_token','')).hex
    except (ValueError,TypeError,AttributeError): raise Problem('Invalid order token.')
    # Single worker required; broker client ID is a second duplicate barrier.
    with LOCK:
        a=api('/account',c); oid='qh2-'+hashlib.sha256((str(a['id'])+token).encode()).hexdigest()[:40]
        try:
            old=api('/orders:by_client_order_id?'+urllib.parse.urlencode({'client_order_id':oid}),c)
            return {'status':old.get('status'),'client_order_id':oid,'note':'Existing order; no resubmission.'}
        except Problem as e:
            if not str(e).startswith('Broker HTTP 404.'): raise
        if a.get('status')!='ACTIVE' or a.get('trading_blocked') or not api('/clock',c).get('is_open'): raise Problem('Trading blocked or market closed.')
        if api('/orders?status=open',c): raise Problem('Pending orders exist.')
        pos=api('/positions',c)
        body={'symbol':symbol,'side':action,'type':'market','time_in_force':'day','client_order_id':oid}
        if action=='buy':
            if pos: raise Problem('Existing positions: this version permits one holding at a time.')
            if money(a['cash'])<amount: raise Problem('Insufficient cash.')
            asset=api('/assets/'+symbol,c)
            if not asset.get('tradable') or not asset.get('fractionable'): raise Problem('Asset not eligible.')
            if not any(r['symbol']==symbol and r['candidate'] for r in scan(c)): raise Problem('Candidate no longer eligible.')
            body['notional']=str(amount)
        else:
            # Explicit symbol and quantity; no automatic liquidation of unrelated holdings.
            p=next((p for p in pos if p['symbol']==symbol and p['side']=='long'),None)
            if not p or len(pos)!=1 or money(p['cost_basis'])>money(d['budget']): raise Problem('No eligible single long position within budget.')
            if not (money(p['unrealized_plpc'])>=Decimal('.05') or money(p['unrealized_plpc'])<=Decimal('-.03')): raise Problem('Review threshold not reached.')
            body['qty']=str(money(p['qty']))
        try: o=api('/orders',c,body)
        except Problem: raise Problem('Order outcome uncertain. Check Alpaca order history; do not submit a new order until reconciled.') from None
        return {'status':o.get('status'),'client_order_id':oid,'note':'Submitted, not necessarily filled.'}

def dispatch(d):
    if not isinstance(d,dict): raise Problem('JSON object required.')
    op=d.get('action'); budget=d.get('budget'); pct=d.get('pct'); amount=allocation(budget,pct)
    if op not in {'micro_demo','micro_history','risk_demo','risk_market','live_snapshot','account','positions','sell'}: raise Problem('V41: legacy strategies removed from active use. Use the profitable-only $5 laboratory.')
    if op=='live_snapshot':
        if d.get('consent') is not True: raise Problem('Explicit live read consent required.')
        try: return awareness.snapshot(d.get('live_key'),d.get('live_secret'))
        except ValueError as e: raise Problem(str(e)) from None
    if op=='risk_demo':
        return awareness.risk([100+(-1)**i*i*.1 for i in range(30)],budget,pct,d.get('spread',20),d.get('slippage',10),d.get('fee',0))
    if op=='ai_review':
        if d.get('consent') is not True: raise Problem('Explicit external AI consent required.')
        prices=[100.0]*20+[96,95,94,90,70,65,80,95,100,105,110,100,96,95,100,106]
        summary={'original':backtest(prices,budget,pct),'guardian':guardian.simulate(prices,budget,pct)}
        try: return ai_review.review(d.get('provider'),d.get('ai_key'),summary)
        except ValueError as e: raise Problem(str(e)) from None
    if op=='micro_demo': return micro.demo(budget,pct,spread=d.get('spread',20),slippage=d.get('slippage',10),fee=d.get('fee',0))
    if op=='micro_history':
        c=(d.get('key'),d.get('secret'))
        if not all(isinstance(x,str) and re.fullmatch(r'[A-Za-z0-9]{8,128}',x) for x in c) or not c[0].startswith('PK'): raise Problem('Enter valid paper credentials.')
        if d.get('symbol') not in SYMBOLS: raise Problem('Choose a listed symbol.')
        return micro.historical(bars(c,d['symbol'],1000),budget,pct,spread=d.get('spread',20),slippage=d.get('slippage',10),fee=d.get('fee',0))
    if op=='galactic_demo': return galactic.demo(budget,pct,percent=d.get('donation',25),spread=d.get('spread',20),slippage=d.get('slippage',10),fee=d.get('fee',0))
    if op=='knowledge_demo': return knowledge.demo(budget,pct)
    if op=='protector_demo': return protector.demo(budget,pct)
    if op=='directional_demo': return directional.demo(budget,pct)
    if op=='tesla_demo': return tesla.demo(budget,pct)
    if op=='reverse_demo': return reverse_lab.demo(budget,pct)
    if op=='universal_demo': return universal.demo(budget,pct)
    if op=='quantum_fibonacci_demo': return quantum_fibonacci.demo(budget,pct)
    if op=='quantum_calculus_demo': return quantum_calculus.demo(budget,pct)
    if op=='quantum_forecast_demo': return quantum_forecast.demo(budget,pct)
    if op=='all_results_demo': return all_results.demo(budget,pct)
    if op=='ensemble_demo': return ensemble.demo(budget,pct)
    if op=='masters_demo':
        selected=d.get('strategy')
        if selected is not None and (type(selected) is not int or not 0<=selected<12): raise Problem('Invalid investor strategy.')
        return masters.demo(budget,pct,selected)
    if op=='loss_demo': return loss_lab.demo(budget,pct)
    if op=='evolution_demo': return evolution.demo(budget,pct)
    if op=='valve_demo': return valve.demo(budget,pct)
    if op=='discovery_demo': return discovery.demo(budget,pct)
    if op=='demo': return demo(budget,pct)
    if op=='guardian_demo':
        prices=[100.0]*20+[96,95,94,90,70,65,80,95,100,105,110,100,96,95,100,106]
        return {'original':backtest(prices,budget,pct),'guardian':guardian.simulate(prices,budget,pct)}
    c=(d.get('key'),d.get('secret'))
    if not all(isinstance(x,str) and re.fullmatch(r'[A-Za-z0-9]{8,128}',x) for x in c) or not c[0].startswith('PK'): raise Problem('Enter valid paper credentials (PK prefix).')
    if op=='galactic_history':
        if d.get('symbol') not in SYMBOLS: raise Problem('Choose a listed symbol.')
        return galactic.evaluate(bars(c,d['symbol'],1000),budget,pct,percent=d.get('donation',25),spread=d.get('spread',20),slippage=d.get('slippage',10),fee=d.get('fee',0))
    if op=='risk_market':
        if d.get('symbol') not in SYMBOLS: raise Problem('Choose a listed symbol.')
        return awareness.risk(bars(c,d['symbol'],65),budget,pct,d.get('spread',20),d.get('slippage',10),d.get('fee',0))
    if op=='account':
        a=api('/account',c); return {k:a.get(k) for k in ('status','cash','equity','buying_power')}
    if op=='positions': return [{k:p.get(k) for k in ('symbol','market_value','unrealized_pl','unrealized_plpc','qty')} for p in api('/positions',c)]
    if op=='scan': return scan(c)
    if op in ('guardian_review','guardian_backtest'):
        if d.get('symbol') not in SYMBOLS: raise Problem('Choose a listed symbol.')
        prices=bars(c,d['symbol'],365)
        if op=='guardian_review': return guardian.assess(prices)
        return {'original':backtest(prices,budget,pct),'guardian':guardian.simulate(prices,budget,pct)}
    if op in ('historical_v34','historical_v35','knowledge_history'):
        if d.get('symbol') not in SYMBOLS: raise Problem('Choose a listed symbol.')
        try: return (knowledge.evaluate if op=='knowledge_history' else historical.evaluate)(bars(c,d['symbol'], 1000),budget,pct)
        except ValueError as e: raise Problem(str(e)) from None
    if op=='protector_history':
        if d.get('symbol') not in SYMBOLS: raise Problem('Choose a listed symbol.')
        prices=bars(c,d['symbol'],365)
        if len(prices)<100: raise Problem('Need at least 100 daily closes.')
        split=len(prices)*2//3
        return protector.evaluate([prices[:split]],prices[split:],budget,pct)
    if op=='backtest':
        if d.get('symbol') not in SYMBOLS: raise Problem('Choose a listed symbol.')
        return backtest(bars(c,d['symbol'],365),budget,pct)
    if op=='buy': raise Problem('V38 research quarantine: new paper purchases disabled until a strategy is independently validated. Existing paper holdings can be managed at Alpaca.')
    if op=='sell': return trade(c,d,amount)
    raise Problem('Unknown action.')

def app(env,start):
    headers=[('Cache-Control','no-store'),('X-Content-Type-Options','nosniff'),('X-Frame-Options','DENY'),('Referrer-Policy','no-referrer'),('Content-Security-Policy',"default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self' https://en.wikipedia.org; img-src 'self' https://upload.wikimedia.org; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"),('Strict-Transport-Security','max-age=31536000')]
    status='200 OK'; mime='application/json'; result=None
    path=env.get('PATH_INFO'); method=env.get('REQUEST_METHOD')
    if method=='GET' and path in ('/','/ui.js','/ui.css','/voice.js','/friendly.js'):
        result=PAGE if path=='/' else Path(__file__).with_name(path[1:]).read_bytes(); mime={'/':'text/html','/ui.js':'application/javascript','/ui.css':'text/css','/voice.js':'application/javascript','/friendly.js':'application/javascript'}[path]
    elif method=='GET' and path=='/health': result=b'{"status":"ok"}'
    elif method=='POST' and path=='/action':
        try:
            if env.get('HTTP_SEC_FETCH_SITE')=='cross-site': raise Problem('Cross-site request rejected.')
            origin=env.get('HTTP_ORIGIN'); host=env.get('HTTP_HOST','')
            if origin and origin not in ('https://'+host,'http://'+host if host.startswith(('localhost:','127.0.0.1:')) else ''): raise Problem('Origin rejected.')
            if env.get('CONTENT_TYPE','').split(';')[0]!='application/json': raise Problem('JSON required.')
            n=int(env.get('CONTENT_LENGTH') or 0)
            if not 0<n<=8192: raise Problem('Invalid request size.')
            result=json.dumps({'result':dispatch(json.loads(env['wsgi.input'].read(n)))},allow_nan=False).encode()
        except Problem as e: status='400 Bad Request'; result=json.dumps({'error':str(e)}).encode()
        except (ValueError,TypeError,KeyError,ArithmeticError): status='400 Bad Request'; result=b'{"error":"Invalid request or broker data."}'
        except Exception: status='502 Bad Gateway'; result=b'{"error":"Request failed. Check broker before retrying orders."}'
    else: status='404 Not Found'; result=b'{"error":"Not found"}'
    start(status,headers+[('Content-Type',mime+'; charset=utf-8'),('Content-Length',str(len(result)))]); return [result]
if __name__=='__main__':
    import webbrowser
    with make_server('127.0.0.1',0,app) as server:
        url='http://127.0.0.1:'+str(server.server_port)
        print('Server ready. Open '+url,flush=True)
        print('Keep this window open. Press Ctrl+C to stop.',flush=True)
        threading.Timer(0.5,lambda: webbrowser.open(url)).start()
        server.serve_forever()