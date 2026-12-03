import unittest, protector
from test_lab import call,payload
class ProtectorTests(unittest.TestCase):
 def test_cash(self):
  for b in (5,100000):
   self.assertEqual(protector.simulate(protector.scenario(1,'crash'),b,100,'cash')['ending_equity'],b)
 def test_endpoint(self): self.assertEqual(call(payload(action='protector_demo'))[0],'200 OK')
 def test_stress(self):
  for i in range(1000):
   p=protector.scenario(i,('rise','fall','flat','crash')[i%4]); b=5 if i%2 else 100000
   for m in protector.STRATEGIES:
    r=protector.simulate(p,b,100,m); self.assertGreaterEqual(r['ending_equity'],0);self.assertTrue(0<=r['max_drawdown_pct']<=100)
 def test_gate(self):
  r=protector.demo(5,100); self.assertIn(r['selected'],protector.STRATEGIES);self.assertEqual(r['cash']['ending_equity'],5)
 def test_invalid(self):
  with self.assertRaises(ValueError): protector.simulate([0]*30,5,100,'trend')