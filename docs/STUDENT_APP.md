# Functionality update: course import, Google sign-in and flexible chat

This draft now includes the following implementation for live evaluation. Automated tests are not proof that NYU grants access or that model answers are high quality.

## First live test: actual Brightspace course content

1. Stop the old server with Control+C. In the project folder, run the one-time installer:

```bash
bash "Install Browser Tools.command"
.venv/bin/python -m academic_assistant.web
```

The installer creates `.venv` if needed, installs Playwright and the PDF reader there, downloads Chromium and checks that its executable exists. It does not read keys/course data or authorize NYU access. It downloads software and may take a few minutes. Python 3.10+ is required; Office document fallbacks need no extra reader packages. AI provider setup is separate.

Always start this app using `.venv/bin/python` (the normal Mac launcher selects it when available). Starting with plain `python3` can use a different environment and report the browser tools missing even if they were installed in `.venv`.

To test a fresh local profile without changing your normal saved workspace:

```bash
ACADEMIC_ASSISTANT_DATA_DIR="$(mktemp -d /tmp/academic-weapon-test.XXXXXX)" .venv/bin/python -m academic_assistant.web --port 8766
```

The initial Brightspace panel checks the package before attempting sign-in and offers Browser setup steps/copyable installer command. Chromium download failures get separate setup guidance. Installing the browser does not establish that NYU permits course API access.

2. From Home choose Manage connections → Open NYU sign-in. Password and MFA entry take place only on NYU's normal sign-in page in a separate local browser. The browser profile is stored privately outside the checkout.
3. Return to the app and select Show my classes. Choose only the classes to import for this semester, then Import selected classes. The importer uses documented read-only enrollment, content and assignment routes with the student's existing session. Some Brightspace deployments require a separately approved API application: if NYU returns 401/403, no protection is bypassed and no successful import is claimed. This must be verified live on the student's Mac.
4. Review the report: accessible course content, syllabus files and assignment instructions/attachments are cached/extracted where supported. PDF/DOCX/PPTX/XLSX/plain text/HTML readers are supported. Scanned PDFs need OCR; audio/video/legacy formats and external links are not imported. Reports flag errors and partial extraction. No grades or student-submission endpoints are called and no coursework is changed.
5. Use Home → Classes this semester to exclude old/future classes and include only relevant labels. A calendar feed is not a full semester roster; do not infer semester membership solely from an event date. Class-name differences between feed, roster and Drive folders may need explicit selection/consistent labels; semantic class merging is not implemented.

Limits: at most 12 selected classes per job, 200 content topics/100 assignment folders per class, 20 MB per file, 100 MB per class/job, 500 MB raw-file cache and at least 500 MB disk free. Text extraction is capped at 200,000 characters, 100 PDF pages, 200 slides; spreadsheets use limited cached cell values without evaluating formulas. These limitations travel with the evidence; do not claim a complete import when some sources are inaccessible or truncated.

If API access is denied, a fallback in Class information accepts an ordinary downloaded course ZIP or supported document. ZIPs reject traversal/symlinks and oversized extraction. This imports extracted text locally and reports unsupported files; it is not a live sync or permission bypass. It is an explicit one-time fallback, not the desired automatic workflow. An NYU-approved integration may still be required for fully automatic access.

## Google Drive: normal account authorization

The existing limited shared-folder service account remains optional. A new desktop OAuth connection supports personal Google sign-in and token refresh. The app owner must first create a Google Cloud project, enable Google Drive API, configure OAuth consent/test users, create a Desktop app OAuth client and add its downloaded JSON using the owner setup control in the notes step. A Claude API key does not provide Google credentials. No Google Cloud project or real account connection was created by this development session.

Then the student chooses Connect Google account, completes the Google permission screen in the external browser and returns to paste the dedicated transcript-folder link. PKCE and a loopback callback with state validation protect the flow. Credentials/tokens remain private on the Mac; the client secret and access/refresh tokens are never returned to the app UI or committed. OAuth requests read-only Drive scope, which is broader than folder-only permission; the app explicitly explains that and imports only the selected folder. NYU Google policies or unapproved test-user settings may block authorization. Do not claim least-privilege folder-only OAuth access. The service-account alternative has only the folder access shared to its identity.

After a successful connection, the existing worker refreshes Google Docs/plain text in the root/immediate class subfolders every five minutes while the local process runs. No AI call is made during Drive sync. Live account authorization, refresh, revocation and NYU sharing policies still need tests.

## Flexible chat and provider choice

The student can select Claude or OpenAI models, with a local write-only key setup control. OpenAI uses the Responses API with store=false; Claude uses Messages. Model names can be overridden locally with OPENAI_MODEL / ANTHROPIC_MODEL. Defaults are gpt-4.1-mini and the existing Claude Haiku model. Availability and quality require actual API tests; no paid requests were made during development. This is API access to underlying models, not embedding ChatGPT/Claude's web apps, copying their project memories or charging a ChatGPT subscription.

