import json
import os
import threading
import unittest
from unittest.mock import MagicMock, patch
from academic_assistant.assignments import _normalize, _verify_quotes, _verify_due_dates


class NormalizeTests(unittest.TestCase):
    def test_curly_apostrophe_normalized(self):
        self.assertEqual(_normalize("don’t"), "don't")

    def test_curly_double_quotes_normalized(self):
        self.assertEqual(_normalize("“hello”"), '"hello"')

    def test_whitespace_collapsed(self):
        self.assertEqual(_normalize("a  b\n\tc"), "a b c")

    def test_unicode_minus_dashes_and_times_folded(self):
        self.assertEqual(_normalize("(exit \u2212 entry) \u00d7 margin \u2013 fees"),
                         "(exit - entry) x margin - fees")

    def test_markdown_emphasis_stripped_and_case_folded(self):
        self.assertEqual(_normalize("They do **NOT** specify *Coverage*"),
                         "they do not specify coverage")


class QuoteVerifierTests(unittest.TestCase):
    def _run(self, assignments, notes):
        import copy
        return _verify_quotes(copy.deepcopy(assignments), notes)

    def test_exact_quote_passes(self):
        notes = "The capital structure theorem is central to this analysis."
        items = [{"lecture_quotes": ["capital structure theorem is central"]}]
        result = self._run(items, notes)
        self.assertEqual(result[0]["lecture_quotes"], ["capital structure theorem is central"])
        self.assertEqual(result[0]["rejected_quotes"], [])

    def test_hallucinated_quote_rejected(self):
        notes = "We covered leverage ratios."
        items = [{"lecture_quotes": ["Modigliani-Miller theorem states X"]}]
        result = self._run(items, notes)
        self.assertEqual(result[0]["lecture_quotes"], [])
        self.assertEqual(result[0]["rejected_quotes"], ["Modigliani-Miller theorem states X"])

    def test_whitespace_and_curly_quote_normalized(self):
        # Quote has curly apostrophe and extra internal space; source has straight and single space
        notes = "Professor said don't forget the discount rate."
        items = [{"lecture_quotes": ["don’t  forget the discount rate"]}]
        result = self._run(items, notes)
        self.assertEqual(result[0]["lecture_quotes"], ["don’t  forget the discount rate"])
        self.assertEqual(result[0]["rejected_quotes"], [])

    def test_reworded_quote_still_fails(self):
        notes = "The discount rate is applied to future cash flows."
        items = [{"lecture_quotes": ["discount rates are applied to projected cash flows"]}]
        result = self._run(items, notes)
        self.assertEqual(result[0]["lecture_quotes"], [])
        self.assertEqual(len(result[0]["rejected_quotes"]), 1)

    def test_no_notes_all_quotes_rejected(self):
        items = [{"lecture_quotes": ["some phrase"]}]
        result = self._run(items, "")
        self.assertEqual(result[0]["lecture_quotes"], [])
        self.assertEqual(result[0]["rejected_quotes"], ["some phrase"])

    def test_missing_lecture_quotes_key(self):
        items = [{"title": "Assignment A"}]
        result = self._run(items, "some notes")
        self.assertEqual(result[0]["lecture_quotes"], [])
        self.assertEqual(result[0]["rejected_quotes"], [])

    def test_formula_with_unicode_minus_and_times_passes(self):
        # Real-use failure (Dec 6): notes used Unicode minus and times sign.
        notes = "Revenue factor = (exit revenue \u2212 entry revenue) \u00d7 entry margin \u00d7 entry multiple"
        quote = "(exit revenue - entry revenue) x entry margin x entry multiple"
        result = self._run([{"lecture_quotes": [quote]}], notes)
        self.assertEqual(result[0]["lecture_quotes"], [quote])

    def test_markdown_in_notes_does_not_block_match(self):
        notes = "they do **not** specify a required format"
        quote = "they do not specify a required format."
        result = self._run([{"lecture_quotes": [quote]}], notes)
        self.assertEqual(result[0]["lecture_quotes"], [quote])

    def test_added_lead_in_words_still_fail(self):
        # Real-use failure (Dec 6): model prefixed a quote with its own words.
        notes = "(exit revenue \u2212 entry revenue) \u00d7 entry margin \u00d7 entry multiple"
        quote = "the revenue factor as (exit revenue - entry revenue) x entry margin x entry multiple"
        result = self._run([{"lecture_quotes": [quote]}], notes)
        self.assertEqual(result[0]["lecture_quotes"], [])
        self.assertEqual(result[0]["rejected_quotes"], [quote])

    def test_punctuation_only_quote_rejected(self):
        result = self._run([{"lecture_quotes": [" . "]}], "any notes")
        self.assertEqual(result[0]["lecture_quotes"], [])


