import unittest, knowledge, app
from unittest.mock import patch
class Knowledge(unittest.TestCase):
 def test_flat(self):
  r=knowledge.evaluate([100.]*300,5,100); self.assertFalse(r['qualified']); self.assertEqual(r['selected_ending'],5); self.assertEqual(r['configurations'],46)
 def test_holdout(self):
  p=[100+i*.1 for i in range(300)]; a=knowledge.evaluate(p,5,100); b=knowledge.evaluate(p[:225]+[50.]*75,5,100); self.assertEqual(a['candidate'],b['candidate'])
 def test_invalid(self):
  with self.assertRaises(ValueError): knowledge.evaluate([0.]*300,5,100)
 def test_dispatch(self):
  with patch.object(app,'bars',return_value=[100.]*300):
   r=app.dispatch(dict(action='knowledge_history',budget=5,pct=100,symbol='SPY',key='PK123456789',secret='secret123')); self.assertFalse(r['qualified'])