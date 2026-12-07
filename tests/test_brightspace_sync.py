import base64
import io
import os
import tempfile
import unittest
import zipfile
from unittest.mock import patch

from academic_assistant import course_import, materials


def _pptx():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        z.writestr('ppt/slides/slide1.xml', '<p:sld><a:p><a:r><a:t>LBO capital structure</a:t></a:r></a:p></p:sld>')
    return base64.b64encode(buf.getvalue()).decode()


class BrightspaceSyncTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {'ACADEMIC_ASSISTANT_DATA_DIR': self.tmp.name}); self.env.start()
        self.pe = materials.add_course('Private Equity Finance', selected=True)

    def tearDown(self):
        self.env.stop(); self.tmp.cleanup()

    def test_file_goes_to_matching_class_and_resync_updates_in_place(self):
        item = {'course_name': 'private equity  finance', 'item_type': 'file', 'title': 'Lecture - LBO Capital Structure',
                'filename': 'deck.pptx', 'data': _pptx(), 'external_id': '622350:topic:1',
                'source_url': 'https://brightspace.nyu.edu/d2l/le/content/622350/viewContent/1/View'}
        a = course_import.import_brightspace_item(item)
        b = course_import.import_brightspace_item(item)
        self.assertEqual(a['course_id'], self.pe['id'])
        self.assertEqual(a['id'], b['id'])
        self.assertEqual(a['kind'], 'slides')
        doc = materials.get_material(a['id'])
        self.assertIn('LBO capital structure', doc['text'])
        self.assertTrue(doc['source_url'].startswith('https://brightspace.nyu.edu/'))

    def test_announcement_keeps_its_category(self):
        r = course_import.import_brightspace_item({'course_name': 'Private Equity Finance', 'item_type': 'text', 'category': 'announcement',
            'title': 'LBO deadline extended', 'text': '<p>The LBO assignment is now due Dec 7.</p>', 'external_id': '622350:news:9'})
        self.assertEqual(r['kind'], 'announcement')
        kinds = {m['id']: m['kind'] for m in materials.library()['materials']}
        self.assertEqual(kinds[r['id']], 'announcement')

    def test_unknown_class_is_created_and_selected(self):
        r = course_import.import_brightspace_item({'course_name': 'NYC Consulting Capstone', 'item_type': 'text', 'title': 'Brief', 'text': 'Client brief text', 'external_id': 'x'})
        self.assertIn(r['course_id'], [c['id'] for c in materials.library()['courses']])

    def test_rejects_bad_type_and_foreign_link(self):
        with self.assertRaises(course_import.ImportError):
            course_import.import_brightspace_item({'course_name': 'Private Equity Finance', 'item_type': 'file', 'title': 'Video', 'filename': 'a.mp4', 'data': ''})
        r = course_import.import_brightspace_item({'course_name': 'Private Equity Finance', 'item_type': 'text', 'title': 'T', 'text': 'Body text', 'source_url': 'https://evil.example/x'})
        self.assertIsNone(materials.get_material(r['id'])['source_url'])
