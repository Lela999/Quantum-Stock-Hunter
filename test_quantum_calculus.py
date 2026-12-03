import unittest, quantum_calculus as q
class CalculusTest(unittest.TestCase):
    def test_norm_and_bounds(self):
        f=q.algebra([100+i for i in range(21)])
        self.assertAlmostEqual(f['norm'],1); self.assertTrue(0<=f['weight']<=.25)
    def test_flat(self):
        self.assertEqual(q.simulate([100]*40,5,100)['net'],0)
    def test_dispatch(self):
        import app
        r=app.dispatch(dict(action='quantum_calculus_demo',budget=5,pct=100)); self.assertEqual(r['cases'],32)