For each message: reload preferences, retrieve selected-class passages, include recent conversation and generate a helpful response. Course-grounded blocks still require matching source quotations. Ordinary concept questions can receive clearly labeled General explanations without matching course passages; this is model knowledge, not professor guidance. Specific course dates/grades/instructions remain source-bound and must not be guessed. The new behavior intentionally supersedes the earlier blanket refusal for all missing retrieval. Quote matching is not semantic entailment verification.

The public web tool is a separate consented action. The student writes/approves a public query. Only that query goes to the selected provider's actual web-search tool—no local sources, profile or chat history. Results require actual provider-returned HTTPS citations. Errors or uncited output are not presented as successful searches. Provider/search charges may apply. Search results are labeled external and never treated as evidence of a private course deadline.

## Required live acceptance checks

- With one real NYU class: sign in, show roster, select the class, import its syllabus and at least one assignment file, and open the extracted citation in chat. Record exact successes/failures; do not upload private documents or session details to GitHub.
- Exclude a known next-semester class; verify it disappears from Home, Calendar and retrieval and stays excluded after re-sync.
- Authorize Drive and add/edit a Google Doc in the selected folder; verify local text changes after sync. Test revoked access and retained cached data honestly.
- Ask a normal conceptual question with no course match; expect a labeled general explanation. Ask for an unknown class deadline; expect no guessed date.
- Approve a public web query and inspect real citations. Decline consent and verify no search call.
- Compare against a plain chat with the same model/materials: lecture-to-assignment match, source relevance, changed-preference adaptation, setup time and ongoing manual steps. No superiority claim without measured results.

Official implementation references: https://docs.valence.desire2learn.com/res/enroll.html , https://docs.valence.desire2learn.com/res/content.html , https://docs.valence.desire2learn.com/res/dropbox.html , https://developers.google.com/identity/protocols/oauth2/native-app , https://developers.openai.com/api/docs/quickstart , https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool .

The earlier setup/library notes below remain background. Where they conflict with this update, use the implementation and acceptance checks above.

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

## Source health and AI connection clarity update

- Home categories now distinguish slides, transcripts, syllabus, assignments, readings and other files. Existing automatic imports are reclassified when displayed using saved text and names. Classification is a suggestion; use Class information to inspect a file and correct its category. An explicit correction is retained when that source is refreshed.
- The importer now checks Brightspace's separate course overview and attachment as well as its content table. It follows only permitted same-course direct file links and bounded embedded HTML links. A syllabus on an external host, in an inaccessible section, or without extractable text may still need manual upload. No claim is made that Jacobo's missing files have been recovered by this code change.
- Choose **Fix missing materials** on a class for actual saved counts and file-specific failures. Retry this class uses its prior report and local NYU session. If no prior report exists, use Manage connections → Brightspace → sign in → show classes → import it once. Upload a missing file is available from the same panel.
- **AI connection** has its own provider selector above the key field. It reports whether a key is configured on this Mac and whether the Claude dependency is installed. Saving a key does not verify credit or key ownership. Add a private account label for clarity; it is not verified identity. A masked browser field alone is not evidence of a saved key. GitHub cannot supply Daniel's credentials.
- Configure your own API account, or test on the teammate's already-configured Mac. Do not share keys through chat or the repository. An API key connects underlying models, not your consumer ChatGPT/Claude chats or subscription billing. Select a class and allow AI for the conversation before sending class excerpts. Public web search still has separate query consent.
- Google setup is guided within Manage connections → Lecture notes. Register a Desktop OAuth client in Google Cloud, enable Drive API, configure the consent screen and test users, download its JSON and select it only in the local app's private registration field. Then Connect Google account, authorize if permitted, and choose the dedicated folder. The permission scope is broader than one folder even though imports are folder-limited. Account holders must finish the actual Google setup; it is not completed by this update.
- Calendar exams and major projects/models receive labelled colour emphasis. Those suggestions do not establish grade weights. Exam actions open flexible exam prep; no provider call occurs until the student sends a consented message.
- **Understand this class with AI** prepares a class study brief using bounded representative syllabus/assignment/slide passages and the saved inventory. It does not imply exhaustive reading. See WORKFLOW.md for the current operational contract.

## Getting started without mystery buttons

Setup asks whether you want AI after source connections. You can decline and use the calendar and source library. To enable it later, open Academic Weapon Chatbot → AI setup & help. Choose Claude or OpenAI, use the linked official developer key page, check API billing/credit there, create a key, paste it only into the local private field and save. Saving a key does not verify credit or ownership. Your consumer chat subscription does not configure the prototype. A teammate's key stays on their own computer. AI on/off is a separate persistent switch; per-conversation consent is still required.

Importing selected Brightspace classes now saves that exact selection as the semester list. Calendar and Drive may discover labels but do not add them to Home/chat automatically. Existing users who never saved a semester selection see a review once: confirm the desired checkboxes and save. Excluded files are retained locally. Sample finance is an invented prototype class and requires explicit inclusion.

For missing syllabi, open Fix missing materials after retrying. Read the separate content, overview and assignment statuses. A class with assignment records but unavailable content has not been fully checked for slides/syllabus. Module descriptions and permitted internal links are now checked, up to 40 modules. External hosts, access restrictions and unsupported formats can still prevent import. No real missing-syllabus recovery has been verified by this update.
