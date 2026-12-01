import unittest
from unittest.mock import patch, Mock
from tools.studio_local_ai import advise, models, request, HOST, PORT


class LocalAITests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.inventory = {'models': [{'name': 'demo:3b'}, {'name': 'demo:cloud'},
                                     {'name': 'alias:latest', 'remote_host': 'remote'}]}
        self.answer = {'done': True, 'done_reason': 'stop', 'message': {'content': 'Advisory'},
                       'prompt_eval_count': 100, 'eval_count': 20}

    def transport(self, path, payload=None, timeout=120):
        self.calls.append((path, payload, timeout))
        return self.inventory if path == '/api/tags' else self.answer

    def run_advice(self, **kwargs):
        return advise('summarize', 'demo:3b', 'Evidence', confirmed=True,
                      transport=self.transport, **kwargs)

    def test_inventory_filters_remote(self):
        self.assertEqual(models(self.transport), ['demo:3b'])

    def test_advisory_metrics_and_bounded_request(self):
        result = self.run_advice(max_output=64)
        self.assertEqual(result['authorization'], 'none')
        self.assertTrue(result['review_required'])
        self.assertEqual(result['metrics']['prompt_eval_count'], 100)
        payload = self.calls[-1][1]
        self.assertFalse(payload['stream'])
        self.assertEqual(payload['options']['num_predict'], 64)
        self.assertEqual(payload['keep_alive'], 0)
        self.assertNotIn('tools', payload)

    def test_no_consent_no_request(self):
        with self.assertRaises(ValueError):
            advise('summarize', 'demo:3b', 'Evidence', transport=self.transport)
        self.assertEqual(self.calls, [])

    def test_no_missing_or_cloud_model(self):
        for name in ('missing', 'demo:cloud', 'alias:latest'):
            with self.assertRaises(ValueError):
                advise('summarize', name, 'Evidence', True, transport=self.transport)
        self.assertTrue(all(c[0] == '/api/tags' for c in self.calls))

    def test_invalid_limits_before_network(self):
        with self.assertRaises(ValueError): self.run_advice(max_output=3000)
        with self.assertRaises(ValueError): self.run_advice(timeout=0)
        with self.assertRaises(ValueError):
            advise('summarize', 'demo:3b', 'x'*1001, True, max_chars=1000, transport=self.transport)
        self.assertEqual(self.calls, [])

    def test_reject_incomplete_or_tool_call(self):
        self.answer['done'] = False
        with self.assertRaises(ValueError): self.run_advice()
        self.answer['done'] = True
        self.answer['message']['tool_calls'] = [{'function': {'name': 'anything'}}]
        with self.assertRaises(ValueError): self.run_advice()

    def test_truncation_warning(self):
        self.answer['done_reason'] = 'length'
        self.assertTrue(self.run_advice()['possibly_truncated'])

    def test_transport_fixed_loopback_no_redirect(self):
        with patch('http.client.HTTPConnection') as factory:
            conn = factory.return_value
            response = Mock(status=302)
            conn.getresponse.return_value = response
            with self.assertRaises(ValueError): request('/api/tags', timeout=5)
            factory.assert_called_once_with(HOST, PORT, timeout=5)
            conn.close.assert_called_once()
            self.assertEqual(conn.request.call_count, 1)

    def test_transport_rejects_unknown_endpoint(self):
        with patch('http.client.HTTPConnection') as factory:
            with self.assertRaises(ValueError): request('/api/pull')
            factory.assert_not_called()
