import unittest, historical, app
from unittest.mock import patch
class History(unittest.TestCase):
 def test_flat(self):
  r=historical.evaluate([100.]*300,5,100); self.assertFalse(r['qualified']); self.assertEqual(r['final']['ending'],5)
 def test_invalid(self):
  with self.assertRaises(ValueError): historical.evaluate([0.]*300,5,100)
 def test_accounting(self):
  r=historical.run([100+i*.1 for i in range(300)],34,300,5,100,[0]); self.assertAlmostEqual(r['ending'],5+r['net']); self.assertGreaterEqual(r['fees'],0)
 def test_dispatch(self):
  with patch.object(app,'bars',return_value=[100.]*300):
   r=app.dispatch(dict(action='historical_v34',budget=5,pct=100,symbol='SPY',key='PK123456789',secret='secret123')); self.assertEqual(r['days'],300)
 def test_holdout_selection(self):
  p=[100+i*.1 for i in range(300)]; a=historical.evaluate(p,5,100); b=historical.evaluate(p[:225]+[50.]*75,5,100); self.assertEqual(a['candidate'],b['candidate'])