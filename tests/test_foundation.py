import os
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
from academic_assistant.profile import USES, GOALS, STYLES, save_profile, load_profile, load_secrets
from academic_assistant.workflow import plan_request, verify_deadline

class FoundationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {'ACADEMIC_ASSISTANT_DATA_DIR': self.temp.name})
        self.env.start()
        self.now = datetime(2026, 11, 28, tzinfo=timezone.utc)
    def tearDown(self):
        self.env.stop()
        self.temp.cleanup()
    def record(self, **changes):
        value = dict(assignment_id='fictional-exam', source_id='assignment-page',
                     source_location='fixture://course/assignment', due_at='2026-12-08T17:00:00-05:00',
                     retrieved_at='2026-11-27T12:00:00Z')
        value.update(changes)
        return value
    def test_profile_persists_and_reloads_changed_priorities(self):
        save_profile([USES[0]], [GOALS[0]], STYLES[0])
        self.assertEqual(load_profile()['main_uses'], [USES[0]])
        save_profile([USES[1]], [GOALS[1]], STYLES[1])
        self.assertEqual(plan_request('Study plan')['profile']['main_uses'], [USES[1]])
        self.assertEqual(plan_request('Study plan')['network_calls'], 0)
    def test_real_profile_cannot_be_saved_inside_repository(self):
        with patch.dict(os.environ, {'ACADEMIC_ASSISTANT_DATA_DIR': str(Path(__file__).resolve().parents[1] / 'local_data')}):
            with self.assertRaises(ValueError):
                save_profile([USES[0]], [GOALS[0]], STYLES[0])
    def test_missing_profile_requires_setup(self):
        with self.assertRaises(ValueError):
            plan_request('What is due?')
    def test_equivalent_timezone_instants_agree(self):
        result=verify_deadline([self.record(), self.record(source_id='calendar', due_at='2026-12-08T22:00:00Z')], self.now)
        self.assertEqual(result['status'], 'agreement')
        self.assertFalse(result['checked_live'])
    def test_conflicting_dates_are_not_silently_resolved(self):
        result=verify_deadline([self.record(), self.record(source_id='calendar', due_at='2026-12-07T22:00:00Z')], self.now)
        self.assertEqual(result['status'], 'conflict')
    def test_date_without_timezone_is_incomplete(self):
        self.assertEqual(verify_deadline([self.record(due_at='2026-12-08')], self.now)['status'], 'incomplete')
    def test_stale_sources_are_labeled(self):
        result=verify_deadline([self.record(retrieved_at='2026-11-01T12:00:00Z')], self.now)
        self.assertEqual(result['sources'][0]['freshness'], 'stale')
    def test_missing_sources_and_mixed_assignments(self):
        self.assertEqual(verify_deadline([], self.now)['status'], 'missing')
        with self.assertRaises(ValueError):
            verify_deadline([self.record(), self.record(assignment_id='other-exam')], self.now)
    def test_invalid_or_unreferenced_source_is_flagged(self):
        self.assertEqual(verify_deadline([self.record(source_location='')], self.now)['status'], 'incomplete')
        self.assertEqual(verify_deadline([self.record(retrieved_at='2026-12-01T12:00:00Z')], self.now)['status'], 'incomplete')

class SecretsLoaderTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {'ACADEMIC_ASSISTANT_DATA_DIR': self.temp.name}, clear=False)
        self.env.start()

    def tearDown(self):
        self.env.stop()
        os.environ.pop('TEST_SECRET_KEY', None)
        self.temp.cleanup()

    def write_secrets(self, content):
        (Path(self.temp.name) / 'secrets.env').write_text(content)

    def test_loads_key_from_file(self):
        self.write_secrets('TEST_SECRET_KEY=abc123\n')
        os.environ.pop('TEST_SECRET_KEY', None)
        load_secrets()
        self.assertEqual(os.environ.get('TEST_SECRET_KEY'), 'abc123')

    def test_does_not_overwrite_existing_env(self):
        self.write_secrets('TEST_SECRET_KEY=from_file\n')
        os.environ['TEST_SECRET_KEY'] = 'from_shell'
        load_secrets()
        self.assertEqual(os.environ['TEST_SECRET_KEY'], 'from_shell')

    def test_ignores_blank_lines_and_comments(self):
        self.write_secrets('\n# This is a comment\n\nTEST_SECRET_KEY=hello\n# another comment\n')
        os.environ.pop('TEST_SECRET_KEY', None)
        load_secrets()
        self.assertEqual(os.environ.get('TEST_SECRET_KEY'), 'hello')

    def test_missing_file_is_silent(self):
        load_secrets()  # no secrets.env written; should not raise

    def test_refuses_path_inside_git_checkout(self):
        repo_root = str(Path(__file__).resolve().parents[1])
        with patch.dict(os.environ, {'ACADEMIC_ASSISTANT_DATA_DIR': repo_root}):
            with self.assertRaises(ValueError):
                load_secrets()

    def test_ignores_malformed_lines(self):
        self.write_secrets('NOTAKEYVALUEPAIR\nTEST_SECRET_KEY=ok\n')
        os.environ.pop('TEST_SECRET_KEY', None)
        load_secrets()
        self.assertEqual(os.environ.get('TEST_SECRET_KEY'), 'ok')


if __name__ == '__main__':
    unittest.main()
