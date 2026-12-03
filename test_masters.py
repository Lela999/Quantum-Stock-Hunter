import unittest, masters
class MastersTests(unittest.TestCase):
 def test_count(self): self.assertEqual(len(masters.demo(5,5)['results']),23)
 def test_repeat(self): self.assertEqual(masters.market(1),masters.market(1))
 def test_budget(self): self.assertAlmostEqual(masters.simulate(masters.market(1),5,5,0)[0],masters.simulate(masters.market(1),100,5,0)[0])
 def test_individual(self):
  for k in range(12):
   result=masters.demo(5,100,k)['results']
   self.assertEqual(len(result),1 if k==11 else 3)
   self.assertEqual({x['strategy'] for x in result},{masters.NAMES[k],masters.NAMES[11]})