class DueDateVerifierTests(unittest.TestCase):
    def _run(self, assignments, assignment_text="", syllabus_text="", today=None):
        import copy, datetime
        today = today or datetime.date(2026, 12, 6)
        return _verify_due_dates(copy.deepcopy(assignments), assignment_text, syllabus_text, today)

    def test_missing_year_set_in_code_not_by_model(self):
        # Real-use failure (Dec 6): "Friday, December 11" was returned as 2025-12-11.
        items = [{"due_date": "2025-12-11", "due_date_as_written": "Friday, December 11"}]
        result = self._run(items, assignment_text="Due Friday, December 11 at 11:59 PM ET.")
        self.assertEqual(result[0]["due_date"], "2026-12-11")
        self.assertEqual(result[0]["due_date_source"], "Friday, December 11")

    def test_missing_year_rolls_to_next_year_when_long_past(self):
        import datetime
        items = [{"due_date": "2026-01-20", "due_date_as_written": "January 20"}]
        result = self._run(items, assignment_text="Due January 20.", today=datetime.date(2026, 12, 6))
        self.assertEqual(result[0]["due_date"], "2027-01-20")

    def test_recently_overdue_keeps_current_year(self):
        import datetime
        items = [{"due_date": "2026-12-01", "due_date_as_written": "December 1"}]
        result = self._run(items, assignment_text="Due December 1.", today=datetime.date(2026, 12, 6))
        self.assertEqual(result[0]["due_date"], "2026-12-01")

    def test_model_date_that_disagrees_with_wording_is_replaced(self):
        # Teammate review (Dec 6): a date phrase existing is not enough; the date must match it.
        items = [{"due_date": "2026-12-09", "due_date_as_written": "December 8, 2026"}]
        result = self._run(items, assignment_text="Due December 8, 2026 at 5 PM.")
        self.assertEqual(result[0]["due_date"], "2026-12-08")
        self.assertTrue(result[0]["due_date_corrected"])

    def test_matching_model_date_not_flagged(self):
        items = [{"due_date": "2026-12-08", "due_date_as_written": "December 8, 2026"}]
        result = self._run(items, assignment_text="Due December 8, 2026.")
        self.assertNotIn("due_date_corrected", result[0])

    def test_abbreviated_month_with_period_and_ordinal(self):
        items = [{"due_date": "2026-12-08", "due_date_as_written": "Dec. 8th"}]
        result = self._run(items, assignment_text="Submit by Dec. 8th.")
        self.assertEqual(result[0]["due_date"], "2026-12-08")

    def test_day_before_month(self):
        items = [{"due_date": "2026-12-08", "due_date_as_written": "8 December 2026"}]
        result = self._run(items, assignment_text="Due 8 December 2026.")
        self.assertEqual(result[0]["due_date"], "2026-12-08")

    def test_numeric_month_day(self):
        items = [{"due_date": "2026-08-12", "due_date_as_written": "12/8"}]
        result = self._run(items, assignment_text="Due 12/8 at noon.")
        self.assertEqual(result[0]["due_date"], "2026-12-08")
        self.assertTrue(result[0]["due_date_corrected"])

    def test_wording_without_a_date_is_not_confirmed(self):
        items = [{"due_date": "2026-12-08", "due_date_as_written": "next Tuesday"}]
        result = self._run(items, assignment_text="This is due next Tuesday.")
        self.assertEqual(result[0]["due_date"], "due date not confirmed")
        self.assertEqual(result[0]["due_date_source"], "next Tuesday")

    def test_two_different_dates_in_wording_are_not_guessed(self):
        items = [{"due_date": "2026-12-08", "due_date_as_written": "moved from December 4 to December 8"}]
        result = self._run(items, assignment_text="Deadline moved from December 4 to December 8.")
        self.assertEqual(result[0]["due_date"], "due date not confirmed")

    def test_impossible_date_is_not_confirmed(self):
        items = [{"due_date": "2027-03-02", "due_date_as_written": "February 30, 2027"}]
        result = self._run(items, assignment_text="Due February 30, 2027.")
        self.assertEqual(result[0]["due_date"], "due date not confirmed")

    def test_explicit_year_is_not_changed(self):
        items = [{"due_date": "2025-12-11", "due_date_as_written": "December 11, 2025"}]
        result = self._run(items, assignment_text="Due December 11, 2025.")
        self.assertEqual(result[0]["due_date"], "2025-12-11")

    def test_due_date_phrase_found_in_source(self):
        items = [{"due_date": "2026-12-08", "due_date_as_written": "December 8, 2026"}]
        result = self._run(items, assignment_text="Submit by December 8, 2026 at 5 PM.")
        self.assertEqual(result[0]["due_date"], "2026-12-08")

    def test_due_date_phrase_not_in_source(self):
        items = [{"due_date": "2026-12-08", "due_date_as_written": "December 8, 2026"}]
        result = self._run(items, assignment_text="Submit before the holidays.")
        self.assertEqual(result[0]["due_date"], "due date not found in source")

    def test_due_date_phrase_normalized_match(self):
        # Source uses curly apostrophe-adjacent whitespace variation
        items = [{"due_date": "2026-12-08", "due_date_as_written": "December  8, 2026"}]
        result = self._run(items, assignment_text="Submit by December 8, 2026.")
        self.assertEqual(result[0]["due_date"], "2026-12-08")

    def test_empty_phrase_becomes_not_found(self):
        items = [{"due_date": "2026-12-08", "due_date_as_written": ""}]
        result = self._run(items, assignment_text="Due December 8, 2026.")
        self.assertEqual(result[0]["due_date"], "due date not found in source")

    def test_missing_phrase_key_becomes_not_found(self):
        items = [{"due_date": "2026-12-08"}]
        result = self._run(items, assignment_text="Due December 8, 2026.")
        self.assertEqual(result[0]["due_date"], "due date not found in source")

    def test_syllabus_text_counts_as_source(self):
        items = [{"due_date": "2026-12-08", "due_date_as_written": "December 8, 2026"}]
        result = self._run(items, assignment_text="", syllabus_text="Deadline: December 8, 2026.")
        self.assertEqual(result[0]["due_date"], "2026-12-08")


