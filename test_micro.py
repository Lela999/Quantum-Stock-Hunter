import unittest, micro, app
class MicroTests(unittest.TestCase):
    def test_accounting(self):
        for x in micro.demo()['rows']:
            self.assertAlmostEqual(x['wins']-x['losses'],x['net']); self.assertAlmostEqual(x['start']+x['net'],x['ending']); self.assertEqual(x['selected'],x['ending'] if x['qualified'] else 5)
    def test_flat(self):
        self.assertFalse(micro.evaluate([100]*320)['qualified'])
    def test_invalid(self):
        with self.assertRaises(ValueError): micro.evaluate([0]*320)
    def test_high_fee(self):
        self.assertTrue(all(x['trades']==0 for x in micro.demo(fee=1)['rows']))
    def test_dispatch(self):
        self.assertEqual(len(app.dispatch(dict(action='micro_demo',budget=5,pct=100))['rows']),4)
    def test_deterministic(self):
        self.assertEqual(micro.demo(),micro.demo())
    def test_live_keys_rejected(self):
        with self.assertRaises(Exception): app.dispatch(dict(action='micro_history',budget=5,pct=100,key='AK123456789',secret='123456789',symbol='SPY'))
if __name__=='__main__': unittest.main()