import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlsplit,parse_qs,urlencode
from urllib.request import urlopen
from urllib.error import HTTPError
from unittest.mock import Mock,patch
from academic_assistant import materials,providers,google_connection,course_import

class PrivateBase(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.env=patch.dict(os.environ,{'ACADEMIC_ASSISTANT_DATA_DIR':self.tmp.name});self.env.start()
    def tearDown(self):self.env.stop();self.tmp.cleanup()

class SemesterTests(PrivateBase):
    def test_hidden_class_is_not_retrieved_and_stays_hidden_on_resync(self):
        current=materials.add_course('Current Finance');future=materials.add_course('Future Philosophy')
        materials.add_material(future['id'],'Future reading','Aristotle and ethics concepts')
        materials.select_semester([current['id']])
        self.assertEqual([c['id'] for c in materials.library()['courses']],[current['id']])
        self.assertFalse(materials.add_course('Future Philosophy')['active'])
        self.assertFalse(materials.add_course('New Future Course')['active'])
        with self.assertRaises(ValueError):materials.retrieve(future['id'],'Aristotle')
    def test_hidden_calendar_event_removed_from_student_view(self):
        from academic_assistant.web import student_calendar
        one=materials.add_course('Current');materials.add_course('Next semester');materials.select_semester([one['id']])
        value=student_calendar({'items':[{'id':'1','course':'Current','title':'A','due_at':'2026-12-10T10:00:00Z'},{'id':'2','course':'Next semester','title':'B','due_at':'2027-01-10T10:00:00Z'}]})
        self.assertEqual(len(value['items']),1)

class ProviderTests(PrivateBase):
    def test_provider_key_saved_privately_and_not_echoed(self):
        key='FICTIONAL_PROVIDER_KEY_123'
        result=providers.configure('openai',key,'gpt-4.1-mini')
        self.assertNotIn(key,json.dumps(result));self.assertTrue(result['openai'])
        p=Path(self.tmp.name)/'secrets.env';self.assertEqual(p.stat().st_mode&0o777,0o600)
        self.assertIn(key,p.read_text())
    def test_web_search_requires_explicit_query_consent(self):
        with self.assertRaises(providers.ProviderError):providers.web_search('Public topic',consent=False)
    def test_claude_search_does_not_send_course_context(self):
        client=SimpleNamespace(messages=SimpleNamespace(create=Mock(return_value=SimpleNamespace(content=[SimpleNamespace(type='text',text='Public answer',citations=[SimpleNamespace(url='https://example.org/article',title='Public source')])]))))
        result=providers.web_search('Public finance concept',consent=True,client=client)
        kwargs=client.messages.create.call_args.kwargs
        self.assertEqual(kwargs['messages'][0]['content'],'Public finance concept')
        self.assertNotIn('profile',kwargs['messages'][0]['content'])
        self.assertEqual(result['web_sources'][0]['url'],'https://example.org/article')
    def test_uncited_web_answer_not_presented_as_search_success(self):
        client=SimpleNamespace(messages=SimpleNamespace(create=Mock(return_value=SimpleNamespace(content=[SimpleNamespace(type='text',text='No citations',citations=[])]))))
        with self.assertRaises(providers.ProviderError):providers.web_search('Topic',consent=True,client=client)
    def test_openai_request_uses_responses_without_remote_store(self):
        with patch.object(providers,'_openai',return_value={'output':[{'content':[{'type':'output_text','text':'{"blocks":[]}'}]}]}) as send:
            result=providers.generate({'question':'Test'},'Instructions',provider='openai')
        self.assertEqual(result,'{"blocks":[]}');self.assertFalse(send.call_args.args[0]['store'])

class GoogleTests(PrivateBase):
    def client(self):return {'installed':{'client_id':'fictional.apps.googleusercontent.com','client_secret':'FICTIONAL_CLIENT_SECRET'}}
    def test_client_configuration_is_private_and_redacted(self):
        status=google_connection.configure(self.client())
        self.assertTrue(status['client_ready']);self.assertNotIn('FICTIONAL_CLIENT_SECRET',json.dumps(status))
        self.assertEqual((Path(self.tmp.name)/'google_oauth_client.json').stat().st_mode&0o777,0o600)
    def test_loopback_rejects_wrong_state_and_handles_denial_without_token(self):
        google_connection.configure(self.client());value=google_connection.begin();query=parse_qs(urlsplit(value['authorization_url']).query)
        self.assertEqual(query['code_challenge_method'],['S256']);self.assertNotIn('FICTIONAL_CLIENT_SECRET',value['authorization_url'])
        callback=query['redirect_uri'][0]
        try:
            with self.assertRaises(HTTPError):urlopen(callback+'?'+urlencode({'state':'wrong','code':'fake'}),timeout=3)
            self.assertTrue(google_connection.status()['pending'])
            with urlopen(callback+'?'+urlencode({'state':query['state'][0],'error':'access_denied'}),timeout=3) as response:self.assertEqual(response.status,200)
            self.assertFalse(google_connection.status()['pending'])
            self.assertFalse((Path(self.tmp.name)/'google_drive_token.json').exists())
        finally:google_connection._pending.update(pending=False,error=None)

class CourseImportTests(PrivateBase):
    def test_roster_only_accessible_course_offerings(self):
        value={'Items':[{'OrgUnit':{'Id':12,'Name':'Finance','Type':{'Id':3}},'Access':{'CanAccess':True}}, {'OrgUnit':{'Id':13,'Name':'Locked','Type':{'Id':3}},'Access':{'CanAccess':False}}]}
        self.assertEqual([c['id'] for c in course_import.roster(value)],['12'])
    def test_hidden_content_not_downloaded(self):
        value={'Modules':[{'IsHidden':True,'Topics':[{'TopicId':1}]},{'Topics':[{'TopicId':2},{'TopicId':3,'IsHidden':True}]}]}
        self.assertEqual([x['TopicId'] for x in course_import.topics(value)],[2])
    def test_html_text_extraction_does_not_execute_or_include_scripts(self):
        text,coverage=course_import.extract(b'<h1>Syllabus</h1><p>Practice topic</p><script>bad()</script>','.html')
        self.assertIn('Practice topic',text);self.assertNotIn('bad()',text)
    def test_readonly_content_and_assignment_import_with_partial_report(self):
        paths=[]
        def get(path,binary=False):
            paths.append(path)
            if binary:return b'Fictional course syllabus and required practice.',{'content-type':'text/plain'}
            if path.endswith('/content/toc'):return {'Modules':[{'Topics':[{'TopicId':1,'Title':'Syllabus.txt'}]}]}
            if path.endswith('/overview'):return {}
            if path.endswith('/dropbox/folders/'):return [{'Id':9,'Name':'Case exercise','Instructions':{'Text':'Reconcile the model.'},'DueDate':'2026-12-10T22:00:00Z'}]
            raise ValueError()
        report=course_import.import_course({'id':'12345','name':'Fictional Finance'},get,'1.82')
        self.assertEqual(len(report['saved']),2);self.assertFalse(report['issues']);self.assertEqual(len(report['dates']),1)
        self.assertTrue(materials.retrieve(report['course_id'],'Reconcile'))
        assets=list((Path(self.tmp.name)/'brightspace/assets').glob('*'));self.assertEqual(len(assets),1)
        self.assertEqual(assets[0].stat().st_mode&0o777,0o600)
        self.assertTrue(all('/submissions/' not in p and '/grades/' not in p for p in paths))
    def test_access_failure_is_not_a_successful_import(self):
        report=course_import.import_course({'id':'12345','name':'Fictional Finance'},Mock(side_effect=course_import.ImportError('Denied')),'1.82')
        self.assertFalse(report['saved']);self.assertEqual(len(report['issues']),3)

    def test_course_zip_import_extracts_supported_sources_and_reports_skips(self):
        import zipfile
        course=materials.add_course('Fictional Finance')['id'];buffer=io.BytesIO()
        with zipfile.ZipFile(buffer,'w') as z:
            z.writestr('week1/syllabus.txt','Fictional syllabus explains enterprise value.')
            z.writestr('image.png',b'not text')
        result=course_import.import_local_files(course,'download.zip',buffer.getvalue())
        self.assertEqual(len(result['saved']),1);self.assertEqual(len(result['issues']),1)
        self.assertTrue(materials.retrieve(course,'enterprise value'))
    def test_course_zip_path_traversal_is_rejected_before_saving(self):
        import zipfile
        course=materials.add_course('Fictional Finance')['id'];buffer=io.BytesIO()
        with zipfile.ZipFile(buffer,'w') as z:z.writestr('../outside.txt','Untrusted')
        with self.assertRaises(course_import.ImportError):course_import.import_local_files(course,'bad.zip',buffer.getvalue())
        self.assertFalse(materials.library()['materials'])

if __name__=='__main__':unittest.main()
