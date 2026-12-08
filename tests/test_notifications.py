import os,tempfile,unittest,json
from datetime import datetime,timezone,timedelta
from unittest.mock import patch,MagicMock
from academic_assistant import notifications as n,materials,tutor,providers
from academic_assistant.profile import save_profile

class NotificationsTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.env=patch.dict(os.environ,{'ACADEMIC_ASSISTANT_DATA_DIR':self.tmp.name,'AW_SMTP_HOST':'smtp.example.test','AW_EMAIL_FROM':'sender@example.test','AW_SMTP_SECURITY':'ssl','AW_APP_URL':''});self.env.start()
  self.course=materials.add_course('Fictional Finance')['id'];self.other=materials.add_course('Fictional Physics')['id'];self.now=datetime(2026,12,8,15,tzinfo=timezone.utc)
  self.item=dict(id='case1',title='LBO case',course='Fictional Finance',due_at='2026-12-09T23:00:00-05:00',emphasis={'category':'major'})
 def tearDown(self):self.env.stop();self.tmp.cleanup()
 def enable(self,**kwargs):return n.preferences(dict(enabled=True,email='student@example.test',**kwargs))
 def test_preferences_off_by_default_and_validate(self):
  self.assertFalse(n.preferences()['enabled'])
  for value in ({'enabled':True},{'email':'x@example.test\r\nBcc: y@example.test'},{'email':'a@example.test,b@example.test'},{'timezone':'../etc/passwd'},{'time':'25:00'},{'major_days':True},{'enabled':'true'}):
   with self.assertRaises(ValueError):n.preferences(value)
  self.assertFalse(n.preferences()['enabled'])
 def test_timezone_unknown_time_and_course_selection(self):
  self.enable(timezone='America/Los_Angeles')
  all_day=dict(self.item,id='all',title='Reflection',all_day=True,due_at='2026-12-09T00:00:00Z')
  report=n.build_report([self.item,all_day],now=self.now)
  self.assertEqual(report['items'][1]['time'],'Time not provided')
  timed=next(i for i in report['items'] if i['title']=='LBO case');self.assertEqual(timed['time'],'8:00 PM')
  materials.select_semester([self.other]);self.assertTrue(n.build_report([self.item],now=self.now)['empty'])
 def test_done_suppresses_reminders_and_can_undo(self):
  self.enable();key=n.event_key(self.item);n.complete(key,True)
  self.assertTrue(n.build_report([self.item],now=self.now)['empty'])
  n.complete(key,False);self.assertFalse(n.build_report([self.item],now=self.now)['empty'])
 def test_conflict_stale_and_escaping(self):
  self.enable();item=dict(self.item,title='<script>bad</script>',deadline_conflict=True)
  report=n.build_report([item],synced_at='2026-12-01T00:00:00Z',now=self.now)
  self.assertIn('CHECK DATE',report['subject']);self.assertIn('over 24h old',report['freshness'])
  html=n.render_email(report);self.assertNotIn('<script>',html);self.assertIn('&lt;script&gt;',html)
  self.assertNotIn('http://127.0.0.1',html);self.assertNotIn('<img',html);self.assertIn('Saved dates disagree',html)
 def test_frequency_categories_and_empty_suppression(self):
  self.enable(exams=False,assignments=False,changes=False)
  with patch.object(n,'send_email') as smtp:self.assertFalse(n.tick([self.item],now=self.now)['sent'])
  smtp.assert_not_called()
  self.enable(frequency='weekly',assignments=True,exams=True);self.assertEqual(n.tick([self.item],now=self.now)['reason'],'weekly_sunday')
  report=n.build_report([self.item,dict(self.item,id='case2',title='Second case'),dict(self.item,id='case3',title='Third case')],now=self.now)
  plain=n.plain_email(report);self.assertIn('+1 more',plain);self.assertNotIn('Third case',plain)
  self.enable(time='16:00');self.assertEqual(n.tick([self.item],now=self.now)['reason'],'not_time')
 def test_duplicate_tick_and_disabled_no_network(self):
  self.enable()
  with patch.object(n,'send_email') as smtp:
   self.assertTrue(n.tick([self.item],now=self.now)['sent']);self.assertFalse(n.tick([self.item],now=self.now)['sent'])
   self.assertEqual(smtp.call_count,1)
   n.preferences({'enabled':False});self.assertFalse(n.tick([self.item],now=self.now)['sent']);self.assertEqual(smtp.call_count,1)
 def test_important_only_deduplicates_practice_and_milestones(self):
  self.enable(frequency='important',progress=True)
  with patch('academic_assistant.materials.stamp',return_value=self.now.isoformat()):n.record_practice(self.course,14,20,'Debt signs','Redo missed questions.')
  with patch.object(n,'send_email') as smtp:
   self.assertTrue(n.tick([self.item],now=self.now)['sent']);self.assertFalse(n.tick([self.item],now=self.now+timedelta(minutes=1))['sent'])
   # Same practice result alone must not trigger a new email the following day.
   self.assertFalse(n.tick([],now=self.now+timedelta(days=1))['sent']);self.assertEqual(smtp.call_count,1)
 def test_failed_delivery_not_silently_retried(self):
  self.enable()
  with patch.object(n,'send_email',side_effect=ValueError('Delivery uncertain')) as smtp:
   with self.assertRaises(ValueError):n.tick([self.item],now=self.now)
   self.assertFalse(n.tick([self.item],now=self.now)['sent']);self.assertEqual(smtp.call_count,1)
   self.assertEqual(n.status()['last_error'],'Delivery uncertain')
 def test_practice_opt_in_and_counts_and_delete(self):
  self.enable(progress=False)
  with patch('academic_assistant.materials.stamp',return_value=self.now.isoformat()):row=n.record_practice(self.course,14,20,'Doppler','Try five questions.')
  self.assertIsNone(n.build_report([],now=self.now)['practice'])
  n.preferences({'progress':True});self.assertEqual(n.build_report([],now=self.now)['practice']['percent'],70)
  with self.assertRaises(ValueError):n.record_practice(self.course,21,20,'Topic','Next')
  with self.assertRaises(ValueError):n.delete_practice(self.other,row['id'])
  n.delete_practice(self.course,row['id']);self.assertTrue(n.build_report([],now=self.now)['empty'])
 def test_model_score_requires_attempt_quote_and_computes_score(self):
  question='My answers are 1B, 2C, 3A, 4D.'
  result=dict(items=[dict(number=i+1,correct=i<3) for i in range(4)],student_quote=question,topic='LBO',next_step='Recheck question 4.')
  row=n.record_ai_practice(self.course,result,question);self.assertEqual(row['percent'],75);self.assertEqual(row['kind'],'AI_assessed')
  self.assertIsNone(n.record_ai_practice(self.course,result,'Generate a practice exam'))
 def test_source_change_without_exposing_document_body(self):
  self.enable()
  with patch('academic_assistant.materials.stamp',return_value=self.now.isoformat()):
   materials.add_material(self.course,'Case instructions','SECRET BODY V1','assignment','brightspace','case')
   materials.add_material(self.course,'Case instructions','SECRET BODY V2','assignment','brightspace','case')
  report=n.build_report([],now=self.now);self.assertEqual(len(report['changes']),1)
  self.assertNotIn('SECRET BODY',n.render_email(report));self.assertIn('Case instructions',n.render_email(report))
 def test_smtp_tls_multipart_and_no_cleartext(self):
  self.enable();report=n.sample_report()
  with patch.object(n.smtplib,'SMTP_SSL') as smtp:
   smtp.return_value.__enter__.return_value.send_message.return_value={}
   n.send_email(report,'student@example.test')
   message=smtp.return_value.__enter__.return_value.send_message.call_args.args[0]
   self.assertEqual(message['To'],'student@example.test');self.assertTrue(message.is_multipart())
   self.assertEqual(message.get_body(preferencelist=('html',)).get_content_type(),'text/html')
  with patch.dict(os.environ,{'AW_SMTP_SECURITY':'none'}),patch.object(n.smtplib,'SMTP') as smtp:
   with self.assertRaises(ValueError):n.send_email(report,'student@example.test')
   smtp.assert_not_called()
 def test_chat_records_scored_attempt_from_mock_model(self):
  save_profile(['Exam preparation'],['Improve grades'],'A mix')
  question='My answers are 1B, 2C, 3A, 4D.'
  output=dict(blocks=[dict(text='Practice feedback: review question 4.',basis='general')],practice_result=dict(items=[dict(number=i+1,correct=i<3) for i in range(4)],student_quote=question,topic='LBO',next_step='Review question 4.'))
  with patch.object(providers,'generate',return_value=json.dumps(output)):
   response=tutor.chat(self.course,question,consent=True,client=object())
  self.assertEqual(response['practice_result']['percent'],75)
