# Student workspace: run and evaluate this iteration

This branch builds on Daniel's PR #9 at d7e630250e464b764a5c2257d506279e487ddb3f. It is a reviewable integration, not a verified production release. Do not merge over Daniel's pending date-verification changes without reconciling and rerunning the combined tests.

## Five student areas

| Page | Purpose | Working implementation / limitation |
| --- | --- | --- |
| Home | Connection buttons and next step | Calendar and transcript connection/saved-time status; shortcuts; saved goals |
| Materials | Know what the assistant has | Per-class source counts, missing lecture/assignment/syllabus categories, saved time, source inspection, manual text import |
| Calendar | See upcoming dates across classes | Seven-day strip, class filter, agenda and optional effort labels; only events present in the feed, not a full course crawl |
| My goals | Initial setup and later changes | Existing three questions, final-save confirmation, warning before leaving unsaved edits |
| Study with me | Class projects and conversations | Local saved threads, explain/quiz/plan modes, profile reload, class-filtered lexical retrieval and source disclosures. Requires a local Claude key for actual AI answers |

Diagnostics and the legacy pasted-assignment analyzer remain under Prototype testing. They are not main student navigation.

## Run locally

From this branch, using your existing Python:

```bash
python3 -m academic_assistant.web
```

No extra package is required to open the UI, edit goals, save text materials or import a sample calendar. For cloud study answers, install the existing dependency in your project virtual environment:

```bash
python3 -m pip install anthropic
```

Set ANTHROPIC_API_KEY only in secrets.env in the existing private data folder, outside Git. On macOS the default folder is ~/Library/Application Support/AcademicWeapon. Do not put a real key in a command, screenshot, chat or repository. Daniel can keep using his own configured laptop for the AI demo. No real key was used in development tests of this iteration.

## Small test you can run now

1. Save the three goal questions. Edit a choice without saving and attempt to switch pages; confirm the warning. Complete Save, refresh and check the result.
2. In Calendar, import samples/sample-brightspace-calendar.ics. Confirm that the Home status says file imported, not a live Brightspace sync. Sync/import makes no AI call. Optional Estimate effort asks before sending assignment metadata to Claude.
3. In Materials select FIN-UB 103 Sample Corporate Finance, created from the sample calendar. Add samples/sample-finance-notes.md as a lecture document. These are invented notes, not professor evidence.
4. In Study with me choose that class. With a configured key, explicitly select cloud processing and ask: "Explain enterprise value using my notes." Open the returned citation and check the highlighted saved passage.
5. Ask about a topic missing from that class, e.g. "Explain neutron star collapse." Expect a missing-evidence response with zero model calls, not an astronomy answer from another class.
6. Choose Quiz me and discuss an answer. Open a new conversation, switch classes, return and select the saved conversation. Confirm history and class isolation.
7. Change your study style in My goals. Ask for a plan in the same class. Check whether the proposed practice adapts to it; this quality check requires actual use, not just automated tests.

## Dedicated Google Drive transcript folder — optional, one-time setup

This connector uses a service-account identity with access only to the folder you share with it. It does not sign in as you, impersonate you, or require access to all files in your personal Drive. The service account asks for the read-only API scope; its actual access is limited by the folder's sharing permissions. Sharing restrictions on NYU accounts may block this approach. A managed OAuth/Picker onboarding flow is not built.

1. Create a Google Cloud project and enable the Google Drive API. Create a service account with no project-wide role; no domain-wide delegation. Download its JSON key locally. This is sensitive credential material.
2. Move that JSON into the existing private data folder as drive_service_account.json, outside the checkout. Never upload it to GitHub or paste it in a chat.
3. Create a dedicated Drive folder named Academic Weapon Transcripts. Share only this folder with the service-account email as Viewer. Do not share your entire Drive.
4. Inside it, create one subfolder per class. For automatic matching, use the same class labels as the imported Brightspace calendar. Different labels appear as separate classes; automatic semantic class matching is not implemented. Put Google Docs transcripts or .txt/.md files inside those subfolders. Files directly in the root become General notes.
5. In your virtual environment install the optional connector dependencies:

```bash
python3 -m pip install google-auth requests
```

6. Configure the folder locally (replace the placeholder, not the credentials):

```bash
python3 -m academic_assistant.drive_sync --folder YOUR_DEDICATED_FOLDER_ID
```

7. Start/restart the app and check Materials. The connector checks on startup and then every five minutes while the app process remains open. Manual Check for new notes is a fallback. It does not run while the laptop/app is off. The browser refreshes library status every 30 seconds.

Coverage: root plus immediate class subfolders; Google Docs exported as plain text and text/Markdown files only. No nested subfolder recursion, PDFs, slides, spreadsheets, audio or Drive shortcuts. Limit 30 classes / 100 documents / 200,000 characters per document. Unsupported entries are counted. Over-limit or failed sync does not reconcile removals against an incomplete listing. Successful complete sync deactivates Drive documents removed from the folder so later retrieval stops using them. Existing chat history still contains previously quoted excerpts. Manual materials are not deleted by Drive sync.

This setup has been tested with mocked Google responses only. Live Google authorization, NYU sharing policy, background updates and revocation must be verified on a student's Mac before claiming the connector works for real users. Do not promise this is a no-setup connection.

Official implementation references:
- https://developers.google.com/workspace/drive/api/guides/search-files
- https://developers.google.com/workspace/drive/api/reference/rest/v3/files/export
- https://developers.google.com/identity/protocols/oauth2/service-account

## How study answers work

Each request reloads saved preferences. The backend retrieves at most six text passages from the selected class, using lexical matching over titles and text. Generic quiz/plan requests may use the first available passages from that class; this is explicitly incomplete coverage. Follow-up retrieval includes recent student questions. The model sees those passages, the current question, goals and recent conversation, not the full database or Drive credentials.

The model returns answer blocks with passage identifiers and quotations. The server withholds blocks that have no quote matching a supplied passage and exposes the inspected source text, line locator, source version and saved time. This is a quote-membership check, not proof that a claim is semantically entailed or that the quote is relevant. It does not guarantee no hallucinations. Course files remain untrusted data. The tutor must not infer missing due times or silently resolve conflicts. Existing legacy assignment date checks still need Daniel's fixes before final integration.

Cloud boundary: sending a study message with explicit consent sends the question, preferences, recent conversation text and retrieved excerpts to Claude and uses API credits. Calendar sync and Drive sync make no model calls. The older legacy analyzer still has its own explicit Analyze action. Histories and material text remain in the private local workspace file, not GitHub; local storage is not encryption. Provider retention/settings are separate.

## Fair usefulness test

Compare the prototype with a plain chat given the same documents and prompts. Use fixed tasks: identify upcoming assignments; find one lecture-only instruction; explain a concept with a traceable source; adapt a study plan to changed preferences; handle missing/wrong-class evidence. Record correctness, source relevance, time, manual steps and API cost. Separately measure initial connection/import setup time. Include 2–3 uncoached students outside the team. Record actual failures and retests, not just successful automated checks. Do not claim a gain from withholding notes from the baseline.

## Still missing

Live Mac/Drive/Claude validation; full Brightspace attachments and announcements; native Granola access; PDF/slide/spreadsheet parsing; relevance/semantic support verification; source-conflict resolution; notifications and scheduling; a hosted multi-user app with authentication. Calendar effort labels are workload estimates, not a student's personal priority. Goals currently personalize tutoring, not an automatic graded-importance algorithm. A future per-course importance control should be explicit and explainable.
