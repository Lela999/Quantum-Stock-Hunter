import unittest, io, json, os, uuid, concurrent.futures, time, urllib.error
from unittest.mock import patch
import app as a

def call(d,**extra):
    b=json.dumps(d).encode(); env={'PATH_INFO':'/action','REQUEST_METHOD':'POST','CONTENT_TYPE':'application/json','CONTENT_LENGTH':str(len(b)),'wsgi.input':io.BytesIO(b),'HTTP_HOST':'example.com'};env.update(extra); meta=[]
    result=b''.join(a.app(env,lambda s,h:meta.extend([s,dict(h)])));return meta[0],meta[1],json.loads(result)
def payload(**kw):
    return dict({'action':'demo','budget':5,'pct':100},**kw)
class Lab(unittest.TestCase):
    def test_security_cross_origin(self): self.assertEqual(call(payload(),HTTP_ORIGIN='https://evil.example')[0],'400 Bad Request')
    def test_security_headers(self):
        _,h,_=call(payload());self.assertEqual(h['Cache-Control'],'no-store');self.assertIn("frame-ancestors 'none'",h['Content-Security-Policy'])
    def test_security_live_key(self): self.assertEqual(call(payload(action='account',key='AK123456789',secret='secret123'))[0],'400 Bad Request')
    def test_security_no_echo(self):
        with patch.object(a,'api',side_effect=RuntimeError('secret123')): self.assertNotIn('secret123',str(call(payload(action='account',key='PK123456789',secret='secret123'))))
    def test_security_bad_json(self): self.assertEqual(call([])[0],'400 Bad Request')
    def test_security_disabled_orders(self):
        with patch.dict(os.environ,{'ENABLE_PAPER_ORDERS':'no'}),patch.object(a,'api') as api:
            self.assertEqual(call(payload(action='buy',key='PK123456789',secret='secret123'))[0],'400 Bad Request');api.assert_not_called()
    def test_five(self): self.assertEqual(a.allocation(5,100),5);self.assertEqual(call(payload())[0],'200 OK')
    def test_hundred_thousand(self): self.assertEqual(a.allocation(100000,5),5000);self.assertEqual(call(payload(budget=100000,pct=5))[0],'200 OK')
    def test_minimum(self):
        with self.assertRaises(a.Problem): a.allocation(5,5)
    def test_crash(self): self.assertGreater(a.demo(100000,5)['max_drawdown_pct'],0)
    def test_backtest_no_lookahead(self):
        p=[100.]*19+[95.,90.,80.];r=a.backtest(p,5,100);self.assertEqual(r['equity_curve'][19],5);self.assertEqual(r['executions'],1);self.assertLess(r['equity_curve'][21],5)
    def test_backtest_flat(self): self.assertEqual(a.backtest([100.]*50)['ending_equity'],100000)
    def test_failure_recovery(self):
        d=payload(action='account',key='PK123456789',secret='secret123')
        with patch.object(a,'api',side_effect=a.Problem('Broker unavailable.')): self.assertEqual(call(d)[0],'400 Bad Request')
        with patch.object(a,'api',return_value={'cash':'5'}): self.assertEqual(call(d)[2]['result']['cash'],'5')
    def test_network_timeout(self):
        with patch.object(a.OPENER,'open',side_effect=TimeoutError('secret')):
            with self.assertRaisesRegex(a.Problem,'Broker unavailable'): a.api('/account',('PKabc','secret'))
    def test_simultaneous_accounts(self):
        def broker(path,c): return {'cash':c[0][-1]}
        with patch.object(a,'api',side_effect=broker),concurrent.futures.ThreadPoolExecutor(4) as pool:
            result=list(pool.map(lambda i:call(payload(action='account',key='PK12345678'+str(i),secret='secret123'))[2]['result']['cash'],range(8)))
        self.assertEqual(result,list(map(str,range(8))))
    def test_duplicate_order(self):
        orders={}; d=payload(action='buy',key='PK123456789',secret='secret123',confirmed=True,symbol='SPY',order_token=str(uuid.uuid4()))
        def broker(path,c,body=None,market=False):
            if path=='/account':return {'id':'acct','status':'ACTIVE','cash':'100000'}
            if path.startswith('/orders:'): 
                if orders:return next(iter(orders.values()))
                raise a.Problem('Broker HTTP 404.')
            if path=='/clock':return {'is_open':True}
            if path in ('/positions','/orders?status=open'):return []
            if path.startswith('/assets/'):return {'tradable':True,'fractionable':True}
            if path=='/orders':orders[body['client_order_id']]={'status':'accepted'};return {'status':'accepted'}
            raise AssertionError(path)
        with patch.dict(os.environ,{'ENABLE_PAPER_ORDERS':'yes'}),patch.object(a,'api',side_effect=broker),patch.object(a,'scan',return_value=[{'symbol':'SPY','candidate':True}]),concurrent.futures.ThreadPoolExecutor(2) as pool:
            results=list(pool.map(lambda _:call(d),range(2)))
        self.assertEqual(len(orders),1);self.assertTrue(all(r[0]=='200 OK' for r in results))
    def test_mobile_markup(self):
        self.assertIn(b'width=device-width',a.PAGE);self.assertIn(b'type="password"',a.PAGE);self.assertIn(b'aria-live',a.PAGE)
    def test_performance(self):
        t=time.perf_counter()
        for _ in range(100):a.backtest([100.]*250)
        elapsed=time.perf_counter()-t;print('100 synthetic 250-day backtests: %.3f seconds'%elapsed);self.assertLess(elapsed,10)
if __name__=='__main__':unittest.main()