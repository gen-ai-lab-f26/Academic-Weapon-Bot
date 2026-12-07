import unittest

from academic_assistant import tutor


SOURCE = {'id': 's1', 'material_id': 'm1', 'title': 'Syllabus', 'locator': 'p1',
          'text': 'Late submissions will not be accepted and will be assigned a failing grade.',
          'source_url': '', 'version': 1, 'saved_at': ''}


class ParseReplyTests(unittest.TestCase):
    def test_plain_json(self):
        self.assertEqual(tutor._parse_reply('{"blocks": []}'), {'blocks': []})

    def test_code_fence(self):
        self.assertEqual(tutor._parse_reply('```json\n{"blocks": []}\n```'), {'blocks': []})

    def test_lead_in_sentence(self):
        self.assertEqual(tutor._parse_reply('Here is my answer:\n{"blocks": []}\nHope this helps.'), {'blocks': []})

    def test_plain_prose_becomes_a_general_block(self):
        raw = tutor._parse_reply('That is covered in your other class.')
        self.assertEqual(raw['blocks'][0]['basis'], 'general')
        blocks, rejected = tutor._checked_blocks(raw, [SOURCE], allow_general=False)
        self.assertEqual((len(blocks), rejected), (0, 1))

    def test_empty_reply_is_a_tutor_error(self):
        with self.assertRaises(tutor.TutorError):
            tutor._parse_reply('   ')


class QuoteCheckTests(unittest.TestCase):
    def block(self, quote):
        return {'blocks': [{'text': 'Late work fails.', 'evidence': [{'source_id': 's1', 'quote': quote}]}]}

    def test_typography_differences_still_verify(self):
        blocks, rejected = tutor._checked_blocks(self.block('Late submissions will NOT be accepted.'), [SOURCE])
        self.assertEqual((len(blocks), rejected), (1, 0))

    def test_reworded_quote_is_rejected(self):
        blocks, rejected = tutor._checked_blocks(self.block('Late work is never accepted at all'), [SOURCE])
        self.assertEqual((len(blocks), rejected), (0, 1))


class OtherClassTests(unittest.TestCase):
    def test_names_other_class(self):
        from unittest import mock
        lib = {'courses': [{'id': 'a', 'name': 'Private Equity Finance'}, {'id': 'b', 'name': 'Professional Responsibility & Leadership'}]}
        with mock.patch.object(tutor.materials, 'library', return_value=lib):
            self.assertEqual(tutor._other_class_named('b', 'What is the final exam weight in Private Equity Finance?'), 'Private Equity Finance')
            self.assertIsNone(tutor._other_class_named('a', 'What is the final exam weight in Private Equity Finance?'))
            self.assertIsNone(tutor._other_class_named('b', 'What is due this week?'))


if __name__ == '__main__':
    unittest.main()
