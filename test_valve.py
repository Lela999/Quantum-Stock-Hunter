import unittest
import valve
class ValveTests(unittest.TestCase):
 def test_reserve_monotonic(self):
  for b in (1,5,100000,1000000000):
   for x in valve.demo(b,100)['runs'].values():
    r=[v['reserve'] for v in x['curve']]; self.assertEqual(r,sorted(r)); self.assertAlmostEqual(x['total'],x['reserve']+x['trading_cash'],places=5)
 def test_gain_locked(self):
  x=valve.simulate([100*1.02**i for i in range(40)],100,100); self.assertGreater(x['reserve'],0); self.assertLess(x['trading_cash'],100.01)
 def test_loss_possible(self):
  x=valve.simulate([100*1.02**i for i in range(12)]+[1,1,1],100,100); self.assertLess(x['total'],100); self.assertEqual(x['reserve'],0)