"""Functional checks for source selection and a keyless, non-generative fallback."""
import os
import tempfile
import unittest
from unittest.mock import patch
from academic_assistant import materials, course_health

class SourcePriorityTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ,{'ACADEMIC_ASSISTANT_DATA_DIR':self.tmp.name});self.env.start()
        self.course=materials.add_course('Fictional Ethics')['id']
        self.other=materials.add_course('Fictional Astronomy')['id']
    def tearDown(self):
        self.env.stop();self.tmp.cleanup()
    def add(self,title,text,kind):return materials.add_material(self.course,title,text,kind)
    def test_study_prioritizes_relevant_assignment_and_slides(self):
        self.add('A','Reflection reasoning stakeholder tradeoffs.','other')
        assignment=self.add('B','Reflection reasoning stakeholder tradeoffs.','assignment')
        slides=self.add('C','Reflection reasoning stakeholder tradeoffs.','slides')
        result=materials.retrieve(self.course,'Explain reflection reasoning')
        self.assertEqual([p['material_id'] for p in result[:2]],[assignment['id'],slides['id']])
        self.assertTrue(all(p['intent']=='study' for p in result))
    def test_deadline_sources_preserve_disagreement_without_changing_dates(self):
        self.add('Deck','Reflection due December 8 at 5 PM.','slides')
        self.add('Syllabus','Reflection due December 8 at 5 PM.','syllabus')
        news=self.add('Correction','Reflection due December 9 at 4 PM.','announcement')
        result=materials.retrieve(self.course,'When is reflection due?')
        self.assertEqual(result[0]['material_id'],news['id'])
        self.assertTrue(any('December 8' in p['text'] for p in result))
        self.assertTrue(any('December 9' in p['text'] for p in result))
        self.assertNotIn('confirmed_deadline',materials.source_search(self.course,'reflection due'))
    def test_irrelevant_high_priority_document_never_enters_results(self):
        self.add('Announcement','Welcome to campus.','announcement')
        target=self.add('Reading','Diligence analysis.','reading')
        self.assertEqual([p['material_id'] for p in materials.retrieve(self.course,'diligence')],[target['id']])
    def test_retrieval_includes_other_matching_documents_before_third_chunk(self):
        deck=self.add('Deck','\n'.join(['Reflection reasoning '+('a '*880)]*5),'slides')
        other=self.add('Instructions','Reflection reasoning expectations.','assignment')
        result=materials.retrieve(self.course,'reflection reasoning',limit=3)
        self.assertIn(other['id'],[p['material_id'] for p in result])
        self.assertLessEqual(sum(p['material_id']==deck['id'] for p in result),2)
    def test_keyless_pack_is_course_scoped_and_never_calls_model(self):
        self.add('Reflection prompt','Compare stakeholder duties in your reflection.','assignment')
        materials.add_material(self.other,'Private stars','Reflection supernova secret.','slides')
        with patch('academic_assistant.providers.generate') as model:
            result=materials.source_search(self.course,'reflection')
        model.assert_not_called();self.assertEqual(result['network_calls'],0)
        self.assertIn('Reflection prompt',result['study_pack']);self.assertNotIn('supernova',result['study_pack'])
        self.assertIn('no AI answer',result['message'])
    def test_excluded_class_and_empty_question_rejected(self):
        materials.select_semester([self.other])
        with self.assertRaises(ValueError):materials.source_search(self.course,'reflection')
        with self.assertRaises(ValueError):materials.source_search(self.other,' ')
    def test_new_categories_survive_manual_correction_and_refresh(self):
        doc=self.add('News','Reflection instructions update.','content')
        materials.recategorize(doc['id'],'announcement')
        self.assertEqual(materials.get_material(doc['id'])['kind'],'announcement')
        self.assertEqual(course_health.classify('Announcement: syllabus correction',''),'announcement')
