import queue
import unittest
from unittest.mock import Mock,patch
from academic_assistant import course_import

class BrowserSetupTests(unittest.TestCase):
    def setUp(self):
        self.state=patch.object(course_import,'_state',{'phase':'idle','message':None,'courses':[],'reports':[]});self.state.start()
    def tearDown(self):self.state.stop()
    def test_missing_package_is_actionable_without_worker_or_queued_action(self):
        actions=queue.Queue()
        with patch.object(course_import,'browser_package_available',return_value=False),patch.object(course_import,'_commands',actions),patch.object(course_import.threading,'Thread') as thread:
            result=course_import.command('open')
        thread.assert_not_called();self.assertTrue(actions.empty())
        self.assertEqual(result['phase'],'setup_required');self.assertTrue(result['browser_setup']['required'])
        self.assertIn('.venv/bin/python',result['message']);self.assertNotIn('secrets.env',result['message'])
    def test_immediate_worker_error_is_not_overwritten_by_working_state(self):
        actions=queue.Queue()
        worker=Mock();worker.start.side_effect=lambda:course_import._set(phase='setup_required',browser_setup_required=True,message='Browser setup needed')
        with patch.object(course_import,'browser_package_available',return_value=True),patch.object(course_import,'_commands',actions),patch.object(course_import,'_worker',None),patch.object(course_import.threading,'Thread',return_value=worker):
            result=course_import.command('open')
        self.assertEqual(result['phase'],'setup_required');self.assertEqual(actions.get_nowait(),('open',None))
        self.assertTrue(result['browser_setup']['required'])
    def test_parent_package_not_installed_is_detected(self):
        with patch.object(course_import.importlib.util,'find_spec',side_effect=ModuleNotFoundError):
            self.assertFalse(course_import.browser_package_available())
    def test_available_package_does_not_claim_a_live_nyu_connection(self):
        with patch.object(course_import,'browser_package_available',return_value=True):result=course_import.status()
        self.assertFalse(result['browser_setup']['required']);self.assertEqual(result['phase'],'idle')
        self.assertNotIn('connected',result)
