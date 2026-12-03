import unittest
from quantum_forecast import forecast,simulate,demo
class QuantumForecastTests(unittest.TestCase):
    def test_probability(self):
        p,_,_=forecast([100+i for i in range(21)])
        self.assertTrue(0<=p<=1)
    def test_reserve(self):
        self.assertGreaterEqual(simulate([100*1.01**i for i in range(90)],5,100)['reserve'],0)
    def test_demo(self):
        self.assertEqual(demo(5,100)['cases'],32)