import unittest
import directional
from evolution import features
class DirectionalTests(unittest.TestCase):
 def test_flat(self):
  r=directional.simulate(features([100]*90),5,100,(25,.002,.01,.015,.025)); self.assertEqual(r['net'],0); self.assertEqual(r['trades'],0)
 def test_switch(self):
  r=directional.simulate(features([100+i for i in range(45)]+[145-i*2 for i in range(45)]),100,100,(25,.002,.01,.015,.025)); self.assertGreater(r['switches'],0); self.assertGreater(r['trades'],0); self.assertGreaterEqual(r['reserve'],0)
 def test_budget(self):
  r=directional.simulate(features([100+i for i in range(90)]),123.45,100,(25,.002,.01,.015,.025)); self.assertGreater(r['net'],0)