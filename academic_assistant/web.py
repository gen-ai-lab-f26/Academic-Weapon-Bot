"""Loopback dashboard. Explicit cloud study calls; local library and optional Drive sync."""
import argparse
import hmac
import json
import re
import secrets
import threading
import webbrowser
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from .profile import USES, GOALS, STYLES, data_directory, load_profile, save_profile, load_secrets
from .workflow import TOOLS, plan_request, verify_deadline
from .assignments import analyze_assignments, _BODY_LIMIT as _ASSIGN_LIMIT
from . import calendar_feed, materials, tutor, drive_sync, onboarding, providers, google_connection, course_import, course_health, study_coach, notifications, hosted_reminders, student_reminders
_ICS_LIMIT = 3_200_000

STATIC = Path(__file__).parent / "static"

def student_calendar(value=None):
    value=dict(calendar_feed.view() if value is None else value)
    all_courses=materials.library()['all_courses']
    included={c['name'].strip().casefold() for c in all_courses if c.get('active',True)}
    items=list(value.get('items',[]))
    reports=course_import.saved_reports()
    value['content_imported']=sum(len(r.get('saved',[])) for r in reports)
    for report in reports:
        for item in report.get('dates',[]):
            same=[x for x in items if x['title'].casefold()==item['title'].casefold() and x['course'].casefold()==item['course'].casefold()]
            if any(x['due_at']==item['due_at'] for x in same):continue
            if same:
                item=dict(item,deadline_conflict=True)
                for x in same:x['deadline_conflict']=True
            items.append(item)
    items.sort(key=lambda i:i['due_at'])
    profile=load_profile()
    items=[dict(i,emphasis=course_health.calendar_emphasis(i,profile)) for i in items]
    value['unselected_items']=sum((i.get('course','').strip().casefold() if i.get('course')!='Course not named' else 'unassigned calendar items') not in included for i in items)
    completed=set(notifications.status()['completed'])
    items=[dict(i,notification_key=notifications.event_key(i),completed=notifications.event_key(i) in completed) for i in items]
    value['items']=[i for i in items if (i.get('course','').strip().casefold() if i.get('course')!='Course not named' else 'unassigned calendar items') in included]
    return value


def saved_courses():
    root = data_directory()
    courses = root / "brightspace" / "courses"
    if root not in courses.resolve().parents:
        raise ValueError("Invalid course storage location")
    result = []
    for path in sorted(courses.glob("*/homepage.json")):
        if not path.parent.name.isdigit() or root not in path.resolve().parents or path.stat().st_size > 4000000:
            continue
        try:
            record = json.loads(path.read_text())
            if not isinstance(record, dict):
                continue
            result.append({"course_id": path.parent.name, "title": str(record.get("page_title", "Saved course"))[:200],
                           "retrieved_at": record.get("retrieved_at"), "coverage": record.get("coverage", "unknown"),
                           "text_truncated": bool(record.get("text_truncated")),
                           "source_url": "https://brightspace.nyu.edu/d2l/home/" + path.parent.name})
        except (ValueError, OSError):
            continue
    return result

def deadline_demo(case):
    if case not in ("conflict", "agreement", "missing"):
        raise ValueError("Choose a listed sample case")
    base = {"assignment_id": "fictional-finance-case", "source_id": "sample-syllabus",
            "source_title": "Syllabus", "source_location": "fictional://syllabus#page=3",
            "locator": "Page 3 · Assessment schedule", "excerpt": "Finance case is due December 8, 2026 at 5:00 PM Eastern.",
            "due_at": "2026-12-08T17:00:00-05:00", "retrieved_at": "2026-12-01T12:00:00Z"}
    matching = case == "agreement"
    records = [] if case == "missing" else [base, dict(base,
        source_id="sample-assignment", source_title="Brightspace assignment",
        source_location="fictional://assignment", locator="Finance case · Due date field",
        excerpt="Due December 8, 2026 at 5:00 PM Eastern." if matching else "Due December 9, 2026 at 4:00 PM Eastern.",
        due_at="2026-12-08T22:00:00Z" if matching else "2026-12-09T16:00:00-05:00")]
    result = verify_deadline(records, now=datetime(2026, 12, 1, 15, tzinfo=timezone.utc))
    result["fictional"] = True
    result["case"] = case
    return result

