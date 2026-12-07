"""Source failures, provider clarity and class-specific repair regression tests."""
import json
import os
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock,patch
from tests.test_connections import PrivateBase
from academic_assistant import materials,course_import,course_health,tutor,providers
from academic_assistant.profile import save_profile

class SourceRepairTests(PrivateBase):
    def course(self):return {'id':'12345','name':'Fictional Finance'}
    def test_overview_attachment_syllabus_is_imported_outside_toc(self):
        def get(path,binary=False):
            if binary:return b'Fictional syllabus: required work and assessment schedule.',{'content-type':'text/plain','content-disposition':'attachment; filename="Finance-Syllabus.txt"'}
            if path.endswith('/overview'):return {'Description':{'Text':'Welcome to the class'},'HasAttachment':True}
            if path.endswith('/content/toc'):return {'Modules':[]}
            if path.endswith('/dropbox/folders/'):return []
            self.fail('Unexpected request')
        report=course_import.import_course(self.course(),get,'1.82')
        self.assertEqual(len(report['saved']),2)
        self.assertFalse(report['issues'])
        health=course_health.inspect(report['course_id'])
        self.assertEqual(health['counts']['syllabus'],1)
        self.assertEqual(health['counts']['lecture'],0)
    def test_generic_title_uses_module_and_filename_for_classification(self):
        course=materials.add_course('Fictional Finance')['id']
        materials.add_material(course,'Week one','Slide 1\nEnterprise value concepts',origin='brightspace',external_id='first',source_context='Lecture Slides / lecture-one.pdf')
        materials.add_material(course,'Information','Learning objectives. Grading policy. Office hours.',origin='brightspace',external_id='second')
        health=course_health.inspect(course)
        self.assertEqual(health['counts']['slides'],1);self.assertEqual(health['counts']['syllabus'],1)
        self.assertEqual(health['counts']['lecture'],0)
    def test_manual_category_correction_survives_resync_and_migration(self):
        course=materials.add_course('Fictional Finance')['id']
        doc=materials.add_material(course,'Week 1','A personal lecture transcript',origin='brightspace',external_id='same')
        materials.recategorize(doc['id'],'lecture')
        materials.add_material(course,'Week 1 slides.pptx','Slide 1\nUpdated content',origin='brightspace',external_id='same')
        self.assertEqual(materials.library()['materials'][0]['kind'],'lecture')
    def test_linked_same_course_file_is_read_but_external_and_other_course_not_fetched(self):
        paths=[]
        def get(path,binary=False):
            paths.append(path)
            if binary:return b'Fictional syllabus information.',{'content-type':'text/plain'}
            if path.endswith('/content/toc'):return {'Modules':[{'Title':'Course information','Topics':[{'TopicId':1,'Title':'Syllabus','TopicType':3,'Url':'/content/enforced/12345-FIN/syllabus.txt'},{'TopicId':2,'Title':'External syllabus','TopicType':3,'Url':'https://elsewhere.invalid/syllabus.pdf'},{'TopicId':3,'Title':'Other class syllabus','TopicType':3,'Url':'/content/enforced/99999-FIN/syllabus.pdf'}]}]}
            if path.endswith('/overview'):return {}
            if path.endswith('/dropbox/folders/'):return []
        report=course_import.import_course(self.course(),get,'1.82')
        self.assertEqual(len(report['saved']),1);self.assertEqual(len(report['issues']),2)
        self.assertIn('/content/enforced/12345-FIN/syllabus.txt',paths)
        self.assertFalse(any('elsewhere' in x or '99999' in x for x in paths))
    def test_empty_html_wrapper_imports_embedded_course_file(self):
        def get(path,binary=False):
            if binary:
                if path.endswith('/file'):return b'<iframe src="/content/enforced/12345-FIN/notes.txt"></iframe>',{'content-type':'text/html'}
                return b'Fictional document content.',{'content-type':'text/plain'}
            if path.endswith('/content/toc'):return {'Modules':[{'Topics':[{'TopicId':1,'Title':'Course page'}]}]}
            if path.endswith('/overview'):return {}
            if path.endswith('/dropbox/folders/'):return []
        report=course_import.import_course(self.course(),get,'1.82')
        self.assertEqual(len(report['saved']),1);self.assertFalse(report['issues'])
    def test_content_path_blocks_cross_course_redirect_and_encoded_traversal(self):
        self.assertEqual(course_import.content_path('/content/enforced/12345-FIN/a.pdf','12345'),'/content/enforced/12345-FIN/a.pdf')
        for path in ['https://evil.invalid/content/enforced/12345-FIN/a.pdf','//evil.invalid/a.pdf','/content/enforced/12345-FIN/%2e%2e/a.pdf','/content/enforced/12345-FIN/%252e%252e/a.pdf','/content/enforced/123456-FIN/a.pdf','/content/enforced/12345-FIN/a.pdf?redirect=x']:
            self.assertIsNone(course_import.content_path(path,'12345'))
    def test_missing_materials_help_uses_no_ai_or_network_and_does_not_claim_retry(self):
        course=materials.add_course('Fictional Finance')['id']
        with patch.object(providers,'generate') as generate:
            result=tutor.chat(course,'My syllabus is missing, can you fix the import?',consent=False)
        generate.assert_not_called();self.assertEqual(result['network_calls'],0)
        self.assertIn('not refreshed',result['text']);self.assertEqual(result['actions'][0]['type'],'repair')
    def test_repair_matches_current_class_only(self):
        one=materials.add_course('Fictional Finance')['id'];two=materials.add_course('Fictional Astronomy')['id']
        materials.add_material(two,'Astronomy syllabus','This text belongs only to astronomy.','syllabus')
        result=course_health.inspect(one)
        self.assertEqual(result['counts']['syllabus'],0);self.assertFalse(result['documents'])
    def test_overview_selection_balances_categories_instead_of_first_six_slides(self):
        course=materials.add_course('Fictional Finance')['id']
        for i in range(8):materials.add_material(course,'Slides '+str(i),'Enterprise valuation practice slide content.','slides')
        materials.add_material(course,'Syllabus','Fictional course requirements and topics.','syllabus')
        materials.add_material(course,'LBO assignment','Build a fictional acquisition model.','assignment')
        result=materials.overview_passages(course)
        self.assertIn('syllabus',{x['kind'] for x in result});self.assertIn('assignment',{x['kind'] for x in result})
        self.assertLessEqual(len(result),6)
    def test_missing_provider_is_explained_before_consent_prompt(self):
        course=materials.add_course('Fictional Finance')['id'];save_profile(['Exam preparation'],['Stay organized'],'A mix')
        with patch.object(providers,'available',return_value={'claude':False,'openai':False}):
            with self.assertRaises(tutor.TutorError) as e:tutor.chat(course,'hello',provider='openai',consent=False)
        self.assertIn('does not supply a key',str(e.exception))
    def test_provider_status_never_identifies_key_owner_or_exposes_key(self):
        key='FICTIONAL_ONLY_SECRET_12345'
        with patch.dict(os.environ,{'OPENAI_API_KEY':key}):
            info=providers.connection_status()['openai']
        self.assertTrue(info['configured']);self.assertFalse(info['ownership_verified'])
        self.assertNotIn(key,json.dumps(info));self.assertEqual(info['billing_label'],'Owner not specified')
    def test_billing_label_is_only_a_private_user_label(self):
        providers.label_connection('openai','My demo account')
        info=providers.connection_status()['openai'];self.assertEqual(info['billing_label'],'My demo account')
        self.assertFalse(info['ownership_verified'])
        self.assertEqual((Path(self.tmp.name)/'provider_labels.json').stat().st_mode&0o777,0o600)
    def test_calendar_exam_and_model_highlights_do_not_invent_weights_or_dates(self):
        from academic_assistant.web import student_calendar
        materials.add_course('Finance',selected=True)
        items=[{'id':'a','course':'Finance','title':'Final exam','due_at':'2026-12-10T17:00:00Z'},{'id':'b','course':'Finance','title':'LBO model','due_at':'2026-12-11T17:00:00Z'},{'id':'c','course':'Finance','title':'Office hours','due_at':'2026-12-12T17:00:00Z'}]
        result=student_calendar({'items':items})['items']
        self.assertEqual([i['emphasis']['category'] for i in result],['exam','major','standard'])
        self.assertEqual([i['due_at'] for i in result],[i['due_at'] for i in items])
        self.assertNotIn('weight',result[1])

