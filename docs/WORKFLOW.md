# Academic Weapon: implemented workflow and tool contracts

This is the operational contract for the local student app. Source code, fictional tests and this document belong in GitHub. Real course content, calendars, profiles, conversations, credentials, import reports and browser sessions stay in the student's private data directory outside the checkout.

## First use and connections

1. Save priorities, semester goals and study preferences. These change teaching suggestions, never factual due dates or source accuracy.
2. Sign into NYU in the local course browser. The student enters password and MFA on NYU's pages. Discover accessible courses and select the current semester. Read-only import checks the content table of contents, visible/unlocked topics, the separate course overview and attachment, and assignment instructions/attachments. Calendar subscription is an independent source, not proof of a complete course repository.
3. Optionally connect Google Drive. An app owner must register a Google Desktop OAuth client once, enable Drive API and configure allowed test users. Google OAuth uses PKCE and a state-checked loopback callback. The read-only Drive scope is broader than one folder; disclose this before authorization. The importer restricts itself to the dedicated folder selected by the student. It checks for changes every five minutes while the app runs, not instantly. A service-account folder remains an alternative.
4. Review actual source coverage per class. A missing syllabus/slide category means **not identified in the saved files**, not that the professor did not post it. Students can inspect and correct categories. Corrections survive refreshing the same source.
5. Connect a Claude or OpenAI API key on the Mac where the app is running to enable model conversations. Repository access never transfers a teammate's credentials. A billing label is user-supplied, not verified ownership. Configured means a key/dependency is present, not that provider credit/model access has been verified.

## What matters in each class

The course workspace separates syllabus, lecture slides, lecture transcripts, assignments, personal notes, readings and other files. Automatic categories use file names, module locations and a bounded opening excerpt; they are editable suggestions.

For a class study brief, select bounded representative passages across syllabus, assignments, slides, transcripts and readings, rather than taking six passages from the first file. Supply the selected class name and its saved-file inventory to the tutor alongside the current student goals. The inventory gives titles/categories only; it does not prove the model read every document.

The tutor should:

- Identify topics, assignment requirements and professor callouts supported by the supplied passages.
- Ask which exam, assignment or concept the student wants to work on and adapt to their requested format.
- Separate actual professor statements from general explanations and newly generated practice.
- Identify unreviewed or missing sources and partial text extraction.
- Avoid invented exam scope, grade weights, deadlines or a claim that all course files have been reviewed.

This is a bounded source-review workflow, not an autonomous background analysis of every course. Building a brief sends the consented data to the selected model and uses API credit. Source import and repair diagnosis do not.

## Conversation workflow

1. Validate the active class and local thread; reload saved preferences.
2. Recognize an explicit missing-file/import maintenance request. Return local source counts, gaps and repair actions without an AI call. Do not claim the repair ran.
3. Retrieve up to eight relevant passages from the selected class (up to ten for the explicit assignment-preparation workflow below). For an explicit class study brief, balance source categories. There is no cross-class fallback. This is lexical retrieval, not an exhaustive semantic search.
4. Check selected-provider configuration and require explicit consent before sending question, goals, recent messages, class file inventory and relevant excerpts. Provider API billing is separate from consumer ChatGPT/Claude subscriptions.
5. Let the student converse naturally. Ordinary conceptual questions can receive clearly labelled general explanations even if local retrieval is empty. Exact course-specific dates, grades and professor requirements need course evidence. If absent, explain the gap instead of guessing.
6. Validate quoted evidence against the supplied passages. Unsupported course blocks are withheld. Exact quote matching does not establish that a claim logically follows or that the source is current.
7. Show the answer and expandable source passages with saved time/version and original source link where available. Save the class-scoped conversation locally.

## Tool contracts

