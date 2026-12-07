# Student workspace: run and evaluate this iteration

This branch builds on Daniel's PR #9 at d7e630250e464b764a5c2257d506279e487ddb3f. It is a reviewable integration, not a verified production release. Do not merge over Daniel's pending date-verification changes without reconciling and rerunning the combined tests.

## First opening: guided setup

The app now records setup completion separately from the saved profile. Existing Terminal preferences are prefilled but do not bypass the setup journey. The first incomplete setup opens at its saved step, starting with goals on a new installation:

1. **Your goals:** answer/save the three short preference questions.
2. **Brightspace:** open NYU Brightspace, find Calendar → Subscribe, copy the private calendar link, paste it into the masked field, and select Connect and import dates. The backend validates the NYU calendar URL, imports it, and writes the connection outside Git without returning the link to the browser. Calendar-file and invented-sample options are available; skipping is explicit and does not mark the connection as synced.
3. **Lecture notes:** if the app owner's Drive credentials are ready, the screen supplies the sharing address and a dedicated-folder field. If not, it says Drive is not ready on that computer and offers Continue or sample notes. Students are not sent to credential files or developer documentation as the primary flow. There is no completed Google OAuth sign-in flow in this prototype.
4. **Your classes:** inspect the classes found in calendar/notes and actual source coverage. Complete setup, including with explicitly missing connections if desired.

The calendar connection does not enumerate the complete semester roster or download syllabi, attached assignments, slides, grades or announcements. Classes without feed events may be absent. Home must not imply a full class import: cards separately show calendar entries, notes and syllabus availability, and explicitly flag full Brightspace-file import as unavailable.

## Main student navigation

| Page | Purpose |
| --- | --- |
| Home | My classes and source coverage first; My goals and Manage connections buttons; sync buttons; Calendar and Academic Weapon Chatbot shortcuts |
| Calendar | Seven-day strip, class filter, upcoming imported dates and optional consented effort estimates |
| Academic Weapon Chatbot | Free-form class conversation: the student asks what they need without choosing a mandatory quiz/plan mode |

Materials is now **Class information**, opened from a Home class card or the chatbot. My goals remains editable from Home but is not a main navigation tab. Diagnostics and the legacy analyzer stay in Prototype testing.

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

1. Open the app. Even if a profile already exists, incomplete setup should show Your goals first. Finish and save the three questions; confirm the next screen is Brightspace.
2. Follow the calendar instructions using your own private link, or choose Try the sample calendar. No AI call is made. A sample/file import is explicitly not a live account connection.
3. At Lecture notes, use invented sample notes if Drive is not configured. Confirm this does not claim Google Drive is connected. Continue to review the classes and missing coverage.
4. Open Home. Confirm the class cards show actual calendar/notes counts, with missing syllabus/full-import status. My goals and Manage connections are accessible here.
5. Open the sample Corporate Finance class in Academic Weapon Chatbot. With a configured key, explicitly consent and ask: "Explain enterprise value using my notes." Inspect a citation and its highlighted saved passage.
6. Ask a specific question absent from that class, e.g. "Explain neutron star collapse." Expect a missing-evidence response rather than another class's answer. Ask for a study plan or a quiz in your own words; no mode selection is required.
7. Refresh after setup completion. It should open Home. Change goals using the Home button and verify final Save persistence; unsaved edits warn before navigation. Open a saved conversation and check continuity.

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
