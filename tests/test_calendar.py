"""Brightspace calendar import: parsing, filtering, labels, secrecy. Fictional data only."""
import datetime as dt
import io
import json
import os
import tempfile
import threading
import unittest
from unittest.mock import MagicMock, patch

from academic_assistant import calendar_feed as cf

NOW = dt.datetime(2026, 12, 6, 17, 0, tzinfo=dt.timezone.utc)

SAMPLE_ICS = "\r\n".join([
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//Fictional//Sample//EN",
    "BEGIN:VEVENT",
    "UID:evt-1@sample",
    "SUMMARY:Case Memo 3 - Due",
    "LOCATION:FIN-UB 999 Sample Finance",
    "DTSTART;TZID=America/New_York:20261211T235900",
    "DTEND;TZID=America/New_York:20261211T235900",
    "DESCRIPTION:<p>Write a 3-page memo\\, include a DCF.</p>\\nSubmit one PDF\\; no",
    "  late work.",
    "URL:https://brightspace.example.edu/d2l/le/1",
    "END:VEVENT",
    "BEGIN:VEVENT",
    "UID:evt-2@sample",
    "SUMMARY:Problem Set 5 - Due",
    "LOCATION:ECON-UB 998 Sample Econ",
    "DTSTART:20261210T045900Z",
    "END:VEVENT",
    "BEGIN:VEVENT",
    "UID:evt-3@sample",
    "SUMMARY:Reading response",
    "DTSTART;VALUE=DATE:20261208",
    "END:VEVENT",
    "BEGIN:VEVENT",
    "UID:evt-4@sample",
    "SUMMARY:Quiz 4 - Availability Starts",
    "LOCATION:FIN-UB 999 Sample Finance",
    "DTSTART:20261207T140000Z",
    "END:VEVENT",
    "BEGIN:VEVENT",
    "UID:evt-5@sample",
    "SUMMARY:Old essay - Due",
    "DTSTART:20261001T140000Z",
    "END:VEVENT",
    "BEGIN:VEVENT",
    "UID:evt-6@sample",
    "SUMMARY:Far future project - Due",
    "DTSTART:20270601T140000Z",
    "END:VEVENT",
    "END:VCALENDAR",
    "",
])


def items():
    return cf.events_to_assignments(cf.parse_ics(SAMPLE_ICS), now=NOW)


class ParseTests(unittest.TestCase):
    def test_keeps_upcoming_deadlines_only(self):
        titles = [i["title"] for i in items()]
        self.assertEqual(titles, ["Reading response", "Problem Set 5", "Case Memo 3"])

    def test_title_suffix_removed_and_course_from_location(self):
        memo = items()[-1]
        self.assertEqual(memo["title"], "Case Memo 3")
        self.assertEqual(memo["course"], "FIN-UB 999 Sample Finance")

    def test_utc_converted_to_new_york(self):
        ps = [i for i in items() if i["title"] == "Problem Set 5"][0]
        self.assertEqual(ps["due_at"], "2026-12-09T23:59:00-05:00")
        self.assertTrue(ps["time_provided"])

    def test_tzid_time_kept_local(self):
        memo = items()[-1]
        self.assertEqual(memo["due_at"], "2026-12-11T23:59:00-05:00")

    def test_date_only_event_has_no_invented_time(self):
        # Teammate review (Dec 6): a date-only event must not be shown as 11:59 PM.
        reading = items()[0]
        self.assertFalse(reading["time_provided"])
        self.assertEqual(reading["due_at"], "2026-12-08T00:00:00-05:00")
        self.assertNotIn("23:59", reading["due_at"])
        self.assertEqual(reading["course"], "Course not named")

    def test_timed_events_keep_time_provided(self):
        for item in items()[1:]:
            self.assertTrue(item["time_provided"])

    def test_date_only_event_kept_through_the_end_of_its_day(self):
        same_day = cf.events_to_assignments(cf.parse_ics(SAMPLE_ICS), now=dt.datetime(2026, 12, 10, 20, 0, tzinfo=dt.timezone.utc))
        self.assertIn("Reading response", [i["title"] for i in same_day])

    def test_description_unescaped_unfolded_and_html_stripped(self):
        memo = items()[-1]
        self.assertIn("Write a 3-page memo, include a DCF.", memo["description"])
        self.assertIn("Submit one PDF; no late work.", memo["description"])
        self.assertNotIn("<p>", memo["description"])

    def test_only_https_links_kept(self):
        self.assertTrue(items()[-1]["url"].startswith("https://"))

    def test_ids_are_stable(self):
        self.assertEqual([i["id"] for i in items()], [i["id"] for i in items()])

    def test_not_a_calendar_rejected(self):
        with self.assertRaises(cf.CalendarError):
            cf.parse_ics("hello")


