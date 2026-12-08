import base64,hashlib,json,os,tempfile,unittest
from unittest.mock import patch,MagicMock
from urllib.request import Request
from academic_assistant import student_reminders as r,notifications as n,materials

class StudentReminderTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.env=patch.dict(os.environ,{'ACADEMIC_ASSISTANT_DATA_DIR':self.tmp.name});self.env.start()
  self.url='https://script.google.com/macros/s/'+'a'*40+'/exec'
 def tearDown(self):self.env.stop();self.tmp.cleanup()
 def prepared(self):
  result=r.prepare();row=r._load();self.assertIn(row['key'],result['script']);self.assertNotIn('__PAIRING_KEY__',result['script']);return row
 def remote(self,row,**kw):return dict(service='student-owned-google',installation=base64.urlsafe_b64encode(hashlib.sha256(row['key'].encode()).digest()).decode().rstrip('=')[:16],email='student@example.test',enabled=True,deliveries=[],**kw)
 def test_installer_has_profile_private_key_and_new_user_has_no_connection(self):
  self.assertFalse(r.status().get('connected'));row=self.prepared();self.assertEqual(os.stat(r._path()).st_mode&0o777,0o600);self.assertNotIn('key',r.status());self.assertEqual(r.prepare()['script'].count(row['key']),1)
  with tempfile.TemporaryDirectory() as other,patch.dict(os.environ,{'ACADEMIC_ASSISTANT_DATA_DIR':other}):
   self.assertFalse(r.status().get('connected'));self.assertNotEqual(self.prepared()['key'],row['key'])
 def test_connect_checks_actual_account_and_fixed_https_endpoint(self):
  row=self.prepared();n.preferences({'email':'student@example.test'})
  with patch.object(r,'_request',return_value=self.remote(row)):r.connect(self.url)
  self.assertTrue(r.status()['connected']);self.assertEqual(n.preferences()['delivery'],'student')
  for url in ['http://127.0.0.1','https://evil.example.test/exec',self.url+'?key=secret',self.url.replace('/exec','/dev')]:
   with self.assertRaises(r.StudentReminderError):r.connect(url)
  with self.assertRaisesRegex(ValueError,'Disconnect'):n.preferences({'email':'other@example.test'})
  n.preferences({'delivery':'local','email':'other@example.test'})
  with patch.object(r,'_request',return_value=self.remote(row)):
   with self.assertRaisesRegex(r.StudentReminderError,'another email'):r.connect(self.url)
 def test_google_redirect_never_forwards_key_or_body(self):
  h=r.GoogleRedirect();req=Request(self.url,data=b'private-key',headers={'Authorization':'private'})
  out=h.redirect_request(req,None,302,'',{},'https://script.googleusercontent.com/macros/echo?response=fixture')
  self.assertEqual(out.get_method(),'GET');self.assertIsNone(out.data);self.assertIsNone(out.get_header('Authorization'))
  for url in ['https://accounts.google.com/login','http://script.googleusercontent.com/x','https://script.googleusercontent.com.evil.test/x','https://user:secret@script.googleusercontent.com/x']:
   with self.assertRaises(r.StudentReminderError):h.redirect_request(req,None,302,'',{},url)
 def test_sync_is_minimal_and_never_falls_back_to_local_smtp(self):
  row=self.prepared();r._save({**row,'url':self.url,'connected':True,'email':'student@example.test'});n.preferences({'enabled':True,'delivery':'student','email':'student@example.test'})
  with patch.object(r,'_request',return_value=self.remote(row)) as call:
   r.push({'items':[]},force=True);body=call.call_args.args[1];self.assertNotIn('email',body['snapshot']);self.assertNotIn('documents',body['snapshot'])
  with patch.object(n,'send_email') as smtp:self.assertFalse(n.tick([])['sent']);smtp.assert_not_called()
  with patch.object(r,'_request',side_effect=r.StudentReminderError('offline')):
   with self.assertRaises(r.StudentReminderError):r.push({'items':[]},force=True)
  self.assertTrue(r.status()['sync_pending'])
 def test_test_requires_consent_and_failed_disconnect_retains_cancellation_route(self):
  row=self.prepared();r._save({**row,'url':self.url,'connected':True,'email':'student@example.test'});n.preferences({'enabled':True,'delivery':'student','email':'student@example.test'})
  with patch.object(r,'_request') as call:
   with self.assertRaises(r.StudentReminderError):r.test({},False)
  call.assert_not_called()
  with patch.object(r,'_request',side_effect=r.StudentReminderError('offline')):
   with self.assertRaises(r.StudentReminderError):r.disconnect()
  self.assertFalse(n.preferences()['enabled']);self.assertEqual(r._load()['key'],row['key']);self.assertTrue(r.status()['sync_pending'])
 def test_response_must_match_installation_without_returning_raw_remote_errors(self):
  row=self.prepared();row['url']=self.url;r._save(row)
  opener=MagicMock();opener.open.return_value.__enter__.return_value.read.return_value=json.dumps({'service':'student-owned-google','installation':'wrong','error':'secret value'}).encode()
  with patch.object(r,'build_opener',return_value=opener):
   with self.assertRaises(r.StudentReminderError) as error:r._request('status')
  self.assertNotIn('secret value',str(error.exception));self.assertNotIn(row['key'],str(error.exception))
