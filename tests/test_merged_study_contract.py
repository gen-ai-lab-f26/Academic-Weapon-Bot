import os,tempfile,unittest
from types import SimpleNamespace
from unittest.mock import patch,MagicMock
from academic_assistant import materials,tutor,study_coach,notifications,course_import
from academic_assistant.profile import save_profile

class MergedStudyContract(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.env=patch.dict(os.environ,{'ACADEMIC_ASSISTANT_DATA_DIR':self.tmp.name});self.env.start();self.course=materials.add_course('Fictional Finance')['id'];save_profile(['Deadlines'],['Stay organized'],'A mix')
 def tearDown(self):self.env.stop();self.tmp.cleanup()
 def test_structured_reply_preserves_learning_and_calculated_practice(self):
  question='My answers are 1B and 2C. I forgot to subtract one from the equity multiple.'
  raw={'blocks':[{'text':'Review how multiples convert into returns.','basis':'general'}],'learning_observation':{'topic':'Equity multiple','note':'Review return conversion.','status':'needs_practice','student_quote':question},'practice_result':{'items':[{'number':1,'correct':True},{'number':2,'correct':False}],'topic':'Equity return','next_step':'Recheck the missed question.','student_quote':question}}
  create=MagicMock(return_value=SimpleNamespace(content=[SimpleNamespace(type='tool_use',input=raw)],stop_reason='tool_use',model='fixture',usage=None));client=SimpleNamespace(messages=SimpleNamespace(create=create))
  result=tutor.chat(self.course,question,consent=True,client=client)
  self.assertEqual(create.call_count,1);schema=create.call_args.kwargs['tools'][0]['input_schema'];self.assertIn('learning_observation',schema['properties']);self.assertIn('practice_result',schema['properties'])
  self.assertEqual(result['practice_result']['percent'],50);self.assertTrue(study_coach.learning_record(self.course)['entries']);self.assertEqual(len(notifications.status()['preferences']),len(notifications.DEFAULTS))
 def test_new_brightspace_path_retains_classification_and_version_changes(self):
  item={'course_name':'Fictional Finance','item_type':'text','category':'assignment','title':'Fictional assignment','external_id':'fixture:assignment','text':'Submit a short memo.'}
  first=course_import.import_brightspace_item(item);item['text']='Submit a short presentation.';second=course_import.import_brightspace_item(item)
  self.assertEqual(first['id'],second['id']);doc=materials.get_material(first['id']);self.assertEqual(doc['kind'],'assignment');self.assertTrue(doc['category_override']);changes=study_coach.source_updates(self.course);self.assertEqual(len(changes),1);self.assertIn('memo',changes[0]['before']);self.assertIn('presentation',changes[0]['after'])
