"""Regression tests for explicit semester choice and an optional AI connection."""
import json
import os
from unittest.mock import patch,Mock
from tests.test_connections import PrivateBase
from academic_assistant import materials,course_import,providers,onboarding
from academic_assistant.profile import save_profile

class SemesterSetupTests(PrivateBase):
    def test_discovered_calendar_class_is_not_a_selected_class(self):
        keep=materials.add_course('Fictional Current Class',selected=True)
        materials.calendar_courses([{'id':'future','title':'Future exercise','course':'Fictional Future Class','due_at':'2027-02-10T12:00:00Z'}])
        self.assertEqual([c['id'] for c in materials.library()['courses']],[keep['id']])
        self.assertEqual(len(materials.library()['all_courses']),2)
    def test_import_selection_excludes_old_sample_and_calendar_classes(self):
        sample=materials.add_course('FIN-UB 103 Sample Corporate Finance',selected=True)
        extra=materials.add_course('Fictional Unselected Calendar Class',selected=True)
        materials.select_imported_courses([{'id':'123','name':'Fictional Selected Class'}])
        self.assertEqual([c['name'] for c in materials.library()['courses']],['Fictional Selected Class'])
        self.assertFalse(materials.library()['selection_review_required'])
        self.assertEqual(len(materials.library()['all_courses']),3)
        for excluded in (sample,extra):
            with self.assertRaises(ValueError):materials.thread(None,excluded['id'])
    def test_import_checkbox_selection_is_saved_before_worker(self):
        materials.add_course('Fictional Old Class',selected=True)
        with patch.object(course_import,'status',return_value={'courses':[{'id':'123','name':'Fictional Selected Class'}]}),patch.object(course_import,'_worker') as worker,patch.object(course_import._commands,'put'):
            worker.is_alive.return_value=True
            course_import.command('import',['123'])
        self.assertEqual([c['name'] for c in materials.library()['courses']],['Fictional Selected Class'])
    def test_new_drive_discovery_waits_for_selection(self):
        materials.add_course('Fictional Current Class',selected=True)
        discovered=materials.add_course('Fictional New Drive Class',discovered=True)
        self.assertFalse(discovered['active'])
        materials.select_semester([discovered['id']])
        self.assertEqual([c['id'] for c in materials.library()['courses']],[discovered['id']])
    def test_ai_off_blocks_chat_generation_and_search_without_calling_provider(self):
        providers.ai_preferences(False)
        with patch.object(providers,'_openai') as call:
            with self.assertRaises(providers.ProviderError):providers.generate({'question':'Hello'},'test',provider='openai')
            with self.assertRaises(providers.ProviderError):providers.web_search('Public query',provider='openai',consent=True)
        call.assert_not_called()
        self.assertFalse(providers.ai_preferences()['enabled'])
        providers.ai_preferences(True);self.assertTrue(providers.ai_preferences()['enabled'])
    def test_five_step_onboarding_preserves_optional_ai_choice(self):
        save_profile(['Exam preparation'],['Stay organized'],'A mix')
        providers.ai_preferences(False)
        self.assertEqual(onboarding.save(step=5)['step'],5)
        self.assertTrue(onboarding.save(complete=True)['complete'])
        self.assertFalse(providers.ai_preferences()['enabled'])
    def test_module_description_syllabus_links_import_even_without_topic(self):
        calls=[]
        def get(path,binary=False):
            calls.append(path)
            if binary:return b'Fictional syllabus and course requirements.',{'content-type':'text/plain'}
            if path.endswith('/content/toc'):return {'Modules':[{'ModuleId':77,'Title':'Course syllabus','Topics':[]}]}
            if path.endswith('/content/modules/77'):return {'Description':{'Html':'<p>Course requirements</p><a href="/content/enforced/12345-FIN/syllabus.txt">Download syllabus</a>'}}
            if path.endswith('/overview'):return {}
            if path.endswith('/dropbox/folders/'):return []
            raise AssertionError('Unexpected route')
        report=course_import.import_course({'id':'12345','name':'Fictional Finance'},get,'1.82')
        self.assertIn('/d2l/api/le/1.82/12345/content/modules/77',calls)
        self.assertEqual(len(report['saved']),2)
        self.assertEqual(report['sections']['content']['visible_topics'],0)
        self.assertFalse(report['issues'])
    def test_content_denial_is_distinct_from_assignment_import_success(self):
        def get(path,binary=False):
            if path.endswith('/dropbox/folders/'):return [{'Id':1,'Name':'Fictional exercise','Instructions':{'Text':'Build a practice model'}}]
            raise course_import.ImportError('NYU did not authorize this course API request.')
        report=course_import.import_course({'id':'12345','name':'Fictional Finance'},get,'1.82')
        self.assertEqual(report['sections']['content']['status'],'unavailable')
        self.assertEqual(report['sections']['assignments']['status'],'read')
        self.assertEqual(len(report['saved']),1)
        self.assertIn('did not authorize',report['issues'][0]['reason'])