class RepairEndpointTests(PrivateBase):
    def setUp(self):
        super().setUp()
        import threading
        from academic_assistant.web import LocalServer
        self.server=LocalServer(('127.0.0.1',0));self.worker=threading.Thread(target=self.server.serve_forever,daemon=True);self.worker.start()
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.worker.join();super().tearDown()
    def request(self,path,body=None):
        from urllib.request import Request,urlopen
        from urllib.error import HTTPError
        request=Request('http://127.0.0.1:'+str(self.server.server_port)+path,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json','X-App-Token':self.server.token})
        try:response=urlopen(request,timeout=3)
        except HTTPError as e:response=e
        return response.status,json.loads(response.read())
    def test_provider_configuration_returns_metadata_never_the_key(self):
        key='FICTIONAL_API_TOKEN_FOR_ENDPOINT'
        status,result=self.request('/api/provider/configure',{'provider':'openai','key':key,'billing_label':'Test demo account'})
        self.assertEqual(status,200);self.assertTrue(result['providers']['openai'])
        self.assertNotIn(key,json.dumps(result));self.assertEqual(result['connections']['openai']['billing_label'],'Test demo account')
        self.assertNotIn(key,json.dumps(self.request('/api/state')[1]))
    def test_health_category_and_repair_routes_do_not_require_model(self):
        _,course=self.request('/api/course',{'name':'Fictional Finance'})
        _,doc=self.request('/api/material',{'course_id':course['id'],'title':'Finance file','text':'Fictional course text.'})
        self.assertEqual(self.request('/api/material/category',{'id':doc['id'],'kind':'slides'})[0],200)
        status,health=self.request('/api/course/health',{'course_id':course['id']})
        self.assertEqual(status,200);self.assertEqual(health['counts']['slides'],1)
        with patch.object(providers,'generate') as call:
            status,result=self.request('/api/chat',{'course_id':course['id'],'question':'My syllabus is missing; fix materials','consent':False})
        call.assert_not_called();self.assertEqual(status,200);self.assertEqual(result['network_calls'],0)
    def test_retry_without_prior_report_gives_setup_action(self):
        _,course=self.request('/api/course',{'name':'Fictional Finance'})
        status,result=self.request('/api/import/action',{'action':'retry','courses':course['id']})
        self.assertEqual(status,400);self.assertIn('show your classes',result['error'])
