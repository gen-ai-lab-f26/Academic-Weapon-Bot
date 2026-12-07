import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock,patch
from academic_assistant import onboarding,materials
from academic_assistant.profile import save_profile

ICS='BEGIN:VCALENDAR\nBEGIN:VEVENT\nUID:fictional\nSUMMARY:Fictional final exercise\nLOCATION:Fictional Finance\nDTSTART:20261210T170000Z\nEND:VEVENT\nEND:VCALENDAR'
LINK='https://brightspace.nyu.edu/d2l/le/calendar/feed/user/test.ics?token=FICTIONAL_PRIVATE_TOKEN'

class OnboardingTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.env=patch.dict(os.environ,{'ACADEMIC_ASSISTANT_DATA_DIR':self.tmp.name});self.env.start()
    def tearDown(self):self.env.stop();self.tmp.cleanup()
    def profile(self):save_profile(['Deadlines'],['Stay organized'],'A mix')
    def test_existing_profile_does_not_bypass_new_setup(self):
        self.profile();self.assertEqual(onboarding.status(),{'complete':False,'step':1})
    def test_goals_required_and_completion_persists(self):
        with self.assertRaises(onboarding.SetupError):onboarding.save(step=2)
        with self.assertRaises(onboarding.SetupError):onboarding.save(complete=True)
        self.profile();onboarding.save(step=3);self.assertEqual(onboarding.status()['step'],3)
        onboarding.save(complete=True);self.assertTrue(onboarding.status()['complete'])
        self.assertEqual((Path(self.tmp.name)/'onboarding.json').stat().st_mode&0o777,0o600)
    def test_link_validation_rejects_wrong_sites_and_homepages(self):
        for value in ['http://brightspace.nyu.edu/d2l/le/calendar/feed','https://example.edu/d2l/le/calendar/feed','https://brightspace.nyu.edu/d2l/home/123',LINK+'\nANTHROPIC_API_KEY=bad','https://person@brightspace.nyu.edu/d2l/le/calendar/feed',LINK+'#part']:
            with self.subTest(value=value):
                with self.assertRaises(onboarding.SetupError):onboarding.validate_calendar_link(value)
        self.assertEqual(onboarding.validate_calendar_link(LINK.replace('https://','webcal://')),LINK)
    def test_connect_saves_secret_locally_without_returning_it_or_calling_ai(self):
        p=Path(self.tmp.name)/'secrets.env';p.write_text('ANTHROPIC_API_KEY=fictional-existing-key\n')
        with patch('academic_assistant.calendar_feed.label_items') as labels:
            result=onboarding.connect_calendar(LINK,opener=Mock(return_value=io.BytesIO(ICS.encode())))
        labels.assert_not_called()
        self.assertTrue(result['connected']);self.assertEqual(len(result['items']),1)
        self.assertNotIn('FICTIONAL_PRIVATE_TOKEN',json.dumps(result))
        self.assertIn('ANTHROPIC_API_KEY=fictional-existing-key',p.read_text())
        self.assertIn('BRIGHTSPACE_ICAL_URL='+LINK,p.read_text())
        self.assertEqual(p.stat().st_mode&0o777,0o600)
        self.assertEqual(len(materials.library()['courses']),0)
        self.assertEqual(len(materials.library()['all_courses']),1)
    def test_failed_calendar_does_not_save_private_link(self):
        opener=Mock(side_effect=OSError('failure '+LINK))
        with self.assertRaises(onboarding.SetupError) as ctx:onboarding.connect_calendar(LINK,opener=opener)
        self.assertNotIn('FICTIONAL_PRIVATE_TOKEN',str(ctx.exception))
        self.assertFalse((Path(self.tmp.name)/'secrets.env').exists())
    def test_drive_status_exposes_only_setup_identity_not_key(self):
        p=Path(self.tmp.name)/'drive_service_account.json'
        p.write_text(json.dumps({'type':'service_account','client_email':'demo@fictional-project.iam.gserviceaccount.com','private_key':'FICTIONAL_KEY'}))
        status=onboarding.drive_setup_status()
        self.assertTrue(status['app_ready']);self.assertIn('gserviceaccount.com',status['sharing_email'])
        self.assertNotIn('FICTIONAL_KEY',json.dumps(status))
    def test_drive_without_app_setup_is_guided_not_fake_connected(self):
        self.assertFalse(onboarding.drive_setup_status()['app_ready'])
        with self.assertRaises(onboarding.SetupError) as ctx:onboarding.configure_drive_folder('https://drive.google.com/drive/folders/fictional')
        self.assertIn('continue without Drive',str(ctx.exception))
        self.assertNotIn('docs/',str(ctx.exception))

if __name__=='__main__':unittest.main()
