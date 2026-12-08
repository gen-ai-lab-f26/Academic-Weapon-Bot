import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch, Mock
from academic_assistant import materials, tutor, drive_sync
from academic_assistant.profile import save_profile

class StudyTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ,{'ACADEMIC_ASSISTANT_DATA_DIR':self.tmp.name});self.env.start()
        self.course=materials.add_course('Fictional Finance')['id']
        self.other=materials.add_course('Fictional Astronomy')['id']
        save_profile(['Deadlines'],['Stay organized'],'A mix')
        self.doc=materials.add_material(self.course,'LBO lecture','Enterprise value equals equity value plus net debt.\nThe LBO model uses debt to finance an acquisition.')
        materials.add_material(self.other,'Stars','Secret astronomy material about supernovae.')
    def tearDown(self):self.env.stop();self.tmp.cleanup()
    def client(self):
        def respond(**kwargs):
            payload=json.loads(kwargs['messages'][0]['content']);source=payload['passages'][0]
            return SimpleNamespace(content=[SimpleNamespace(text=json.dumps({'blocks':[{'text':'Practice: explain enterprise value.','evidence':[{'source_id':source['id'],'quote':source['text'].splitlines()[0]}]}]}))])
        return SimpleNamespace(messages=SimpleNamespace(create=Mock(side_effect=respond)))
    def test_library_summary_does_not_include_document_text(self):
        summary=materials.library()
        self.assertNotIn('text',summary['materials'][0])
        self.assertEqual(materials.get_material(self.doc['id'])['text'],self.doc['text'])
        self.assertEqual(os.stat(Path(self.tmp.name)/'study_workspace.json').st_mode & 0o777,0o600)
    def test_retrieval_never_falls_back_to_another_class(self):
        self.assertFalse(materials.retrieve(self.course,'supernovae'))
        self.assertTrue(materials.retrieve(self.other,'supernovae'))
        self.assertTrue(all(x['material_id']==self.doc['id'] for x in materials.retrieve(self.course,'LBO')))

    def test_grading_matches_grade(self):
        materials.add_material(self.course,'Attendance','Attendance and lateness will materially affect grades.')
        table=materials.add_material(self.course,'Syllabus grading','Grading\nEngagement 20%\nFinal Exam 20%')
        ids=[p['material_id'] for p in materials.retrieve(self.course,'How is my grade calculated?')]
        self.assertIn(table['id'],ids)

    def test_hyphenated_heading_matches(self):
        for i in range(3):
            materials.add_material(self.course,'Fees %d'%i,'Management fee during the investment period is charged on committed capital.')
        post=materials.add_material(self.course,'Fund Fees deck','Fund Fees: Post-Investment Period\nFees step down to 0.5-1.0% on invested capital.')
        ids=[p['material_id'] for p in materials.retrieve(self.course,'What happens to management fees after the investment period ends?')][:3]
        self.assertIn(post['id'],ids)

    def test_assignment_mode_pulls_instructions_and_linked_lecture(self):
        materials.add_material(self.course,'Assignment: Revenue Model','Build a SaaS revenue model with cohort churn and ARR bridge.',kind='assignment',lock_kind=True)
        deck=materials.add_material(self.course,'SaaS revenue lecture','Cohort churn drives the ARR bridge in a SaaS revenue model.',kind='slides')
        materials.add_material(self.course,'Unrelated','Distressed debt and loan-to-own strategies.')
        client=self.client()
        tutor.chat(self.course,'Prep me for the Revenue Model assignment',mode='assignment',consent=True,client=client)
        payload=json.loads(client.messages.create.call_args.kwargs['messages'][0]['content'])
        ids={p['material_id'] for p in payload['passages']}
        self.assertIn(deck['id'],ids)
        self.assertEqual(payload['mode'],'assignment')

    def test_guide_mode_is_accepted(self):
        client=self.client()
        result=tutor.chat(self.course,'Make me a study guide for the final',mode='guide',consent=True,client=client)
        self.assertTrue(result['blocks'])

    def test_rare_terms_outrank_common_words(self):
        for i in range(4):
            materials.add_material(self.course,'Lecture %d'%i,'In this lecture the main firm topics are covered before class.')
        dd=materials.add_material(self.course,'Due Diligence deck','Commercial diligence, financial diligence and legal diligence.')
        top=materials.retrieve(self.course,'What are the main areas of due diligence a firm covers before an acquisition, according to the lecture?')[0]
        self.assertEqual(top['material_id'],dd['id'])
    def test_empty_coverage_does_not_call_model(self):
        client=self.client();result=tutor.chat(self.course,'When is my assignment due?',client=client)
        self.assertEqual(result['network_calls'],0);client.messages.create.assert_not_called()
        self.assertIn('won’t guess',result['text'])
    def test_missing_course_evidence_can_still_give_labeled_general_help(self):
        client=self.client()
        client.messages.create.side_effect=None
        client.messages.create.return_value=SimpleNamespace(content=[SimpleNamespace(text=json.dumps({'blocks':[{'text':'A supernova is a stellar explosion.','basis':'general','evidence':[]}]}))])
        result=tutor.chat(self.course,'What is a supernova?',consent=True,client=client)
        self.assertEqual(result['network_calls'],1)
        self.assertIn('General explanation:',result['text'])
        self.assertFalse(result['blocks'][0]['evidence'])
        self.assertNotIn('supernovae',json.dumps(json.loads(client.messages.create.call_args.kwargs['messages'][0]['content'])['passages']))

    def test_cloud_consent_required_even_with_a_key(self):
        client=self.client()
        with self.assertRaises(tutor.TutorError):tutor.chat(self.course,'enterprise value',consent=False,client=client)
        client.messages.create.assert_not_called()
    def test_conversation_and_profile_reload(self):
        client=self.client();result=tutor.chat(self.course,'enterprise value',consent=True,client=client)
        self.assertEqual(len(result['messages']),2)
        save_profile(['Exam preparation'],['Understand subjects better'],'Short sessions across several days')
        second=tutor.chat(self.course,'Explain more',thread_id=result['thread_id'],consent=True,client=client)
        payload=json.loads(client.messages.create.call_args.kwargs['messages'][0]['content'])
        self.assertEqual(payload['profile']['main_uses'],['Exam preparation'])
        self.assertEqual(len(second['messages']),4)
        self.assertEqual(len(materials.thread(result['thread_id'],self.course)['messages']),4)
    def test_wrong_class_cannot_open_thread(self):
        result=tutor.chat(self.course,'enterprise value',consent=True,client=self.client())
        with self.assertRaises(ValueError):materials.thread(result['thread_id'],self.other)
    def test_fabricated_quote_and_source_are_withheld(self):
        sources=materials.retrieve(self.course,'enterprise value');source=sources[0]
        blocks,rejected=tutor._checked_blocks({'blocks':[
            {'text':'A false claim','evidence':[{'source_id':source['id'],'quote':'This quote was made up.'}]},
            {'text':'Another false claim','evidence':[{'source_id':'wrong','quote':source['text']}]}
        ]},sources)
        self.assertFalse(blocks);self.assertEqual(rejected,2)
    def test_provider_error_does_not_expose_private_content(self):
        client=self.client();client.messages.create.side_effect=Exception('FAKE_PRIVATE_KEY input content')
        with self.assertRaises(tutor.TutorError) as context:tutor.chat(self.course,'LBO',consent=True,client=client)
        self.assertNotIn('FAKE_PRIVATE_KEY',str(context.exception))
    def test_generic_quiz_can_use_selected_course_material(self):
        client=self.client();result=tutor.chat(self.course,'Quiz me',mode='quiz',consent=True,client=client)
        self.assertEqual(result['network_calls'],1)
        payload=json.loads(client.messages.create.call_args.kwargs['messages'][0]['content'])
        self.assertNotIn('supernovae',json.dumps(payload['passages']))
    def test_calendar_sources_update_without_duplicate_or_wrong_class(self):
        item={'id':'fictional-event','course':'Fictional Finance','title':'LBO exercise','description':'Enterprise value practice','due_at':'2026-12-10T17:00:00-05:00','all_day':False}
        materials.calendar_courses([item])
        materials.calendar_courses([dict(item,due_at='2026-12-11T17:00:00-05:00')])
        docs=[m for m in materials.library()['materials'] if m['origin']=='calendar']
        self.assertEqual(len(docs),1)
        self.assertIn('2026-12-11',materials.get_material(docs[0]['id'])['text'])
        self.assertEqual(docs[0]['course_id'],self.course)
        materials.calendar_courses([])
        self.assertFalse([m for m in materials.library()['materials'] if m['origin']=='calendar'])

    def test_material_size_and_external_link_rejected(self):
        with self.assertRaises(ValueError):materials.add_material(self.course,'Large','x'*200001)
        with self.assertRaises(ValueError):materials.add_material(self.course,'Link','text',source_url='http://example.invalid')
    def test_drive_reconcile_removes_only_drive_material_from_retrieval(self):
        d=materials.add_material(self.course,'Drive lecture','Enterprise value from a drive document',origin='drive',external_id='fake-doc')
        materials.reconcile_drive([])
        self.assertNotIn(d['id'],[m['id'] for m in materials.library()['materials']])
        self.assertIn(self.doc['id'],[m['id'] for m in materials.library()['materials']])