class FeedTests(unittest.TestCase):
    def test_missing_url_explains_setup(self):
        with self.assertRaises(cf.CalendarError) as ctx:
            cf.fetch_feed("")
        self.assertIn("secrets.env", str(ctx.exception))

    def test_http_rejected(self):
        with self.assertRaises(cf.CalendarError):
            cf.fetch_feed("http://example.edu/feed.ics")

    def test_webcal_converted(self):
        with patch.dict(os.environ, {cf.FEED_ENV: "webcal://example.edu/feed.ics?token=x"}):
            self.assertEqual(cf.feed_url(), "https://example.edu/feed.ics?token=x")

    def test_fetch_uses_opener(self):
        opener = MagicMock(return_value=io.BytesIO(SAMPLE_ICS.encode()))
        self.assertIn("BEGIN:VCALENDAR", cf.fetch_feed("https://example.edu/f.ics", opener=opener))

    def test_network_error_does_not_echo_url(self):
        secret = "https://example.edu/feed.ics?token=SECRET123"
        opener = MagicMock(side_effect=OSError("boom " + secret))
        with self.assertRaises(cf.CalendarError) as ctx:
            cf.fetch_feed(secret, opener=opener)
        self.assertNotIn("SECRET123", str(ctx.exception))


def fake_client(labels):
    client = MagicMock()
    msg = MagicMock()
    msg.content = [MagicMock(text=json.dumps({"labels": labels}))]
    client.messages.create.return_value = msg
    return client


class LabelTests(unittest.TestCase):
    def test_no_key_leaves_items_unlabeled(self):
        with patch.dict(os.environ, {}, clear=True):
            labels, ready = cf.label_items(items(), {})
        self.assertEqual(labels, {})
        self.assertFalse(ready)

    def test_labels_validated(self):
        its = items()
        client = fake_client([
            {"id": its[0]["id"], "effort": "light", "reason": "Short response."},
            {"id": its[1]["id"], "effort": "enormous", "reason": "x"},
            {"id": "not-asked-for", "effort": "heavy", "reason": "injected"},
        ])
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test"}), \
             patch.object(cf._assignments, "Anthropic", return_value=client):
            labels, ready = cf.label_items(its, {})
        self.assertTrue(ready)
        self.assertEqual(labels[its[0]["id"]]["effort"], "light")
        self.assertEqual(labels[its[1]["id"]]["effort"], "unknown")
        self.assertNotIn("not-asked-for", labels)

    def test_cached_labels_not_repaid(self):
        its = items()
        cached = {i["id"]: {"effort": "medium", "reason": "cached"} for i in its}
        client = fake_client([])
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test"}), \
             patch.object(cf._assignments, "Anthropic", return_value=client):
            labels, _ = cf.label_items(its, cached)
        client.messages.create.assert_not_called()
        self.assertEqual(len(labels), 3)

    def test_bad_model_output_keeps_calendar(self):
        client = MagicMock()
        client.messages.create.return_value = MagicMock(content=[MagicMock(text="not json")])
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test"}), \
             patch.object(cf._assignments, "Anthropic", return_value=client):
            labels, _ = cf.label_items(items(), {})
        self.assertEqual(labels, {})


class EndpointTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {"ACADEMIC_ASSISTANT_DATA_DIR": self.temp.name,
                                           cf.FEED_ENV: "https://example.edu/feed.ics?token=SECRET123"})
        self.env.start()
        os.environ.pop("ANTHROPIC_API_KEY", None)
        from academic_assistant.web import LocalServer
        self.server = LocalServer(("127.0.0.1", 0))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.address = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.env.stop()
        self.temp.cleanup()

    def call(self, path, body=None, token=True):
        from urllib.request import Request, urlopen
        from urllib.error import HTTPError
        headers = {"Content-Type": "application/json"}
        if token:
            headers["X-App-Token"] = self.server.token
        data = None if body is None else json.dumps(body).encode()
        try:
            resp = urlopen(Request(self.address + path, data=data, headers=headers), timeout=5)
        except HTTPError as e:
            resp = e
        raw = resp.read().decode()
        return resp.status, json.loads(raw), raw

    def test_library_recovers_classes_from_older_saved_calendar(self):
        # A calendar cache written before class tracking existed must still list classes.
        real = cf.events_to_assignments
        with patch.object(cf, "events_to_assignments", side_effect=lambda ev, now=None: real(ev, now=NOW)):
            cf.import_calendar(SAMPLE_ICS, "file")
        self.assertTrue(cf.load_cache().get("items"))
        courses = self.call("/api/library")[1]["all_courses"]
        self.assertTrue(courses)

    def test_calendar_requires_token(self):
        status, _, _ = self.call("/api/calendar", token=False)
        self.assertEqual(status, 403)

    def test_import_file_then_view_without_secret(self):
        real = cf.events_to_assignments
        with patch.object(cf, "events_to_assignments", side_effect=lambda ev, now=None: real(ev, now=NOW)):
            status, value, raw = self.call("/api/calendar/import", {"ics_text": SAMPLE_ICS})
        self.assertEqual(status, 200)
        self.assertEqual(len(value["items"]), 0)
        courses=self.call("/api/library")[1]["all_courses"]
        self.call("/api/semester",{"courses":[c["id"] for c in courses]})
        value=self.call("/api/calendar")[1]
        self.assertEqual(len(value["items"]),3)
        self.assertTrue(value["connected"])
        self.assertFalse(value["ai_ready"])
        self.assertEqual(value["items"][0]["effort"], "unlabeled")
        self.assertNotIn("SECRET123", raw)
        status, value, raw = self.call("/api/calendar")
        self.assertEqual(len(value["items"]), 3)
        self.assertNotIn("SECRET123", raw)
        with open(os.path.join(self.temp.name, "calendar_cache.json"), encoding="utf-8") as handle:
            cache = handle.read()
        self.assertNotIn("SECRET123", cache)

    def _import_sample(self):
        """Import the sample calendar and select its classes for this semester
        (the student workspace only shows selected classes)."""
        real = cf.events_to_assignments
        with patch.object(cf, "events_to_assignments", side_effect=lambda ev, now=None: real(ev, now=NOW)):
            result = self.call("/api/calendar/import", {"ics_text": SAMPLE_ICS})
        courses = self.call("/api/library")[1]["all_courses"]
        self.call("/api/semester", {"courses": [c["id"] for c in courses]})
        status, value, raw = self.call("/api/calendar")
        return result[0], value, raw

    def test_import_never_calls_claude_even_with_a_key(self):
        # Teammate review (Dec 6): importing must stay separate from AI estimates.
        client = fake_client([])
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test"}), \
             patch.object(cf._assignments, "Anthropic", return_value=client):
            status, value, _ = self._import_sample()
        self.assertEqual(status, 200)
        client.messages.create.assert_not_called()
        self.assertEqual(value["unlabeled_count"], 3)
        self.assertTrue(all(i["effort"] == "unlabeled" for i in value["items"]))

    def test_estimate_requires_explicit_call_and_a_key(self):
        self._import_sample()
        status, value, _ = self.call("/api/calendar/estimate", {})
        self.assertEqual(status, 400)
        self.assertIn("API key", value["error"])

    def test_estimate_before_import_explains(self):
        status, value, _ = self.call("/api/calendar/estimate", {})
        self.assertEqual(status, 400)
        self.assertIn("Import your calendar first", value["error"])

    def test_estimate_labels_then_resync_keeps_labels_without_new_calls(self):
        _, imported, _ = self._import_sample()
        ids = [i["id"] for i in imported["items"]]
        client = fake_client([{"id": i, "effort": "medium", "reason": "Test."} for i in ids])
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test"}), \
             patch.object(cf._assignments, "Anthropic", return_value=client):
            status, value, _ = self.call("/api/calendar/estimate", {})
            self.assertEqual(status, 200)
            self.assertEqual(value["unlabeled_count"], 0)
            self.assertEqual(client.messages.create.call_count, 1)
            _, again, _ = self._import_sample()
            self.assertEqual(client.messages.create.call_count, 1)
        self.assertEqual(again["unlabeled_count"], 0)
        self.assertTrue(all(i["effort"] == "medium" for i in again["items"]))

    def test_import_rejects_non_calendar(self):
        status, value, _ = self.call("/api/calendar/import", {"ics_text": "hello"})
        self.assertEqual(status, 400)
        self.assertIn(".ics", value["error"])

    def test_sync_network_failure_is_friendly(self):
        with patch.object(cf, "urlopen", side_effect=OSError("down")):
            status, value, raw = self.call("/api/calendar/sync", {})
        self.assertEqual(status, 400)
        self.assertIn("Couldn't reach", value["error"])
        self.assertNotIn("SECRET123", raw)


if __name__ == "__main__":
    unittest.main()

