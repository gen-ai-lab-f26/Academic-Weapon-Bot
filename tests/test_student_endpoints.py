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
        self.assertEqual(len(library['courses']),1)
        self.assertEqual(library['materials'][0]['origin'],'calendar')
    def test_effort_estimate_requires_consent(self):
        with patch('academic_assistant.calendar_feed.label_items') as labels:
            self.assertEqual(self.request('/api/calendar/effort',{})[0],400)
        labels.assert_not_called()
    def test_chat_without_sources_does_not_need_cloud_consent(self):
        self.request('/api/profile',{'main_uses':['Deadlines'],'semester_goals':['Stay organized'],'study_style':'A mix'})
        _,course=self.request('/api/course',{'name':'Fictional Finance'})
        status,result=self.request('/api/chat',{'course_id':course['id'],'question':'Explain a supernova'})
        self.assertEqual(status,200);self.assertEqual(result['network_calls'],0)
        self.assertEqual(len(self.request('/api/thread',{'course_id':course['id'],'id':result['thread_id']})[1]['messages']),2)
    def test_drive_without_setup_does_not_expose_local_paths(self):
        status,value=self.request('/api/drive/sync',{})
        self.assertEqual(status,400);self.assertNotIn(self.tmp.name,json.dumps(value))

if __name__=='__main__':unittest.main()
