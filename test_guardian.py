import unittest, random, math
import guardian, app
from test_lab import call,payload
class GuardianTests(unittest.TestCase):
 def test_flat(self): self.assertEqual(guardian.assess([100.]*20)['risk_score'],0)
 def test_fall(self): self.assertEqual(guardian.assess([100.]*19+[90.])['signal'],'SELL REVIEW')
 def test_endpoint(self): self.assertEqual(call(payload(action='guardian_demo'))[0],'200 OK')
 def test_random(self):
  rng=random.Random(7)
  for i in range(100):
   p=[100.]
   for j in range(39): p.append(p[-1]*math.exp(rng.gauss(0,.04)))
   r=guardian.simulate(p,5,100); self.assertTrue(0<=r['max_drawdown_pct']<=100);self.assertGreaterEqual(r['ending_equity'],0)
 def test_invalid(self):
  with self.assertRaises(ValueError): guardian.assess([0.]*20)
if __name__=='__main__': unittest.main()