class LocalServer(ThreadingHTTPServer):
    daemon_threads = True
    def __init__(self, address):
        self.token = secrets.token_urlsafe(32)
        super().__init__(address, Handler)

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # Never log student questions or API payloads.

    def send_data(self, status, value, mime="application/json"):
        content = json.dumps(value).encode() if mime == "application/json" else value
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.end_headers()
        self.wfile.write(content)

    def allowed(self, api=False):
        port = self.server.server_port
        allowed = {f"127.0.0.1:{port}", f"localhost:{port}"}
        host = self.headers.get("Host", "")
        origin = self.headers.get("Origin")
        if host not in allowed or (origin and origin not in {"http://" + h for h in allowed}):
            self.send_data(403, {"error": "Use the local dashboard address."})
            return False
        if api and not hmac.compare_digest(self.headers.get("X-App-Token", ""), self.server.token):
            self.send_data(403, {"error": "Open the local dashboard to access your data."})
            return False
        return True

    def do_GET(self):
        path = urlsplit(self.path).path
        if not self.allowed(api=path.startswith("/api/")):
            return
        try:
            if path == "/api/state":
                self.send_data(200, {"profile": load_profile(), "uses": USES, "goals": GOALS, "styles": STYLES,
                                     "notifications":notifications.status(),"tools": TOOLS, "courses": saved_courses(), "onboarding": onboarding.status(), "providers":providers.available(),"provider_connections":providers.connection_status(),"ai_preferences":providers.ai_preferences()})
            elif path == "/api/library":
                lib=materials.library()
                if not lib['all_courses']:
                    # A calendar saved before classes were tracked still lists the student's classes.
                    items=calendar_feed.load_cache().get('items',[])
                    if items:
                        materials.calendar_courses(items);lib=materials.library()
                self.send_data(200, {**lib, "drive": onboarding.drive_setup_status()})
            elif path == "/api/notifications/status":
                self.send_data(200,notifications.status())
            elif path == "/api/usage":
                self.send_data(200, providers.usage_summary())
            elif path == "/api/import/status":
                self.send_data(200,{**course_import.status(),'saved_reports':course_import.saved_reports()})
            elif path == "/api/google/status":
                self.send_data(200,google_connection.status())
            elif path == "/api/calendar":
                self.send_data(200, student_calendar())
            elif path in ("/hand-connection.webp","/hands-cutout.webp","/hands-cobalt.webp","/course-swirl.webp","/halftone-clouds.webp","/card-water.webp","/card-forest.webp","/card-architecture.webp","/card-mountain.webp","/card-dunes.webp","/card-moon.webp","/card-ice.webp"):
                self.send_data(200,(STATIC / path.lstrip("/")).read_bytes(),"image/webp")
            elif path in ("/", "/app.js", "/bs_sync.js", "/study_tools.js", "/style.css", "/glass.css", "/motion.css", "/motion.js", "/atmosphere.css", "/cobalt.css", "/survey.css", "/survey-motion.js", "/refined.css"):
                name, mime = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"), "/bs_sync.js": ("bs_sync.js", "text/javascript"), "/study_tools.js": ("study_tools.js", "text/javascript"), "/style.css": ("style.css", "text/css"), "/glass.css": ("glass.css", "text/css"), "/motion.css": ("motion.css", "text/css"), "/motion.js": ("motion.js", "text/javascript"), "/atmosphere.css": ("atmosphere.css", "text/css"), "/cobalt.css": ("cobalt.css", "text/css"), "/refined.css": ("refined.css", "text/css"), "/survey.css": ("survey.css", "text/css"), "/survey-motion.js": ("survey-motion.js", "text/javascript")}[path]
                content = (STATIC / name).read_text().replace("APP_TOKEN_PLACEHOLDER", self.server.token)
                self.send_data(200, content.encode(), mime)
            else:
                self.send_data(404, {"error": "Page not found"})
        except (ValueError, OSError):
            self.send_data(400, {"error": "Local data could not be read. Check your data-directory settings or rerun setup."})

    def do_POST(self):
        if not self.allowed(api=True):
            return
        try:
            path = urlsplit(self.path).path
            is_assignments = path == "/api/assignments"
            limit = 30000000 if path in ("/api/import/file","/api/brightspace/item") else _ICS_LIMIT if path == "/api/calendar/import" else 850000 if path == "/api/material" else _ASSIGN_LIMIT if is_assignments else 16384
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > limit:
                raise ValueError("Request is empty or too large")
            if self.headers.get_content_type() != "application/json":
                raise ValueError("Expected JSON")
            value = json.loads(self.rfile.read(length))
            if not isinstance(value, dict):
                raise ValueError("Expected a JSON object")
            if path in ("/api/assignments","/api/calendar/effort") and not providers.ai_preferences()["enabled"]:raise ValueError("AI is switched off on this Mac.")
            if path == "/api/brightspace/item":
                try:self.send_data(200,course_import.import_brightspace_item(value))
                except (course_import.ImportError,ValueError) as exc:self.send_data(400,{'error':str(exc)})
            elif path == "/api/import/file":
                import base64
                try:
                    data=base64.b64decode(value.get('data',''),validate=True)
                    self.send_data(200,course_import.import_local_files(value.get('course_id'),value.get('filename'),data))
                except (course_import.ImportError,ValueError) as exc:
                    self.send_data(400,{'error':str(exc) if isinstance(exc,course_import.ImportError) else 'The file upload was invalid.'})
            elif path == '/api/benchmark':
                # Evaluation run for the course write-up; spends API credit, so it needs explicit consent.
                from . import benchmark
                name=str(value.get('spec',''))
                spec=Path(__file__).resolve().parent.parent/'benchmarks'/name
                if value.get('consent') is not True or not re.fullmatch(r'[a-z0-9_]+\.json',name) or not spec.is_file():
                    self.send_data(400,{'error':'Choose a benchmark file and confirm it may use API credit.'})
                else:
                    conds=[c for c in (value.get('conditions') or []) if c in ('plain_no_files','plain_all_files','academic_weapon')]
                    rows=benchmark.run(str(spec),*( [tuple(conds)] if conds else []))
                    self.send_data(200,{'summary':benchmark.summary(rows),'rows':rows})
            elif path == '/api/ai/preferences':
                self.send_data(200,providers.ai_preferences(value.get('enabled')))
            elif path == '/api/course/health':
                self.send_data(200,course_health.inspect(value.get('course_id')))
            elif path == '/api/material/category':
                self.send_data(200,materials.recategorize(value.get('id'),value.get('kind')))
            elif path == "/api/import/action":
                try:self.send_data(200,course_import.command(value.get('action'),value.get('courses')))
                except course_import.ImportError as exc:self.send_data(400,{'error':str(exc)})
            elif path == "/api/google/configure":
                try:self.send_data(200,google_connection.configure(value.get('credentials')))
                except google_connection.GoogleError as exc:self.send_data(400,{'error':str(exc)})
            elif path == "/api/google/connect":
                try:self.send_data(200,google_connection.begin())
                except google_connection.GoogleError as exc:self.send_data(400,{'error':str(exc)})
            elif path == "/api/google/disconnect":
                self.send_data(200,google_connection.disconnect())
            elif path == "/api/semester":
                self.send_data(200,materials.select_semester(value.get('courses')))
            elif path == "/api/provider/configure":
                try:
                    result=providers.configure(value.get('provider'),value.get('key'),value.get('model'))
                    providers.label_connection(value.get('provider'),value.get('billing_label') or 'Owner not specified')
                    self.send_data(200,{'providers':result,'connections':providers.connection_status()})
                except providers.ProviderError as exc:self.send_data(400,{'error':str(exc)})
            elif path == "/api/research":
                try:
                    load_secrets()
                    result=providers.web_search(value.get('query'),value.get('provider','claude'),value.get('consent'))
                    if value.get('course_id'):
                        thread=materials.thread(value.get('thread_id'),value['course_id'])
                        thread=materials.save_turn(thread,'Public web research: '+value['query'],result)
                        result.update(thread_id=thread['id'],messages=thread['messages'])
                    self.send_data(200,result)
                except providers.ProviderError as exc:self.send_data(400,{'error':str(exc)})
            elif path == "/api/onboarding":
                try:self.send_data(200,onboarding.save(value.get('step'),value.get('complete') is True))
                except onboarding.SetupError as exc:self.send_data(400,{'error':str(exc)})
            elif path == "/api/onboarding/sample-calendar":
                content=(Path(__file__).parent.parent/'samples'/'sample-brightspace-calendar.ics').read_text()
                result=calendar_feed.import_calendar(content,'sample',estimate_effort=False)
                materials.calendar_courses(result['items'])
                self.send_data(200,student_calendar(result))
            elif path == "/api/onboarding/sample-notes":
                course=materials.add_course('FIN-UB 103 Sample Corporate Finance',selected=False)
                content=(Path(__file__).parent.parent/'samples'/'sample-finance-notes.md').read_text()
                materials.add_material(course['id'],'Invented finance practice notes',content,'lecture','manual','sample-finance-notes')
                self.send_data(200,{'saved':True,'message':'Sample notes saved. Include the sample class explicitly in Classes this semester to use it.'})
            elif path == "/api/connect/calendar":
                try:self.send_data(200,student_calendar(onboarding.connect_calendar(value.get('link'))))
                except onboarding.SetupError as exc:self.send_data(400,{'error':str(exc)})
            elif path == "/api/connect/drive":
                try:self.send_data(200,onboarding.configure_drive_folder(value.get('folder')))
                except onboarding.SetupError as exc:self.send_data(400,{'error':str(exc)})
            elif path == "/api/course":
                self.send_data(200, materials.add_course(value.get("name"),selected=True))
            elif path == "/api/material":
                doc=materials.add_material(value.get("course_id"),value.get("title"),value.get("text"),value.get("kind","lecture"))
                self.send_data(200, {k:v for k,v in doc.items() if k!='text'})
            elif path == "/api/material/read":
                self.send_data(200, materials.get_material(value.get("id")))
            elif path == "/api/material/delete":
                materials.delete_material(value.get("id"));self.send_data(200,{"deleted":True})
            elif path == "/api/thread":
                self.send_data(200, materials.thread(value.get("id"),value.get("course_id")))
            elif path == "/api/sources/search":
                self.send_data(200,materials.source_search(value.get("course_id"),value.get("question")))
            elif path == "/api/learning":
                self.send_data(200,study_coach.learning_record(value.get('course_id'),value.get('action','read'),value.get('entry'),key=value.get('id')))
            elif path == "/api/source-updates":
                self.send_data(200,{'updates':study_coach.source_updates(value.get('course_id'))})
            elif path == "/api/notifications/student/prepare":
                self.send_data(200,student_reminders.prepare())
            elif path == "/api/notifications/student/connect":
                result=student_reminders.connect(value.get('url'))
                student_reminders.push(student_calendar(),force=True)
                self.send_data(200,result)
            elif path == "/api/notifications/student/sync":
                self.send_data(200,student_reminders.push(student_calendar(),force=True))
            elif path == "/api/notifications/student/status":
                self.send_data(200,student_reminders.refresh())
            elif path == "/api/notifications/student/test":
                self.send_data(200,student_reminders.test(student_calendar(),value.get('consent')))
            elif path == "/api/notifications/student/disconnect":
                self.send_data(200,student_reminders.disconnect())
            elif path == "/api/notifications/preferences":
                previous=notifications.preferences()
                saved=notifications.preferences(value)
                try:hosted_reminders.push(student_calendar(),force=True,reactivate=saved['enabled'] and not previous['enabled'])
                except hosted_reminders.HostedError:pass
                try:student_reminders.push(student_calendar(),force=True,reactivate=saved['enabled'] and not previous['enabled'])
                except student_reminders.StudentReminderError:pass
                self.send_data(200,saved)
            elif path == "/api/notifications/completed":
                saved=notifications.complete(value.get('key'),value.get('done'))
                try:hosted_reminders.push(student_calendar(),force=True)
                except hosted_reminders.HostedError:pass
                try:student_reminders.push(student_calendar(),force=True)
                except student_reminders.StudentReminderError:pass
                self.send_data(200,saved)
            elif path == "/api/notifications/hosted/packet":
                self.send_data(200,hosted_reminders.bridge_packet(value.get('action'),value.get('body'),student_calendar()))
            elif path == "/api/notifications/hosted/result":
                self.send_data(200,hosted_reminders.bridge_result(value.get('id'),value.get('result'),value.get('error')))
            elif path == "/api/notifications/hosted/connect":
                self.send_data(200,hosted_reminders.connect())
            elif path == "/api/notifications/hosted/verify":
                self.send_data(200,hosted_reminders.verify(value.get('code'),student_calendar()))
            elif path == "/api/notifications/hosted/sync":
                self.send_data(200,hosted_reminders.push(student_calendar(),force=True))
            elif path == "/api/notifications/hosted/status":
                self.send_data(200,hosted_reminders.refresh())
            elif path == "/api/notifications/hosted/test":
                self.send_data(200,hosted_reminders.test(value.get('consent'),value.get('delay_seconds',0),value.get('request_id')))
            elif path == "/api/notifications/practice-delete":
                self.send_data(200,notifications.delete_practice(value.get("course_id"),value.get("id")))
            elif path == "/api/notifications/practice":
                self.send_data(200,notifications.record_practice(value.get('course_id'),value.get('correct'),value.get('total'),value.get('topic'),value.get('next_step')))
            elif path in ("/api/notifications/preview","/api/notifications/test"):
                calendar=student_calendar()
                report=notifications.sample_report() if value.get('sample') is True else notifications.build_report(calendar['items'],calendar.get('synced_at'))
                if path.endswith('/test'):
                    if notifications.preferences()['delivery'] in ('hosted','student'):raise ValueError('Use the selected remote scheduler test action.')
                    if value.get('consent') is not True:raise ValueError('Confirm sending a test email first.')
                    if value.get('sample') is True:raise ValueError('Test emails use your saved report, not the fictional design sample.')
                    self.send_data(200,notifications.deliver(report,'test:'+datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M')))
                else:self.send_data(200,{'report':{k:v for k,v in report.items() if k!='preferences'}})
            elif path == "/api/chat":
                try:
                    load_secrets()
                    result=tutor.chat(value.get("course_id"),value.get("question"),value.get("mode","auto"),value.get("thread_id"),value.get("consent"),provider=value.get("provider","claude"),assignment_title=value.get("assignment_title"),study_tool=value.get('study_tool'))
                    self.send_data(200,result)
                except tutor.TutorError as exc:
                    self.send_data(400,{"error":str(exc)})
            elif path == "/api/drive/sync":
                try:self.send_data(200,drive_sync.sync())
                except drive_sync.DriveError as exc:self.send_data(400,{"error":str(exc)})
            elif path == "/api/calendar/effort":
                if value.get("consent") is not True:
                    raise ValueError("AI processing must be explicitly selected")
                if not calendar_feed.view()['ai_ready']:
                    self.send_data(400,{"error":"Configure a Claude API key locally and install anthropic to estimate effort. Calendar import works without AI."})
                    return
                cache=calendar_feed.load_cache()
                cache['labels'],_=calendar_feed.label_items(cache.get('items',[]),cache.get('labels',{}))
                calendar_feed._save_cache(cache)
                self.send_data(200,student_calendar(calendar_feed.view(cache)))
            elif path == "/api/profile":
                profile = save_profile(value.get("main_uses"), value.get("semester_goals"), value.get("study_style"))
                self.send_data(200, {"profile": profile})
            elif path == "/api/plan":
                question = value.get("question")
                if not isinstance(question, str) or len(question) > 2000:
                    raise ValueError("Enter a question up to 2,000 characters")
                self.send_data(200, plan_request(question))
            elif path == "/api/deadline-demo":
                self.send_data(200, deadline_demo(value.get("case")))
            elif path == "/api/assignments":
                assignment_text = value.get("assignment_text", "")
                if not isinstance(assignment_text, str) or not assignment_text.strip():
                    raise ValueError("Paste your assignment description to continue.")
                syllabus_text = value.get("syllabus_text", "") or ""
                notes_text = value.get("notes_text", "") or ""
                if not isinstance(syllabus_text, str) or not isinstance(notes_text, str):
                    raise ValueError("Syllabus and notes must be text.")
                try:
                    result = analyze_assignments(assignment_text, syllabus_text, notes_text)
                except KeyError as exc:
                    self.send_data(400, {"error": str(exc)})
                    return
                self.send_data(200, result)
            elif path in ("/api/calendar/sync", "/api/calendar/import", "/api/calendar/estimate"):
                try:
                    if path == "/api/calendar/estimate":
                        try:
                            load_secrets()
                        except (ValueError, OSError):
                            pass
                        result = calendar_feed.estimate_effort()
                    elif path == "/api/calendar/sync":
                        try:
                            load_secrets()  # pick up a link added after the server started
                        except (ValueError, OSError):
                            pass
                        result = calendar_feed.sync_feed(estimate_effort=False)
                    else:
                        ics_text = value.get("ics_text")
                        if not isinstance(ics_text, str) or not ics_text.strip():
                            raise calendar_feed.CalendarError("Choose an .ics calendar file to upload.")
                        result = calendar_feed.import_calendar(ics_text, "file", estimate_effort=False)
                except calendar_feed.CalendarError as exc:
                    self.send_data(400, {"error": str(exc)})
                    return
                materials.calendar_courses(result.get("items",[]))
                self.send_data(200, student_calendar(result))
            else:
                self.send_data(404, {"error": "Action not found"})
        except hosted_reminders.HostedError as exc:
            self.send_data(400,{"error":str(exc)})
        except (ValueError, TypeError, OSError):
            self.send_data(400, {"error": "Check your choices and try again. Set up your profile before previewing a workflow."})

def main():
    parser = argparse.ArgumentParser(description="Start your local Academic Weapon dashboard")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("Choose a port from 1 to 65535")
    try:
        load_secrets()
    except (ValueError, OSError):
        pass  # Missing or inaccessible data directory is not fatal at startup.
    try:
        server = LocalServer(("127.0.0.1", args.port))
    except OSError:
        parser.exit(1, "Port unavailable. Try --port 8766.\n")
    stop=threading.Event()
    drive_sync.start_worker(stop)
    notifications.start_worker(stop,student_calendar)
    address = f"http://127.0.0.1:{server.server_port}"
    print("Dashboard:", address)
    print("Local profile and course data stay outside the repository. Calendar and transcript sync do not call AI. Study chat calls the selected Claude/OpenAI provider only with consent. Effort estimates use Claude when selected. Public web research requires its own consent.")
    print("Keep this Terminal open. Press Control+C to stop.")
    if not args.no_browser:
        threading.Timer(0.5, lambda: webbrowser.open(address)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        server.server_close()

if __name__ == "__main__":
    main()

