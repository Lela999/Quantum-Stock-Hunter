import unittest, math
from unittest.mock import patch
import galactic, app
class GalacticTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.rows=galactic.demo(5,100)['rows']
 def test_accounting(self):
  for r in self.rows:
   f=r['final']; self.assertAlmostEqual(f['gross_gains']-f['gross_losses'],f['net']); self.assertAlmostEqual(f['ending'],5+f['net'])
 def test_rejection(self):
  for r in self.rows:
   if not r['qualified']: self.assertEqual(r['selected_ending'],5); self.assertEqual(r['contribution'],0)
 def test_donation(self):
  self.assertEqual(galactic.donation(-5,25),0); self.assertEqual(galactic.donation(20,25),5)
 def test_invalid(self):
  for p in ([0]*240,[math.nan]*240,[100]*20):
   with self.assertRaises(ValueError): galactic.evaluate(p,5,100)
 def test_final_isolation(self):
  p=[100*1.002**i for i in range(320)]; a=galactic.evaluate(p,5,100); b=galactic.evaluate(p[:240]+[p[239]*.99**i for i in range(1,81)],5,100); self.assertEqual(a['candidate'],b['candidate']); self.assertEqual(a['eligible'],b['eligible'])
 def test_flat(self): self.assertFalse(galactic.evaluate([100]*320,5,100)['qualified'])
 def test_dispatch(self):
  with patch('app.bars',return_value=[100]*320),patch('app.api') as api:
   r=app.dispatch(dict(action='galactic_history',budget=5,pct=100,symbol='SPY',key='PK123456',secret='abcdefgh')); self.assertFalse(r['qualified']); api.assert_not_called()
 def test_stress(self):
  for r in self.rows:
   if r['qualified']: self.assertGreater(r['stressed']['net'],max(0,r['benchmark']['net']))