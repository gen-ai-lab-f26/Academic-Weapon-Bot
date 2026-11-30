import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from academic_assistant.brightspace import course_identity, safe_links, snapshot, save_snapshot

URL = "https://brightspace.nyu.edu/d2l/home/123456"
NAV = [{"href": "/d2l/le/content/123456/Home", "text": "Content"}]

class BrightspaceTests(unittest.TestCase):
    def test_only_normal_course_urls_accepted(self):
        self.assertEqual(course_identity(URL), "123456")
        for url in ("https://brightspace.nyu.edu/d2l/home", URL + "?token=secret", URL + "#fragment", URL.replace("https:", "http:"), URL.replace("nyu.edu", "nyu.edu.evil.test")):
            with self.assertRaises(ValueError):
                course_identity(url)
    def test_links_are_sanitized_and_deduplicated(self):
        raw=NAV + NAV + [{"href":"https://outside.example/", "text":"external"},
                        {"href":"/d2l/login?token=secret", "text":"login"},
                        {"href":"/d2l/lms/dropbox?ou=123456&token=secret", "text":"Assignments"}]
        links=safe_links(raw, URL)
        self.assertEqual(len(links), 2)
        self.assertNotIn("secret", json.dumps(links))
        self.assertIn("ou=123456", links[1]["url"])
    def test_login_and_wrong_course_do_not_become_snapshots(self):
        for current, password in (("https://login.example/", False), (URL.replace("123456", "999999"), False), (URL, True)):
            with self.assertRaises(ValueError):
                snapshot(URL, current, "Sign in", "Fictional text", NAV, password)
    def test_missing_navigation_is_not_success(self):
        with self.assertRaises(ValueError):
            snapshot(URL, URL, "Course", "Fictional text", [])
    def test_snapshot_records_partial_coverage_and_persists_locally(self):
        value=snapshot(URL, URL, "Fictional course", "Fictional material", NAV)
        self.assertEqual(value["coverage"], "course_homepage_only")
        self.assertFalse(value["assignments_imported"])
        with tempfile.TemporaryDirectory() as directory:
            with patch.dict(os.environ, {"ACADEMIC_ASSISTANT_DATA_DIR": directory}):
                destination=save_snapshot(value)
                self.assertEqual(json.loads(destination.read_text()), value)
                self.assertEqual(destination.stat().st_mode & 0o777, 0o600)
    def test_unsafe_course_directory_rejected(self):
        with self.assertRaises(ValueError):
            save_snapshot({"course_id": "../../outside"})
    def test_symlink_escape_rejected(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            (Path(directory)/"brightspace").symlink_to(outside, target_is_directory=True)
            with patch.dict(os.environ, {"ACADEMIC_ASSISTANT_DATA_DIR": directory}):
                with self.assertRaises(ValueError):
                    save_snapshot(snapshot(URL, URL, "Fictional course", "Fictional text", NAV))
                self.assertEqual(list(Path(outside).iterdir()), [])

if __name__ == "__main__":
    unittest.main()