| Tool | Inputs | Result and boundaries |
| --- | --- | --- |
| Course import | Local NYU session and selected course IDs | Supported readable sources, exact structured assignment dates, partial import report. GET only. No grades, submissions, locked/hidden items or external document hosts. Permission denials remain denials. |
| Source classification | Title, module location, opening text | Suggested category. Student corrections override the suggestion. Does not establish completeness. |
| Course diagnosis | Active class ID | Local counts, missing categories, per-file errors and repair actions. No AI/key required. |
| Retry one class | Student clicks Retry this class; a prior class import report | Queued read-only import using the local session. Re-login may be required. Actual results are reported; no guaranteed recovery. |
| Manual fallback | Student-selected supported document or bounded course ZIP | Local text extraction with explicit skips/limits; not a live sync. |
| Course retrieval | Question + selected class | Versioned text passages with locators and source URLs. No cross-class retrieval. |
| Class study brief | Explicit student request, goals, inventory, representative passages | Model response with source quotations and partial-coverage limitations. Requires AI consent. |
| Public research | Separately typed public query and explicit consent | Provider web-search result and actual citation links. No automatic class files, profile or private chat context are sent. |
| Calendar emphasis | Event title and optional saved effort estimate | Label/colour for exam, major assignment or other date; no invented grading weight or changed deadline. |
| Saved deadline comparison | Structured records for the same title/course | Highlights disagreeing saved dates; does not infer which date is authoritative or verify a new professor correction. |

## Repair experience

Every Home class exposes Fix missing materials. It shows saved categories and the last import report, with original Brightspace links for file-specific failures. The student can retry that class, reconnect NYU, inspect/correct existing file categories, or upload a missing document. The chatbot can direct a maintenance request to this same panel. Repairs do not bypass access restrictions and are never silently performed by model output or instructions inside a document.

Course-file links are limited to the selected course's same-host content store, with no cross-host redirects or path traversal. HTML wrappers may expose permitted linked course documents. External/LTI/Google documents outside that boundary are reported for manual review, not silently fetched. See STUDENT_APP.md for file and storage limits.

## Calendar and exam support

Colours always have accompanying text labels. Exam titles open a prefilled exam-preparation request; major assignments open flexible assignment help. Highlights use title keywords or saved effort estimates, not verified assignment importance. User goals guide coaching, not deadline changes. Unknown times remain unknown in the UI; inherited calendar normalization still needs live-case checking. A saved-source conflict remains unresolved until the student checks originals.

## Current validation limits

Unit/endpoint fixtures are not live NYU/Google/provider validation. The development environment has not authenticated to the student's classes or verified recovery of their missing syllabi. Browser visual behavior and real model quality must be tested on a Mac. Google registration/authorization, provider credit and NYU access must be configured by authorized account holders. Outside-user testing and a fix/retest remain essential assignment evidence.

Pending: exhaustive semantic retrieval, full-course automatic analysis, OCR/audio/video ingestion, native Granola integration, push deadline notifications, NYU-supported managed integration, remote multi-user hosting and verified grade-weight extraction. Do not present these as working features.

## Semester selection and optional AI setup update

Setup now has five steps: goals, Brightspace, Drive, optional AI, then class review. Brightspace import checkboxes save the actual semester choice, excluding previously active extra classes while retaining their data. Calendar and Drive discovery do not automatically include new classes. Older installations receive a class-selection review if they never saved an explicit semester choice. Prototype samples require explicit inclusion.

Send becomes Set up AI when a key is absent and Turn on AI when disabled, keeping the message draft. The setup guide links to official key pages and explains separate API billing. The persistent local AI switch blocks chat generation, public research and legacy AI endpoints when off, without deleting keys. Per-conversation data consent is still required. Source import and local repair diagnostics remain available.

Course imports also check up to 40 accessible module descriptions for text and permitted same-course file links. Reports distinguish content, overview and assignment access: successfully importing assignments does not prove the syllabus and slides were checked. Access restrictions are not bypassed. Live recovery of the reported missing syllabi remains unverified.

## Outside-test source organization revision

Sources now include assignment, syllabus, slides, lecture transcript, announcement, course content, reading, personal notes and other. Manual additions are accessible through Add materials and scoped to the selected semester class. They do not create calendar events. Automatic categories remain editable suggestions; adding announcement support does not establish that all live Brightspace announcements are imported.

Retrieval classifies explicit due/deadline/calendar/extension questions as deadline intent; other questions use study intent. A transparent small category multiplier adjusts IDF lexical relevance: assignment/slide/transcript sources are favored for study, announcements/assignment/syllabus sources for deadlines. Nonmatching high-priority sources never displace matching evidence. Up to two passages per matching document are selected before filling further slots from long documents. This is still bounded lexical retrieval, not exhaustive semantic understanding. Conflicting source wording must remain visible; priorities do not resolve dates, establish official authority or update the actual calendar feed.

