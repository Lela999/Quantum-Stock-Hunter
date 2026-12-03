import unittest
from unittest.mock import patch
from test_lab import call,payload
import ai_review
class V5(unittest.TestCase):
 def test_consent(self):
  with patch('ai_review.review') as r:
   self.assertEqual(call(payload(action='ai_review'))[0],'400 Bad Request');r.assert_not_called()
 def test_isolation(self):
  with patch('ai_review.review',return_value={'review':'mock'}) as r:
   self.assertEqual(call(payload(action='ai_review',consent=True,provider='openai',ai_key='testkey123',key='BROKERSECRET'))[0],'200 OK');self.assertNotIn('BROKERSECRET',str(r.call_args))
 def test_provider(self):
  with self.assertRaises(ValueError): ai_review.review('invalid','testkey123',{})
 def test_failure(self):
  with patch('urllib.request.build_opener',side_effect=RuntimeError('testkey123')):
   with self.assertRaisesRegex(ValueError,'AI review failed'): ai_review.review('openai','testkey123',{})