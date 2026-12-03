import unittest
import all_results
class TestAllResults(unittest.TestCase):
 def test_accounting(self):
    r=all_results.demo(5,100)
    self.assertEqual(r['wins']+r['losses']+r['flat'],736)
    self.assertEqual(r['portfolio_wins']+r['portfolio_losses']+r['portfolio_flat'],32)
    self.assertAlmostEqual(r['gross_wins']-r['gross_losses'],r['net'])
    self.assertAlmostEqual(r['average_ending'],5+r['net']/32)
    self.assertEqual(len(r['details']),23)