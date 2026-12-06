import json
import os
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from academic_assistant.profile import USES, GOALS, STYLES
from academic_assistant.web import LocalServer

class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ, {'ACADEMIC_ASSISTANT_DATA_DIR': self.temp.name})
        self.env.start()
        self.server=LocalServer(('127.0.0.1',0))
        self.thread=threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.address=f'http://127.0.0.1:{self.server.server_port}'
    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.env.stop()
        self.temp.cleanup()
    def request(self, path, value=None, token=True, origin=None, host=None):
        headers={'Content-Type':'application/json'}
        if token: headers['X-App-Token']=self.server.token
        if origin: headers['Origin']=origin
        if host: headers['Host']=host
        req=Request(self.address+path, data=None if value is None else json.dumps(value).encode(), headers=headers)
        try:
            response=urlopen(req,timeout=3)
        except HTTPError as error:
            response=error
        return response.status, response.read(), response.headers
    def test_profile_saved_across_server_requests(self):
        value=dict(main_uses=[USES[0]],semester_goals=[GOALS[0]],study_style=STYLES[0])
        self.assertEqual(self.request('/api/profile',value)[0],200)
        status,raw,_=self.request('/api/state')
        self.assertEqual(status,200)
        self.assertEqual(json.loads(raw)['profile']['main_uses'],[USES[0]])
        value['main_uses']=[USES[1]]
        self.request('/api/profile',value)
        status,raw,_=self.request('/api/plan',{'question':'Prepare for my exam'})
        self.assertEqual(status,200)
        plan=json.loads(raw)
        self.assertEqual(plan['profile']['main_uses'],[USES[1]])
        self.assertEqual(plan['network_calls'],0)
    def test_api_requires_token_and_rejects_other_origin(self):
        self.assertEqual(self.request('/api/state',token=False)[0],403)
        self.assertEqual(self.request('/api/state',origin='https://example.test')[0],403)
        self.assertEqual(self.request('/',host='example.test')[0],403)
    def test_invalid_profile_does_not_overwrite(self):
        value=dict(main_uses=[USES[0]],semester_goals=[GOALS[0]],study_style=STYLES[0])
        self.request('/api/profile',value)
        self.assertEqual(self.request('/api/profile',{'main_uses':[]})[0],400)
        _,raw,_=self.request('/api/state')
        self.assertEqual(json.loads(raw)['profile']['main_uses'],[USES[0]])
    def test_demo_uses_real_checker_and_labels_fictional_data(self):
        for case, expected in [('conflict','conflict'),('agreement','agreement'),('missing','missing')]:
            status,raw,_=self.request('/api/deadline-demo',{'case':case})
            value=json.loads(raw)
            self.assertEqual(status,200)
            self.assertEqual(value['status'],expected)
            self.assertTrue(value['fictional'])
            self.assertFalse(value['checked_live'])
    def test_conflict_keeps_traceable_passages_without_selecting_a_deadline(self):
        status,raw,_=self.request('/api/deadline-demo',{'case':'conflict'})
        result=json.loads(raw)
        self.assertEqual(status,200)
        self.assertEqual(result['status'],'conflict')
        self.assertNotIn('due_at',result)  # No overall winner presented as verified.
        syllabus,assignment=result['sources']
        self.assertEqual(syllabus['source_location'],'fictional://syllabus#page=3')
        self.assertIn('Page 3',syllabus['locator'])
        self.assertIn('December 8',syllabus['excerpt'])
        self.assertIn('December 9',assignment['excerpt'])
        self.assertNotEqual(syllabus['due_at'],assignment['due_at'])
        self.assertTrue(all(source['source_location'].startswith('fictional://') for source in result['sources']))

    def test_no_profile_does_not_generate_a_plan(self):
        self.assertEqual(self.request('/api/plan',{'question':'What is due?'})[0],400)
    def test_static_paths_do_not_expose_private_files(self):
        self.assertEqual(self.request('/profile.json')[0],404)
        self.assertEqual(self.request('/../profile.py')[0],404)
        status,raw,headers=self.request('/')
        self.assertEqual(status,200)
        self.assertIn(self.server.token.encode(),raw)
        self.assertEqual(headers['Cache-Control'],'no-store')
        self.assertIn("frame-ancestors 'none'",headers['Content-Security-Policy'])
    def test_course_summary_reads_only_safe_local_snapshots(self):
        course=Path(self.temp.name)/'brightspace/courses/123456'
        course.mkdir(parents=True)
        (course/'homepage.json').write_text(json.dumps({'page_title':'Fictional course','retrieved_at':'2026-12-01T12:00:00Z','coverage':'course_homepage_only','text':'private sample content'}))
        _,raw,_=self.request('/api/state')
        value=json.loads(raw)
        self.assertEqual(value['courses'][0]['title'],'Fictional course')
        self.assertNotIn('private sample content',raw.decode())
    def test_oversized_question_rejected(self):
        self.assertEqual(self.request('/api/plan',{'question':'x'*2001})[0],400)

if __name__=='__main__': unittest.main()
