import json,os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from academic_assistant import hosted_reminders as h,notifications as n,materials

class HostedReminderTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.env=patch.dict(os.environ,{'ACADEMIC_ASSISTANT_DATA_DIR':self.tmp.name,'AW_REMINDER_SERVICE_URL':'https://reminders.example.test'});self.env.start()
  self.c=materials.add_course('Fictional Finance')['id'];n.preferences({'enabled':True,'email':'student@example.test','delivery':'hosted','progress':True})
 def tearDown(self):self.env.stop();self.tmp.cleanup()
 def opener(self,result,calls):
  def open_(request,timeout):
   calls.append(request)
   class Reply:
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def read(self,*args):return json.dumps(result).encode()
   return Reply()
  return open_
 def test_token_private_permissions_and_never_returned_to_browser(self):
  calls=[];h._request('enroll',{'email':'student@example.test'},opener=self.opener({'verified':False,'code_sent':True},calls))
  self.assertTrue(calls[0].get_header('Authorization').startswith('Bearer '))
  self.assertNotIn('token',h.status());self.assertEqual((Path(self.tmp.name)/'hosted_reminders.json').stat().st_mode&0o777,0o600)
 def test_payload_only_minimal_selected_course_data(self):
  materials.add_material(self.c,'Private reading','SECRET FULL DOCUMENT','lecture')
  n.record_practice(self.c,14,20,'PRIVATE TOPIC NOTE','Review debt signs.')
  item=dict(id='case',title='Case',course='Fictional Finance',due_at='2099-12-10T17:00:00Z',description='SECRET ASSIGNMENT BODY',emphasis={'category':'major'})
  s=h.snapshot({'items':[item],'synced_at':'2026-12-08T12:00:00Z'});raw=json.dumps(s)
  self.assertNotIn('SECRET',raw);self.assertNotIn('PRIVATE TOPIC',raw);self.assertNotIn('token',raw);self.assertEqual(s['practice']['correct'],14)
  n.complete(n.event_key(item),True);self.assertEqual(h.snapshot({'items':[item]})['items'],[])
  materials.select_semester([]);self.assertEqual(h.snapshot({'items':[item]})['items'],[])
 def test_off_and_local_switch_propagate_remote_cancellation(self):
  h._save({'verified':True,'enabled':True,'token':'a'*43,'url':'https://reminders.example.test'})
  n.preferences({'enabled':False})
  with patch.object(h,'_request',return_value={'enabled':False}) as req:h.push({'items':[]},force=True)
  self.assertFalse(req.call_args.args[1]['snapshot']['preferences']['enabled'])
  n.preferences({'enabled':True,'delivery':'local'})
  with patch.object(h,'_request',return_value={'enabled':False}) as req:h.push({'items':[]},force=True)
  self.assertFalse(req.call_args.args[1]['snapshot']['preferences']['enabled'])
 def test_hosted_mode_never_falls_back_to_local_smtp(self):
  with patch.object(n,'send_email') as smtp:self.assertFalse(n.tick([])['sent'])
  smtp.assert_not_called()
 def test_unsubscribe_sync_turns_local_preferences_off(self):
  h._request('status',opener=self.opener({'verified':True,'enabled':False,'unsubscribed':True},[]))
  self.assertFalse(n.preferences()['enabled'])
 def test_redirects_and_unconfigured_urls_do_not_leak_tokens(self):
  for value in ['http://example.test','https://127.0.0.1','https://localhost','https://user:pass@example.test','https://example.test/path']:
   with patch.dict(os.environ,{'AW_REMINDER_SERVICE_URL':value}):
    with self.assertRaises(h.HostedError):h.service_url()
  def blocked(*args,**kwargs):raise HTTPError('https://reminders.example.test',401,'Protected',{},None)
  with self.assertRaisesRegex(h.HostedError,'access protection'):h._request('status',opener=blocked)
  self.assertIn('access protection',h.status()['error'])
 def test_unchanged_snapshots_are_not_uploaded_repeatedly(self):
  h._save({'verified':True,'token':'a'*43,'url':'https://reminders.example.test'})
  with patch.object(h,'_request',return_value={'enabled':True}) as req:
   h.push({'items':[]});h.push({'items':[]});self.assertEqual(req.call_count,1)

 def test_bridge_packets_keep_sso_and_reject_mismatched_replies(self):
  packet=h.bridge_packet('connect')
  self.assertEqual(packet['origin'],'https://reminders.example.test')
  self.assertEqual(h.status()['transport'],'bridge')
  self.assertNotIn('token',h.status())
  with self.assertRaises(h.HostedError):h.bridge_result('wrong',{'verified':True})
  h.bridge_result(packet['id'],{'verified':True,'enabled':True})
  self.assertTrue(h.status()['verified'])
  with patch.object(h,'_request') as network:
   self.assertEqual(h.push({'items':[]},force=True)['reason'],'signed_in_browser_required')
  network.assert_not_called()
  self.assertTrue(h.status()['sync_pending'])
 def test_bridge_test_requires_consent_and_sync_success_clears_pending(self):
  with self.assertRaises(h.HostedError):h.bridge_packet('test',{'consent':False})
  packet=h.bridge_packet('connect');h.bridge_result(packet['id'],{'verified':True})
  packet=h.bridge_packet('sync',calendar={'items':[]})
  self.assertNotIn('email',packet['payload']['snapshot'])
  h.bridge_result(packet['id'],{'verified':True,'enabled':True,'scheduler_state':'scheduled'})
  self.assertFalse(h.status()['sync_pending'])
