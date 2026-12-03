import unittest, discovery
class DiscoveryTests(unittest.TestCase):
 def test_cash(self): self.assertEqual(discovery.simulate([100]*90,5,100,('cash',10,.01)),(0,0,0))
 def test_demo(self):
  r=discovery.demo(5,100); self.assertEqual(r['count'],54); self.assertEqual(r['test_cases'],32); self.assertEqual(len(r['leaderboard']),8)
  if not r['passed']: self.assertEqual(r['decision'],'cash')
 def test_flat(self):
  r=discovery.discover([[100]*90],[[100]*90],[[100]*90],5,100); self.assertFalse(r['passed'])