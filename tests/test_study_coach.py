import json
import os
import tempfile
import unittest
from unittest.mock import patch
from academic_assistant import materials, study_coach, tutor, providers
from academic_assistant.profile import save_profile

class CoachTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ,{'ACADEMIC_ASSISTANT_DATA_DIR':self.tmp.name});self.env.start()
        self.a=materials.add_course('Fictional Finance')['id'];self.b=materials.add_course('Fictional Physics')['id']
        save_profile(['Deadlines'],['Stay organized'],'A mix')
    def tearDown(self):self.env.stop();self.tmp.cleanup()
    def test_memory_default_correction_and_class_boundary(self):
        self.assertTrue(study_coach.learning_record(self.a)['enabled'])
        quote='I forgot to subtract one from the equity multiple.'
        item=study_coach.remember_observation(self.a,dict(topic='Equity multiple',note='Check the return conversion.',status='needs_practice',student_quote=quote),[quote])
        self.assertIsNotNone(item)
        self.assertEqual(study_coach.learning_record(self.b)['entries'],[])
        study_coach.learning_record(self.a,'save',dict(topic='Equity multiple',note='I rechecked this calculation correctly.',status='rechecked'),key=item['id'])
        self.assertIsNone(study_coach.remember_observation(self.a,dict(topic='Equity multiple',note='Wrong again',status='needs_practice',student_quote=quote),[quote]))
        self.assertEqual(study_coach.relevant_learning(self.a,'equity multiple')[0]['status'],'rechecked')
        study_coach.learning_record(self.a,'delete',key=item['id'])
        self.assertFalse(study_coach.learning_record(self.a)['entries'])
    def test_memory_requires_actual_student_quote_and_no_mastery(self):
        item=dict(topic='LBO',note='Knows everything',status='practised',student_quote='An answer the student never gave')
        self.assertIsNone(study_coach.remember_observation(self.a,item,['Please explain LBOs']))
        item.update(status='mastered',student_quote='Please explain LBOs')
        self.assertIsNone(study_coach.remember_observation(self.a,item,['Please explain LBOs']))
        materials.select_semester([self.b])
        with self.assertRaises(ValueError):study_coach.learning_record(self.a)
    def test_evidence_retry_is_bounded_and_stays_scoped(self):
        with patch.object(materials,'retrieve',return_value=[]) as search:
            sources,review=study_coach.evidence_review(self.a,'unknown',[])
        self.assertEqual(search.call_count,1);self.assertEqual(search.call_args.args[0],self.a)
        self.assertEqual(review['additional_searches'],1);self.assertTrue(review['gaps']);self.assertFalse(sources)
        with patch.object(materials,'retrieve') as search:
            _,review=study_coach.evidence_review(self.a,'known',[{'id':'x','text':'a concept'}])
        search.assert_not_called();self.assertEqual(review['additional_searches'],0)
    def test_source_versions_only_track_real_changes_and_delete(self):
        def save(text):return materials.add_material(self.a,'Case directions',text,'assignment','brightspace','fictional-case')
        first=save('Deliver a memo.\nDue December 8.');save('Deliver a memo.\nDue December 8.')
        self.assertFalse(study_coach.source_updates(self.a))
        second=save('Deliver a presentation.\nDue December 9.')
        update=study_coach.source_updates(self.a)[0]
        self.assertEqual(first['id'],second['id']);self.assertIn('memo',update['before']);self.assertIn('presentation',update['after'])
        self.assertNotEqual(update['version'],update['previous_version']);self.assertEqual(study_coach.source_updates(self.b),[])
        for i in range(8):save('Revision '+str(i))
        self.assertEqual(len(study_coach.source_updates(self.a)),5)
        materials.delete_material(first['id']);self.assertFalse(study_coach.source_updates(self.a))
    def test_plan_budget_and_no_inferred_availability(self):
        for minutes in (10,30,90,240):
            result=study_coach.study_request(dict(tool='session_plan',minutes=minutes,progress='started',focus='LBO case'))
            self.assertEqual(sum(result['suggested_minutes'].values()),minutes)
        for minutes in (None,True,9,241,'30'):
            with self.assertRaises(ValueError):study_coach.study_request(dict(tool='session_plan',minutes=minutes,progress='started',focus='LBO'))
    def test_planner_deadlines_class_scope_and_past_exclusion(self):
        materials.calendar_courses([dict(id='1',title='Future case',course='Fictional Finance',due_at='2099-12-10T17:00:00Z'),dict(id='2',title='Old case',course='Fictional Finance',due_at='2000-01-01T17:00:00Z'),dict(id='3',title='Other class',course='Fictional Physics',due_at='2099-12-11T17:00:00Z')])
        sources=study_coach.planning_deadlines(self.a)
        self.assertEqual([p['title'] for p in sources],['Future case'])
    def test_chat_passes_tools_memory_and_budget_without_extra_model_calls(self):
        study_coach.learning_record(self.a,'save',dict(topic='LBO',note='Check net debt signs.',status='needs_practice'))
        doc=materials.add_material(self.a,'LBO directions','Build an LBO model.\nRubric: explain assumptions.','assignment')
        calls=[]
        def generate(payload,system,**kwargs):
            calls.append(payload)
            return json.dumps({'blocks':[{'text':'Start with the model assumptions.','basis':'general'}]})
        with patch.object(providers,'generate',side_effect=generate):
            result=tutor.chat(self.a,'Plan LBO work',client=object(),consent=True,study_tool=dict(tool='session_plan',minutes=30,progress='started',focus='LBO'))
        self.assertEqual(len(calls),1);self.assertEqual(result['network_calls'],1)
        self.assertEqual(calls[0]['learning_record'][0]['topic'],'LBO')
        self.assertEqual(calls[0]['study_tool']['minutes'],30)
        with patch.object(providers,'generate') as generate:
            with self.assertRaises(tutor.TutorError):tutor.chat(self.a,'LBO',client=object(),consent=False)
        generate.assert_not_called()
    def test_brief_keeps_matching_assignment_directions(self):
        doc=materials.add_material(self.a,'Reflection assignment','Write a reflection on leadership.\nRubric: use a personal example.','assignment')
        calls=[]
        def generate(payload,system,**kwargs):
            calls.append(payload);p=payload['passages'][0]
            return json.dumps({'blocks':[{'text':'Use a personal example.','basis':'course','evidence':[{'source_id':p['id'],'quote':'Write a reflection on leadership.'}]}]})
        with patch.object(providers,'generate',side_effect=generate):
            result=tutor.chat(self.a,'Prepare a reflection brief',client=object(),consent=True,study_tool={'tool':'assignment_brief','title':'Reflection assignment'})
        self.assertEqual(calls[0]['passages'][0]['material_id'],doc['id'])
        self.assertTrue(calls[0]['assignment_context']['instructions_found']);self.assertEqual(result['rejected_blocks'],0)
