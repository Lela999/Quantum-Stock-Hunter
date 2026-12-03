import unittest
from test_lab import call,payload
import app
class CustomBudget(unittest.TestCase):
 def test_amounts(self):
  for n in (1,5.25,25,500,1000000,1000000000):
   with self.subTest(n=n): self.assertEqual(call(payload(budget=n))[0],'200 OK')
 def test_invalid(self):
  for n in (0,-1,1.001,1000000001,True,'5',None,float('nan'),float('inf')):
   with self.subTest(n=n): self.assertEqual(call(payload(budget=n))[0],'400 Bad Request')
 def test_all_engines(self):
  for op in ('demo','guardian_demo','protector_demo','discovery_demo'):
   with self.subTest(op=op): self.assertEqual(call(payload(action=op,budget=27.35,pct=50))[0],'200 OK')
 def test_allocation(self): self.assertEqual(str(app.allocation(27.35,50)),'13.67')