class DriveTests(unittest.TestCase):
    setUp=StudyTests.setUp
    tearDown=StudyTests.tearDown
    def test_drive_sync_uses_class_subfolders_and_clears_removed_docs(self):
        drive_sync._save({'folder':'fakefolder','configured':True,'automatic':True})
        def fetch(session,path,params=None,raw=False):
            if path=='files/fakefolder':return {'id':'fakefolder','mimeType':drive_sync.FOLDER}
            if path=='files' and 'fakefolder' in params['q']:return {'files':[{'id':'financefolder','name':'Fictional Finance','mimeType':drive_sync.FOLDER}]}
            if path=='files':return {'files':[{'id':'doc12345','name':'LBO lecture','mimeType':drive_sync.DOC,'modifiedTime':'2026-12-01T00:00:00Z'}]}
            return 'Enterprise value lecture imported from a fictional Google Doc.'
        with patch.object(drive_sync,'_fetch',side_effect=fetch):
            status=drive_sync.sync(session=object())
        self.assertEqual(status['imported'],1)
        imported=[m for m in materials.library()['materials'] if m['origin']=='drive']
        self.assertEqual(imported[0]['course_id'],self.course)
        self.assertEqual(imported[0]['source_url'],'https://docs.google.com/document/d/doc12345/edit')
        with patch.object(drive_sync,'_fetch',side_effect=lambda session,path,params=None,raw=False:{'mimeType':drive_sync.FOLDER} if path=='files/fakefolder' else {'files':[]}):
            drive_sync.sync(session=object())
        self.assertFalse([m for m in materials.library()['materials'] if m['origin']=='drive'])
    def test_failed_drive_sync_keeps_last_good_library(self):
        drive_sync._save({'folder':'fakefolder','configured':True})
        before=materials.library()
        with patch.object(drive_sync,'_fetch',side_effect=drive_sync.DriveError('Connection failed')):
            with self.assertRaises(drive_sync.DriveError):drive_sync.sync(session=object())
        self.assertEqual(before,materials.library())
        self.assertEqual(drive_sync.status()['error'],'Connection failed')
    def test_status_excludes_credentials_and_folder(self):
        drive_sync._save({'configured':True,'folder':'FAKE_FOLDER','private_key':'FAKE_KEY'})
        text=json.dumps(drive_sync.status())
        self.assertNotIn('FAKE_FOLDER',text);self.assertNotIn('FAKE_KEY',text)

if __name__=='__main__':unittest.main()
