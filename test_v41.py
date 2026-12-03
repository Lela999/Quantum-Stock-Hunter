import unittest, micro, app
class Pruning(unittest.TestCase):
 def test_pool(self):
  self.assertEqual(micro.pool(),set())
  self.assertEqual(micro.demo()['removed'],24)
 def test_no_trade(self):
  for r in micro.demo()['rows']:
   self.assertEqual((r['wins'],r['losses'],r['trades'],r['selected']),(0,0,0,5))
 def test_history(self):
  self.assertEqual(micro.historical([100+i for i in range(320)])['trades'],0)
 def test_retired(self):
  for op in ('buy','galactic_demo','universal_demo','backtest','scan','reverse_demo'):
   with self.assertRaises(app.Problem): app.dispatch(dict(action=op,budget=5,pct=100))