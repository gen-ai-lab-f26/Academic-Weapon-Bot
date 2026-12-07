import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from academic_assistant import providers


class UsageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {'ACADEMIC_ASSISTANT_DATA_DIR': self.tmp.name}); self.env.start()

    def tearDown(self):
        self.env.stop(); self.tmp.cleanup()

    def test_haiku_cost_and_summary(self):
        u = providers._record_usage('claude', 'claude-haiku-4-5-20251001', SimpleNamespace(input_tokens=6000, output_tokens=800))
        self.assertAlmostEqual(u['cost_usd'], 0.006 + 0.004)
        providers._record_usage('claude', 'claude-haiku-4-5-20251001', SimpleNamespace(input_tokens=1000, output_tokens=200))
        s = providers.usage_summary()
        self.assertEqual(s['calls'], 2)
        self.assertAlmostEqual(s['cost_usd'], 0.012)
        self.assertEqual(s['active_days'], 1)

    def test_unknown_model_has_no_cost(self):
        u = providers._record_usage('claude', 'some-other-model', SimpleNamespace(input_tokens=10, output_tokens=10))
        self.assertIsNone(u['cost_usd'])


class ToolUseTests(unittest.TestCase):
    def test_tool_use_input_is_returned_as_json(self):
        import json
        from unittest.mock import Mock
        block = SimpleNamespace(type='tool_use', input={'blocks': [{'text': 'He said "hi"', 'basis': 'general'}]})
        msg = SimpleNamespace(content=[block], stop_reason='tool_use', model='claude-haiku-4-5', usage=None)
        client = SimpleNamespace(messages=SimpleNamespace(create=Mock(return_value=msg)))
        with patch.object(providers, 'ai_preferences', return_value={'enabled': True}):
            text = providers.generate({'q': 1}, 'sys', client=client, schema={'type': 'object'})
        self.assertEqual(json.loads(text)['blocks'][0]['text'], 'He said "hi"')
        kwargs = client.messages.create.call_args.kwargs
        self.assertEqual(kwargs['tool_choice'], {'type': 'tool', 'name': 'answer'})
