import unittest
from unittest.mock import patch
import app,historical,universal
class Repair(unittest.TestCase):
 def test_purchase_quarantine(self):
  with patch.object(app,'api') as api:
   with self.assertRaisesRegex(app.Problem,'quarantine'):
    app.dispatch(dict(action='buy',budget=5,pct=100,key='PK123456789',secret='secret123'))
   api.assert_not_called()
 def test_rejected_balance(self):
  r=historical.evaluate([100.]*300,5,100)
  self.assertFalse(r['qualified']);self.assertEqual(r['selected_ending'],5);self.assertEqual(r['rejected_count'],44)
 def test_protection_matching(self):
  def fake(p,b,pct,ids,protected=True,reverse=False):
   return dict(net=0 if protected else 1,drawdown=0,trades=0,reserve=0)
  with patch.object(universal,'run',side_effect=fake):
   r=universal.demo(5,100);self.assertEqual(r['selected'],[]);self.assertFalse(r['qualified'])