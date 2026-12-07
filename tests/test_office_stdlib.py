import io
import unittest
import zipfile

from academic_assistant import course_import


def _zip(files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, body in files.items():
            z.writestr(name, body)
    return buf.getvalue()


DOCX = _zip({'word/document.xml': '<w:document><w:body><w:p><w:r><w:t>Grading</w:t></w:r></w:p>'
             '<w:p><w:r><w:t xml:space="preserve">Final Exam </w:t></w:r><w:r><w:t>20%</w:t></w:r></w:p>'
             '<w:p><w:r><w:t>Late work &amp; extensions</w:t></w:r></w:p></w:body></w:document>'})
PPTX = _zip({'ppt/slides/slide2.xml': '<p:sld><a:p><a:r><a:t>Value creation levers</a:t></a:r></a:p></p:sld>',
             'ppt/slides/slide10.xml': '<p:sld><a:p><a:r><a:t>Exit routes</a:t></a:r></a:p></p:sld>',
             'ppt/slides/slide1.xml': '<p:sld><a:p><a:r><a:t>Intro to PE</a:t></a:r></a:p></p:sld>'})
XLSX = _zip({'xl/sharedStrings.xml': '<sst><si><t>Revenue</t></si><si><t>EBITDA</t></si></sst>',
             'xl/worksheets/sheet1.xml': '<worksheet><sheetData><row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1"><v>100</v></c></row>'
             '<row r="2"><c r="A2" t="s"><v>1</v></c><c r="B2"><v>25</v></c></row></sheetData></worksheet>'})


class StdlibOfficeTests(unittest.TestCase):
    def test_docx_paragraphs_and_entities(self):
        text = course_import._office_text_stdlib(DOCX, '.docx')
        self.assertEqual(text.splitlines(), ['Grading', 'Final Exam 20%', 'Late work & extensions'])

    def test_pptx_slides_in_numeric_order(self):
        text = course_import._office_text_stdlib(PPTX, '.pptx')
        self.assertLess(text.index('Intro to PE'), text.index('Value creation'))
        self.assertLess(text.index('Value creation'), text.index('Exit routes'))
        self.assertTrue(text.startswith('Slide 1\n'))

    def test_xlsx_shared_strings_and_values(self):
        text = course_import._office_text_stdlib(XLSX, '.xlsx')
        self.assertIn('Revenue | 100', text)
        self.assertIn('EBITDA | 25', text)

    def test_extract_works_without_optional_readers(self):
        import sys
        from unittest import mock
        with mock.patch.dict(sys.modules, {'pptx': None}):
            text, coverage = course_import.extract(PPTX, '.pptx')
        self.assertIn('Exit routes', text)
        self.assertEqual(coverage, 'extracted_text')


if __name__ == '__main__':
    unittest.main()
