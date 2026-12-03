import unittest
from unittest.mock import patch
import awareness, app
class AwarenessTests(unittest.TestCase):
 def test_cost(self):
  r=awareness.risk([100]*30,5,100); self.assertAlmostEqual(r['estimated_round_trip_cost'],.005); self.assertAlmostEqual(r['down_ending'],4.9325)
 def test_volatility(self):
  self.assertLess(awareness.risk([80,120]*15,5,100)['exposure'],1)
 def test_bad_inputs(self):
  for p in ([0]*30,[float('nan')]*30):
   with self.assertRaises(ValueError): awareness.risk(p,5,100)
 def test_endpoint(self):
  with self.assertRaises(ValueError): awareness.live_get('/orders','AK123456','abcdefgh')
 def test_paper_rejected(self):
  with self.assertRaises(ValueError): awareness.live_get('/account','PK123456','abcdefgh')
 def test_snapshot(self):
  with patch('awareness.live_get',side_effect=[dict(cash='5',equity='6',status='ACTIVE'),[dict(unrealized_pl='2'),dict(unrealized_pl='-1')]]) as m:
   r=awareness.snapshot('AK123456','abcdefgh'); self.assertEqual(r['unrealized_losses'],1); self.assertEqual(r['unrealized_wins'],2); self.assertEqual([x.args[0] for x in m.call_args_list],['/account','/positions'])
 def test_consent(self):
  with patch('awareness.snapshot') as m:
   with self.assertRaises(app.Problem): app.dispatch(dict(action='live_snapshot',budget=5,pct=100))
   m.assert_not_called()
 def test_demo(self):
  self.assertEqual(app.dispatch(dict(action='risk_demo',budget=5,pct=100))['start'],5)
 def test_market(self):
  with patch('app.bars',return_value=[100]*30):
   self.assertEqual(app.dispatch(dict(action='risk_market',budget=5,pct=100,symbol='SPY',key='PK123456',secret='abcdefgh'))['start'],5)
 def test_live_cannot_buy(self):
  with patch('app.api') as m:
   with self.assertRaises(app.Problem): app.dispatch(dict(action='buy',budget=5,pct=100,key='AK123456',secret='abcdefgh'))
   m.assert_not_called()