POST /api/sources/search uses the normal app token/origin safeguards and active-class checks. It returns local excerpts, titles, kinds, line locators, saved versions and a text study pack. It does not call a model, enable AI, save a model response, browse, or transmit anything externally. Copying is explicit; subsequent sharing in another chatbot is the student's decision. This is a useful keyless source finder/manual handoff, not free in-app generative AI.

## Clear workspace navigation

Home lists My classes this semester; visual identities persist in local browser storage and do not affect class IDs or evidence. Calendar groups its class filter, sync, file upload and consented effort action in one toolbar. AI key configuration and the global AI switch live under Setup & help; study keeps the conversation, class choice, per-conversation consent and a link to settings. Missing-key Send actions navigate to settings while retaining the draft. Prototype test views remain in the code for documented examples but are no longer in student navigation. Calendar highlights and source-conflict disclosures retain their original semantics.


## NYU freshman/senior session follow-up

Sessions U4 and U5 are real qualitative feedback reported by Jacobo, one session each with no retest. See USER_TEST_04_NYU_FRESHMAN.md and USER_TEST_05_NYU_SENIOR.md. They are separate from AI-simulated personas; the blank Columbia U3 form is not counted as a completed session here. Timing, coaching, build and source-accuracy measurements were not supplied.

Workspace navigation resets the document scroll position only after navigation is accepted. An explicit Back to workspace action leaves connection setup without marking incomplete onboarding complete or making students click through other steps. Setup & help exposes connections, AI/billing, privacy and troubleshooting sections. A short survey disclosure distinguishes local storage/imports from consented provider requests and separate Google permissions.

Saved conversation selection is visible in Study. Opening the app or switching classes starts with a blank conversation. Saved conversations open only when the student selects one from Open a past conversation; New conversation explicitly starts fresh. An already open conversation is preserved when navigating between tabs during the same page session. Slow responses from another class cannot overwrite the active conversation. Saved turns remain bounded to 40 messages. Provider context now includes at most 20 recent messages and 24,000 characters, not all saved chats or cross-class history. More history can increase token cost; the prior benchmark is not a new measurement of this revision.

For calendar-launched assignment preparation, POST /api/chat accepts an optional assignment_title (up to 300 characters). Retrieval first selects up to six passages from up to two matching non-calendar assignment documents, then adds supporting same-class excerpts up to ten total. This is a bounded instruction review, not full-page or exhaustive rubric verification. The model receives whether matching instructions were found and is directed to identify supported requirements, disclose missing directions and adapt the preparation to the deliverable. Suggested reflection/essay/model/presentation workflows are not professor requirements. Unrelated requests remain free-form; a quiz or full test follows the student's requested format. Fresh questions do not automatically inherit prior retrieval vocabulary; short referential follow-ups can reuse it. Prompt behavior requires live evaluation, not only fixture tests.

Class colors are stable local visual identifiers shared by cards, chat class choices and calendar rows. Eight palette colors are allocated without reuse until exhausted; larger class sets reuse colors. Color supplements visible class names and does not alter deadlines, event importance or source authority.

## Study tools and learning continuity — December 8

See [STUDY_TOOLS_WORKFLOW.md](STUDY_TOOLS_WORKFLOW.md) for the implemented tool contracts and updated observable workflow. Learning memory is included by default at Jacobo's request, separate from saved conversations and editable by the student. It is not proof of mastery. Relevant notes enter only normally consented AI requests; no additional model call is made to extract an observation. Explicit assignment/session controls draft requests, evidence review has a bounded additional local search, and source changes are shown as local saved-version comparisons. The latest request still controls the answer. Daniel's live acceptance checks remain pending.

## Optional notification emails — December 8

The survey and Setup & help now expose opt-in notifications. A local scheduler combines saved selected-class deadlines, captured course-source changes and optional recorded practice scores. It uses deterministic email templates, completion flags, timezone scheduling and a delivery ledger; this path makes no AI call or automatic live sync. Sender configuration and an awake, online Mac are required. Previews send nothing; real test emails require explicit confirmation. See [NOTIFICATIONS.md](NOTIFICATIONS.md) and the notification branch in [STUDY_TOOLS_WORKFLOW.md](STUDY_TOOLS_WORKFLOW.md). No live email delivery or email-client rendering result is claimed yet.
