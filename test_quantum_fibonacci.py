import unittest, quantum_fibonacci as q
class FibonacciTest(unittest.TestCase):
    def test_levels(self):
        f=q.fibonacci(list(range(100,121)))
        self.assertAlmostEqual(f['fib_levels'][3],107.64)
        self.assertAlmostEqual(f['fib_norm'],1)
        self.assertTrue(0<=f['fib_probability']<=1)
    def test_flat(self):
        self.assertEqual(q.simulate([100]*40,5,100)['net'],0)
    def test_dispatch(self):
        import app
        self.assertEqual(app.dispatch(dict(action='quantum_fibonacci_demo',budget=5,pct=100))['cases'],32)