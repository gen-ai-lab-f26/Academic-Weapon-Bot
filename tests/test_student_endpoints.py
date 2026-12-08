import json
import os
import tempfile
import threading
import unittest
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from unittest.mock import patch
from academic_assistant.web import LocalServer

class StudentEndpoints(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.env=patch.dict(os.environ,{'ACADEMIC_ASSISTANT_DATA_DIR':self.tmp.name,'ANTHROPIC_API_KEY':'fictional-test-key'});self.env.start()
        self.server=LocalServer(('127.0.0.1',0));self.worker=threading.Thread(target=self.server.serve_forever,daemon=True);self.worker.start()
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.worker.join();self.env.stop();self.tmp.cleanup()
    def request(self,path,body=None,token=True):
        headers={'Content-Type':'application/json'}
        if token:headers['X-App-Token']=self.server.token
        req=Request('http://127.0.0.1:'+str(self.server.server_port)+path,data=json.dumps(body).encode() if body is not None else None,headers=headers)
        try:r=urlopen(req,timeout=3)
        except HTTPError as e:r=e
        return r.status,json.loads(r.read())
    def test_material_save_read_and_delete_and_class_validation(self):
        _,course=self.request('/api/course',{'name':'Fictional Finance'})
        status,doc=self.request('/api/material',{'course_id':course['id'],'title':'LBO notes','text':'Enterprise value equals equity value plus debt.'})
        self.assertEqual(status,200);self.assertNotIn('text',doc)
        self.assertEqual(self.request('/api/material/read',{'id':doc['id']})[1]['text'],'Enterprise value equals equity value plus debt.')
        self.assertEqual(self.request('/api/material/delete',{'id':doc['id']})[0],200)
        self.assertEqual(self.request('/api/material/read',{'id':doc['id']})[0],400)
        self.assertEqual(self.request('/api/library',token=False)[0],403)
    def test_calendar_import_is_not_an_ai_call_even_with_key(self):
        text='BEGIN:VCALENDAR\nBEGIN:VEVENT\nUID:sample\nSUMMARY:Fictional quiz due\nLOCATION:Fictional Finance\nDTSTART:20261210T170000Z\nEND:VEVENT\nEND:VCALENDAR'
        with patch('academic_assistant.calendar_feed.label_items') as labels:
            status,value=self.request('/api/calendar/import',{'ics_text':text})
        self.assertEqual(status,200);labels.assert_not_called()
        library=self.request('/api/library')[1]
        self.assertEqual(len(library['courses']),0)
        self.assertEqual(len(library['all_courses']),1)
        self.request('/api/semester',{'courses':[library['all_courses'][0]['id']]})
        self.assertEqual(self.request('/api/library')[1]['materials'][0]['origin'],'calendar')
    def test_effort_estimate_requires_consent(self):
        with patch('academic_assistant.calendar_feed.label_items') as labels:
            self.assertEqual(self.request('/api/calendar/effort',{})[0],400)
        labels.assert_not_called()
    def test_chat_without_sources_does_not_need_cloud_consent(self):
        self.request('/api/profile',{'main_uses':['Deadlines'],'semester_goals':['Stay organized'],'study_style':'A mix'})
        _,course=self.request('/api/course',{'name':'Fictional Finance'})
        status,result=self.request('/api/chat',{'course_id':course['id'],'question':'When is my assignment due?'})
        self.assertEqual(status,200);self.assertEqual(result['network_calls'],0)
        self.assertEqual(len(self.request('/api/thread',{'course_id':course['id'],'id':result['thread_id']})[1]['messages']),2)
    def test_drive_without_setup_does_not_expose_local_paths(self):
        status,value=self.request('/api/drive/sync',{})
        self.assertEqual(status,400);self.assertNotIn(self.tmp.name,json.dumps(value))

    def test_first_run_requires_goals_then_guides_sample_sources_and_persists_completion(self):
        status,value=self.request('/api/state')
        self.assertEqual(status,200)
        self.assertEqual(value['onboarding'],{'complete':False,'step':1})
        self.assertEqual(self.request('/api/onboarding',{'complete':True})[0],400)
        self.request('/api/profile',{'main_uses':['Deadlines'],'semester_goals':['Stay organized'],'study_style':'A mix'})
        self.assertFalse(self.request('/api/state')[1]['onboarding']['complete'])
        self.assertEqual(self.request('/api/onboarding',{'step':2})[0],200)
        with patch('academic_assistant.calendar_feed.label_items') as labels:
            status,value=self.request('/api/onboarding/sample-calendar',{})
        labels.assert_not_called();self.assertEqual(status,200);self.assertEqual(value['source'],'sample')
        self.assertEqual(self.request('/api/onboarding/sample-notes',{})[0],200)
        library=self.request('/api/library')[1]
        self.assertFalse(library['courses'])
        self.assertTrue(library['all_courses'])
        self.request('/api/semester',{'courses':[c['id'] for c in library['all_courses']]})
        self.assertTrue(any(d['kind']=='lecture' for d in self.request('/api/library')[1]['materials']))
        self.assertFalse(library['drive']['configured'])
        self.assertEqual(self.request('/api/onboarding',{'complete':True})[0],200)
        self.assertTrue(self.request('/api/state')[1]['onboarding']['complete'])
    def test_connection_errors_are_student_facing(self):
        status,value=self.request('/api/connect/calendar',{'link':'https://example.invalid/?token=FICTIONAL_SECRET'})
        self.assertEqual(status,400)
        self.assertNotIn('FICTIONAL_SECRET',json.dumps(value))
        self.assertNotIn('secrets.env',json.dumps(value))
        status,value=self.request('/api/connect/drive',{'folder':'https://drive.google.com/drive/folders/fictional'})
        self.assertEqual(status,400)
        self.assertIn('continue without Drive',value['error'])
        self.assertNotIn('docs/',value['error'])
    def test_chat_defaults_to_open_student_request(self):
        with patch('academic_assistant.tutor.chat',return_value={'text':'Mocked response'}) as chat:
            status,_=self.request('/api/chat',{'course_id':'fictional','question':'I have a random question about my class','consent':True})
        self.assertEqual(status,200)
        self.assertEqual(chat.call_args.args[2],'auto')


    def test_local_source_search_works_without_cloud_consent_and_requires_app_token(self):
        _,course=self.request('/api/course',{'name':'Fictional source test'})
        self.request('/api/material',{'course_id':course['id'],'title':'Reflection prompt','text':'Reflection compares stakeholder duties.','kind':'assignment'})
        self.request('/api/ai/preferences',{'enabled':False})
        with patch('academic_assistant.providers.generate') as model:
            code,result=self.request('/api/sources/search',{'course_id':course['id'],'question':'reflection'})
        self.assertEqual(code,200);model.assert_not_called()
        self.assertEqual(result['network_calls'],0);self.assertEqual(len(result['sources']),1)
        self.assertEqual(self.request('/api/sources/search',{'course_id':course['id'],'question':'reflection'},token=False)[0],403)


    def test_coach_endpoints_require_token_and_active_class(self):
        _,course=self.request('/api/course',{'name':'Fictional coaching class'})
        entry={'topic':'Net debt','note':'Check the sign when calculating equity value.','status':'needs_practice'}
        self.assertEqual(self.request('/api/learning',{'course_id':course['id'],'action':'save','entry':entry},token=False)[0],403)
        self.assertEqual(self.request('/api/learning',{'course_id':'unknown'})[0],400)
        self.assertEqual(self.request('/api/learning',{'course_id':course['id'],'action':'save','entry':entry})[0],200)
        self.assertEqual(len(self.request('/api/learning',{'course_id':course['id']})[1]['entries']),1)
        self.assertEqual(self.request('/api/source-updates',{'course_id':course['id']},token=False)[0],403)
        self.assertEqual(self.request('/api/source-updates',{'course_id':course['id']})[1]['updates'],[])
        self.assertEqual(self.request('/api/source-updates',{'course_id':'unknown'})[0],400)

    def test_notification_preview_is_local_and_sends_nothing(self):
        with patch('academic_assistant.notifications.send_email') as send,patch('academic_assistant.providers.generate') as model:
            code,result=self.request('/api/notifications/preview',{'sample':True})
        self.assertEqual(code,200);self.assertTrue(result['report']['sample']);self.assertEqual(result['report']['practice']['percent'],70)
        send.assert_not_called();model.assert_not_called()
        self.assertEqual(self.request('/api/notifications/preview',{'sample':True},token=False)[0],403)
        self.assertEqual(self.request('/api/notifications/test',{'consent':False})[0],400)

    def test_notification_optin_test_send_and_practice_scope(self):
        _,course=self.request('/api/course',{'name':'Fictional notification course'})
        self.assertEqual(self.request('/api/notifications/preferences',{'enabled':True,'email':'student@example.test'})[0],200)
        code,row=self.request('/api/notifications/practice',{'course_id':course['id'],'correct':14,'total':20,'topic':'Doppler','next_step':'Review missed questions.'})
        self.assertEqual(code,200);self.assertEqual(row['percent'],70)
        self.assertEqual(self.request('/api/notifications/practice-delete',{'course_id':'other','id':row['id']})[0],400)
        with patch('academic_assistant.notifications.send_email') as send:
            code,result=self.request('/api/notifications/test',{'consent':True})
        self.assertEqual(code,200);self.assertTrue(result['sent']);self.assertEqual(send.call_count,1)
        self.request('/api/notifications/preferences',{'enabled':False})
        with patch('academic_assistant.notifications.send_email') as send:
            self.assertFalse(self.request('/api/notifications/test',{'consent':True})[1]['sent'])
        send.assert_not_called()

    def test_hosted_routes_require_app_token_and_test_consent(self):
        self.assertEqual(self.request('/api/notifications/hosted/connect',{},token=False)[0],403)
        with patch('academic_assistant.hosted_reminders._request') as request:
            self.assertEqual(self.request('/api/notifications/hosted/test',{'consent':False})[0],400)
        request.assert_not_called()
        self.request('/api/notifications/preferences',{'enabled':True,'email':'student@example.test','delivery':'hosted'})
        with patch('academic_assistant.notifications.send_email') as send:
            self.assertEqual(self.request('/api/notifications/test',{'consent':True})[0],400)
        send.assert_not_called()


    def test_student_owned_installer_requires_app_token_and_is_not_in_state(self):
        self.assertEqual(self.request('/api/notifications/student/prepare',{},token=False)[0],403)
        code,body=self.request('/api/notifications/student/prepare',{})
        self.assertEqual(code,200);self.assertIn('setupAcademicWeapon',body['script'])
        from academic_assistant import student_reminders
        key=student_reminders._load()['key']
        self.assertNotIn(key,json.dumps(self.request('/api/state')[1]))
        self.assertNotIn(key,json.dumps(self.request('/api/notifications/status')[1]))
        self.assertEqual(self.request('/api/notifications/student/test',{'consent':False})[0],400)

if __name__=='__main__':unittest.main()
