import json,os,tempfile,unittest
from unittest.mock import patch
from academic_assistant import materials,tutor
from academic_assistant.profile import save_profile
class NYUFeedbackTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.env=patch.dict(os.environ,{'ACADEMIC_ASSISTANT_DATA_DIR':self.tmp.name});self.env.start()
  save_profile(['Deadlines'],['Stay organized'],'A mix');self.course=materials.add_course('Fictional Ethics')['id'];self.other=materials.add_course('Fictional Finance')['id']
 def tearDown(self):self.env.stop();self.tmp.cleanup()
 def test_assignment_instructions_precede_support_and_never_cross_classes(self):
  guide=materials.add_material(self.course,'Leadership reflection instructions','Write a reflection connecting one leadership experience to two course concepts. Maximum 750 words.','assignment')
  materials.add_material(self.course,'Leadership reflection calendar','Due Monday.','assignment','calendar')
  materials.add_material(self.course,'Leadership lecture','Leadership experience and course concepts are discussed in this lecture.','slides')
  secret=materials.add_material(self.other,'Leadership reflection instructions','Different course: submit a finance model.','assignment')
  sources,context=materials.assignment_passages(self.course,'Leadership reflection','Help me prepare')
  self.assertEqual(sources[0]['material_id'],guide['id']);self.assertTrue(context['instructions_found'])
  self.assertNotIn(secret['id'],[p['material_id'] for p in sources]);self.assertIn('750',sources[0]['text'])
 def test_missing_directions_are_explicit_not_inferred_from_calendar(self):
  materials.add_material(self.course,'Leadership reflection','Due Monday.','assignment','calendar')
  sources,context=materials.assignment_passages(self.course,'Leadership reflection','Help me prepare')
  self.assertFalse(context['instructions_found']);self.assertTrue(sources)
 def test_general_coding_question_is_not_forced_into_an_old_quiz(self):
  thread=materials.thread(None,self.course);materials.save_turn(thread,'Quiz me about leadership',{'text':'Practice question','blocks':[]})
  response=json.dumps({'blocks':[{'text':'Use sorted(values) to return a sorted list.','basis':'general','evidence':[]}]})
  with patch.object(tutor.providers,'generate',return_value=response) as generate,patch.object(materials,'retrieve',return_value=[]) as retrieve:
   result=tutor.chat(self.course,'How do I sort a Python list?',thread_id=thread['id'],consent=True,client=object())
  self.assertEqual(retrieve.call_args_list[0].args[1],'How do I sort a Python list?')
  self.assertLessEqual(retrieve.call_count,2)
  self.assertTrue(all('leadership' not in call.args[1].lower() for call in retrieve.call_args_list))
  payload=generate.call_args.args[0];self.assertEqual(payload['mode'],'auto');self.assertEqual(len(payload['history']),2)
  self.assertIn('sorted(values)',result['text']);self.assertIn('General explanation:',result['text'])
 def test_assignment_context_is_supplied_to_model(self):
  materials.add_material(self.course,'Leadership reflection instructions','Write a reflective essay on one leadership experience.','assignment')
  response=json.dumps({'blocks':[{'text':'General suggestion: outline the experience, interpretation and next steps.','basis':'general','evidence':[]}]})
  with patch.object(tutor.providers,'generate',return_value=response) as generate:
   tutor.chat(self.course,'Help me prepare for this reflection.',assignment_title='Leadership reflection',consent=True,client=object())
  payload=generate.call_args.args[0];self.assertTrue(payload['assignment_context']['instructions_found']);self.assertEqual(payload['passages'][0]['title'],'Leadership reflection instructions')
 def test_history_is_longer_but_bounded_and_stays_in_selected_thread(self):
  thread=materials.thread(None,self.course)
  for i in range(14):materials.save_turn(thread,'Question %d'%i,{'text':'Answer '+('x'*2400),'blocks':[]})
  response=json.dumps({'blocks':[{'text':'A general answer.','basis':'general','evidence':[]}]})
  with patch.object(tutor.providers,'generate',return_value=response) as generate:
   tutor.chat(self.course,'Tell me a joke.',thread_id=thread['id'],consent=True,client=object())
  history=generate.call_args.args[0]['history'];self.assertGreater(len(history),8);self.assertLessEqual(len(history),20);self.assertLessEqual(sum(len(m['text']) for m in history),24000)