class AssignmentsEndpointTests(unittest.TestCase):
    def setUp(self):
        import tempfile
        self.temp = tempfile.TemporaryDirectory()
        self.env_patch = patch.dict(os.environ, {"ACADEMIC_ASSISTANT_DATA_DIR": self.temp.name})
        self.env_patch.start()
        from academic_assistant.web import LocalServer
        self.server = LocalServer(("127.0.0.1", 0))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.address = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.env_patch.stop()
        self.temp.cleanup()

    def request(self, path, body, token=True):
        from urllib.request import Request, urlopen
        from urllib.error import HTTPError
        headers = {"Content-Type": "application/json"}
        if token:
            headers["X-App-Token"] = self.server.token
        req = Request(self.address + path, data=json.dumps(body).encode(), headers=headers)
        try:
            resp = urlopen(req, timeout=5)
        except HTTPError as e:
            resp = e
        return resp.status, json.loads(resp.read())

    def test_requires_token(self):
        status, _ = self.request("/api/assignments", {"assignment_text": "x"}, token=False)
        self.assertEqual(status, 403)

    def test_missing_api_key_returns_400(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("ANTHROPIC_API_KEY", None)
            status, body = self.request("/api/assignments", {"assignment_text": "Submit by Dec 8."})
        self.assertEqual(status, 400)
        self.assertIn("ANTHROPIC_API_KEY", body["error"])

    def test_empty_assignment_text_rejected(self):
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}):
            status, _ = self.request("/api/assignments", {"assignment_text": "   "})
        self.assertEqual(status, 400)

    def test_oversized_body_rejected(self):
        big = "x" * 70000
        from urllib.request import Request, urlopen
        from urllib.error import HTTPError
        headers = {"Content-Type": "application/json", "X-App-Token": self.server.token}
        req = Request(self.address + "/api/assignments",
                      data=json.dumps({"assignment_text": big}).encode(), headers=headers)
        try:
            resp = urlopen(req, timeout=5)
            status = resp.status
        except HTTPError as e:
            status = e.status
        self.assertEqual(status, 400)

    def test_malformed_ai_response_returns_400(self):
        mock_client = MagicMock()
        mock_msg = MagicMock()
        mock_msg.content = [MagicMock(text="this is not json")]
        mock_client.messages.create.return_value = mock_msg
        with patch("academic_assistant.assignments.Anthropic", return_value=mock_client):
            with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}):
                status, body = self.request("/api/assignments", {"assignment_text": "Due Dec 8."})
        self.assertEqual(status, 400)

    def test_valid_response_returned_with_verification(self):
        ai_payload = {
            "assignments": [{
                "title": "Case study",
                "due_date": "2026-12-08",
                "due_date_as_written": "December 8, 2026",
                "effort": "medium",
                "effort_reason": "Requires synthesis of two readings.",
                "lecture_quotes": ["exact phrase from notes"],
            }]
        }
        mock_client = MagicMock()
        mock_msg = MagicMock()
        mock_msg.content = [MagicMock(text=json.dumps(ai_payload))]
        mock_client.messages.create.return_value = mock_msg
        with patch("academic_assistant.assignments.Anthropic", return_value=mock_client):
            with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}):
                status, body = self.request("/api/assignments", {
                    "assignment_text": "Case study due December 8, 2026.",
                    "notes_text": "exact phrase from notes appears here.",
                })
        self.assertEqual(status, 200)
        item = body["assignments"][0]
        self.assertEqual(item["due_date"], "2026-12-08")
        self.assertIn("exact phrase from notes", item["lecture_quotes"])
        self.assertEqual(item["rejected_quotes"], [])

    def test_hallucinated_quote_stripped_in_endpoint(self):
        ai_payload = {
            "assignments": [{
                "title": "Essay",
                "due_date": "2026-12-08",
                "due_date_as_written": "December 8",
                "effort": "heavy",
                "effort_reason": "Long essay.",
                "lecture_quotes": ["phrase not in notes at all"],
            }]
        }
        mock_client = MagicMock()
        mock_msg = MagicMock()
        mock_msg.content = [MagicMock(text=json.dumps(ai_payload))]
        mock_client.messages.create.return_value = mock_msg
        with patch("academic_assistant.assignments.Anthropic", return_value=mock_client):
            with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}):
                status, body = self.request("/api/assignments", {
                    "assignment_text": "Essay due December 8.",
                    "notes_text": "These notes say nothing relevant.",
                })
        self.assertEqual(status, 200)
        item = body["assignments"][0]
        self.assertEqual(item["lecture_quotes"], [])
        self.assertEqual(item["rejected_quotes"], ["phrase not in notes at all"])


if __name__ == "__main__":
    unittest.main()
