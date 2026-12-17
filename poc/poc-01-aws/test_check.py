import unittest
from unittest.mock import Mock
from check import verify

class CheckTests(unittest.TestCase):
    def test_success(self):
        session = Mock(region_name='ap-south-1')
        session.client.return_value.get_caller_identity.return_value = {'Account':'example','Arn':'example'}
        self.assertEqual(verify(session)['status'], 'PASS')
        session.client.assert_called_once_with('sts')
    def test_failure(self):
        session = Mock()
        session.client.return_value.get_caller_identity.side_effect = RuntimeError('secret')
        self.assertEqual(verify(session), {'status':'BLOCKED','reason':'RuntimeError'})
    def test_incomplete(self):
        session = Mock()
        session.client.return_value.get_caller_identity.return_value = {}
        self.assertEqual(verify(session)['status'], 'FAIL')
