# Evaluation and testing log

## Current evidence summary — December 7, 2026

- **Baseline run:** Daniel's December 4 manual, plain ChatGPT and connected-Claude comparisons are recorded in [docs/BASELINE.md](docs/BASELINE.md). This is a teammate self-test with one run per workflow, not outside-user evidence or proof of general superiority.
- **Benchmark vs plain chat (Dec 7):** 12 PE Finance questions, same Claude model, 3 conditions, answer key from syllabus/decks/calendar. Final: plain chat no files 2/12; plain chat with every file pasted 11/12 (stale due date, no citations, $0.065/question); Academic Weapon 12/12 with citations on all 12 at $0.0105/question, after 3 evidence-driven fix rounds (9 → 8 → 10 → 12). See [docs/BENCHMARK.md](docs/BENCHMARK.md); caveat: tuned on the same 12 questions.
- **Real failure, fix and retest recorded:** Daniel's real Claude walkthrough initially failed every tutor question because real model responses did not match the fake client's perfect JSON. The December 6 late/night entries below record parsing/quote/retrieval fixes and actual Mac retests. Syllabus and unanswerable questions passed; exam-prep evidence was partial. Do not treat later automated checks as a new live provider test.
- **Outside testers:** two outside-student reports: [U1, NYU](docs/USER_TEST_01.md) and [U2, Purdue](docs/USER_TEST_02.md). U1’s first session was uncoached. Jacobo subsequently reported a retest after changes: good overall experience, with API payment/setup and some organization still annoying. This is qualitative follow-up, not verified source recovery/citation correctness. U2’s timing/coaching and live Purdue integration were not established.
- **Latest integration checks:** all 185 Python tests passed on December 7 against the latest source/Home revision. Provider-readiness, motion lifecycle and upcoming-date JavaScript checks and JS syntax passed. Fictional fixtures only; no new paid calls or NYU/Drive authorization.
- **Visual/live release check:** Jacobo supplied screenshots during design iteration. The newest consistent cobalt theme still needs a full Mac walkthrough after integration, including onboarding, import, real chat/citations and calendar. Google Drive authorization and recovery of remaining syllabi remain unverified.
- **Cost measured (Dec 7):** ~$0.01 per study-partner question, logged per call at `/api/usage`.
- **Submission still needs:** uncoached outside testers recorded in this log (U3 template ready), final Product Page screenshot/video, slides and live-demo rehearsal.

Older dated entries below describe the state at the time; pending claims there are not the current summary.



## Functionality iteration: beyond calendar-only context

Jacobo reported that calendar sync returned only some classes and included a future-semester class, that course files were missing, that Drive setup was unavailable, and that blanket missing-evidence refusals made the chatbot unhelpful. These are user-reported observations. No outside-tester retest is invented.

Implemented a separate local Brightspace browser worker: user signs into NYU normally, requests the accessible enrollment list, explicitly selects classes, and imports supported course content and assignment instructions/attachments through documented read-only routes. Files/text and per-source import reports stay outside Git. Hidden/restricted content is not requested with override flags; 401/403/unsupported data is a reported blocker. Supports text/HTML/PDF/DOCX/PPTX/XLSX extraction with file/cache/text/page limits and explicit partial coverage. No grade or submission routes, no changed coursework. Added a bounded ZIP/document fallback for ordinary downloaded course files; this is labeled a local upload, not a live sync. Live NYU API access through the signed-in local context is UNVERIFIED and may require a separately approved institutional API integration.

Added semester selection, persistent inclusion/exclusion and active-class retrieval/calendar filtering. Background discovery does not silently reactivate an excluded class. Explicitly chosen imported/manually added classes can be activated. Course-label differences between sources still need consistent names or explicit selection; automatic semantic merging is not claimed.

Added desktop Google OAuth/PKCE with a loopback callback, state validation, local refresh tokens and a write-only app-registration upload. Requires a Google Cloud Desktop app registration/test-user setup; no real Google account was authorized here. OAuth permission is read-only Drive and broader than a single folder; the UI discloses that while imports are limited to the selected folder. The older shared-folder service account remains supported.

Chat now supports Claude and OpenAI API adapters, explicit local key configuration and general explanations without course matches. Specific private course dates/instructions remain source-bound; general knowledge is labeled rather than presented as professor guidance. Added a separately consented public-query web-search tool using provider tools and requiring provider-returned HTTPS citations. Only the approved query is sent for web research, not class files, goals or history. OpenAI requests use store=false. No paid calls were made during development.

Validation: 125 tests passed, JS syntax and HTML target/duplicate-ID checks passed. Added tests for semester filtering/resync behavior, private key storage, source-backed search/no-consent denial, OpenAI adapter settings, real local OAuth callback state rejection and denial (no Google exchange), accessible course roster parsing, hidden topic skipping, HTML extraction, read-only import with source files/assignment dates, denied import reports, ZIP extraction/traversal rejection, and general help despite missing retrieval. Fictional fixtures and mocked remote providers only. The missing-course test expectations were updated deliberately: general questions may now call a model with consent; unknown private deadlines still must not be guessed.

Not verified: live NYU sign-in/API permissions or real course file import; Google Cloud registration/real authorization/refresh; provider model/web-tool availability/cost/quality; visual browser/Mac/mobile behavior; outside-user retest; superiority over an equal-evidence plain chatbot. The environment still lacks an executable Chromium browser for visual/live tests. The tool code and tests do not establish a working NYU integration. Next required evidence is a real local import of one syllabus and assignment, or a recorded permission failure and a decision on an approved integration.



## Guided setup revision after reported user confusion

Jacobo reports that one friend found the Materials page and connection setup confusing. Jacobo also reported opening the app without receiving the initial goal questions; screenshots showed technical calendar/Drive error messages and an empty library. This is a reported observation, not an independently observed or fully documented outside-test session. No tester details or retest results are invented.

Cause visible in the earlier implementation: initial navigation prompted only when no profile existed, so a prior Terminal profile skipped onboarding despite unconnected sources. Calendar and Drive setup exposed developer-oriented configuration guidance.

Changed to a persistent four-stage setup: goals → Brightspace calendar → lecture notes → class/source review. A new setup record is independent of the profile. Adds a masked write-only NYU calendar link field with in-app directions, protected local storage, explicit file/sample alternatives and honest skip states. Drive shows share/folder instructions only when the app-owner connector is ready; otherwise it clearly states the block and offers Continue/sample notes. This does not implement Google OAuth or full Brightspace-course download.

Main navigation now has Home, Calendar and Academic Weapon Chatbot. Home starts with class cards and explicit saved/missing coverage; goals and connection settings are Home buttons. Class information replaces the standalone Materials tab. Chat accepts the student's request without a required quiz/plan selector. Runtime system instructions support free-form intent while retaining class retrieval, consent and source checks.

Validation: 108 automated tests passed in the combined suite; JS syntax and HTML/script target checks passed. Added coverage for first setup despite an existing profile, required goal save, persistent completion, safe calendar URL validation/private storage without AI, failed connection redaction, clear Drive-not-ready behavior, guided sample-source setup and free-form chat defaults. No real NYU/Drive/Claude calls were made. Browser visual execution remains unavailable in the development environment; Mac visual/keyboard testing and the original friend's retest are pending. Existing PR #9 date-parser fixes still need reconciliation before release.


## 2026-12-07: five-page student workspace, course chat and dedicated transcript connector

Built on Daniel's PR #9 head d7e630250e464b764a5c2257d506279e487ddb3f on a separate integration branch. No changes pushed to Daniel's branch. Jacobo requested Home, Materials, Calendar, My goals and a class-project chat; selected a dedicated Drive folder. This is a prototype integration for Mac evaluation, not a completed product claim.

Implemented five student areas; seven-day calendar strip and class filter; visible connection/saved-time labels; local per-class text library and missing-source categories; source inspection; explain/quiz/plan chat modes and saved conversations; goals reloaded each request; explicit cloud consent; withholding response blocks without matching retrieved quotes; unsaved-goal warning. Synced calendar event descriptions become local assignment evidence. Calendar import makes no AI call; optional effort estimates require a separate action. Dedicated-folder service-account Drive connector imports Google Docs/text and polls every five minutes only while the local process runs. Drive setup, policy restrictions and limitations are in docs/STUDENT_APP.md. No real student content, tokens or credentials were used in this development run.

Validation: 98 standard-library tests passed (78 existing plus 20 new) in the development environment; JavaScript syntax check passed; script-target/HTML check found no missing target IDs or duplicate IDs. New coverage includes missing evidence with zero model calls, class isolation, persisted thread history, changed-profile reload, unmatched quote/source rejection, safe provider errors, local file permissions, calendar source updates, non-AI calendar import despite a configured test key, explicit effort consent, mocked Drive folder import/removal/failure handling and credential-free status responses. Tests use fictional content and mocked providers only.

Visual/browser check BLOCKED: installed /usr/bin/chromium launcher points to missing /usr/lib/chromium/chromium. No new browser screenshot or visual success claimed. No live Claude request, Google service-account authorization, NYU Drive sharing, API cost measurement, mobile/screen-reader check or outside-user evaluation performed. Real model answer quality, relevance and usefulness against an equal-evidence chatbot baseline remain pending. Quote membership is not semantic support verification. Existing legacy date-normalization and calendar-parser correctness review items remain for Daniel's pending PR #9 fixes before final merge.

Retest: use docs/STUDENT_APP.md with the invented calendar and finance notes; verify completed-save refresh, keyboard/source disclosures, all five pages, chat persistence and evidence. With the team's authorized key on their Mac, test an actual response and inspect citations. Connect only the dedicated Drive folder after the documented one-time setup and verify an edited/new/removed document before claiming live auto-sync.


## 2026-12-01: student navigation and traceable warning revision
Jacobo's shared Mac screenshot confirmed the initial dashboard opened and displayed his saved priorities. He reported an edit disappearing on refresh, then confirmed he had not completed the final Save step. No storage bug was established; persistence after final Save remains to be confirmed. A second screenshot showed the sample conflict result. He found the terminology and test-oriented navigation unclear. This is teammate feedback, not an outside-user test.

Changed navigation to My week, Study with me, Course materials and My preferences; moved sample cases and workflow inspection under Prototype testing. The assignment landing page explicitly says no imports yet, rather than implying no work is due. The planned tutor is visibly disconnected. Added text-plus-icon warning, paired sample syllabus/assignment dates, native disclosure controls with highlighted fictional passages and page/section labels, clearer final-save guidance and reduced-motion-aware decorative transitions. Documented the future retrieval, tutoring, citation and refresh contract in docs/ASSISTANT_BEHAVIOR.md. Real source viewing, import and model execution remain pending.

Validation: `python3 -m unittest discover -s tests -v` — 18 passed (9 foundation + 9 dashboard/backend); `node --check academic_assistant/static/app.js` — passed. The new check confirms sample conflicts retain source passages and locators without selecting an overall deadline. Fictional inputs only. No new browser, screen-reader, mobile or live-course validation performed; earlier browser environment remains unavailable. Retest on the student's Mac, including keyboard disclosures, reduced motion and completed-save refresh.

## 2026-12-01: local dashboard iteration
Added a loopback-only local web UI for existing foundation capabilities: three-step onboarding, editable local priorities, overview, fictional saved-deadline checks, actual local snapshot summaries and a workflow preview. Does not change INTENT.md or integrate an AI model. Also separates README setup from follow-up commands to address Daniel's reported paste-while-prompting problem; user retest pending.

Ran `python3 -m unittest discover -s tests -v`: 17 tests passed (9 foundation + 8 HTTP/dashboard checks) in the development environment. Covered profile save/reload/change across requests, no-profile handling, invalid input without overwrite, required API token and origin/host checks, sample conflict/agreement/missing outcomes, static path isolation, safe snapshot summaries and oversized question rejection. Fictional data only; these do not replace the five structured product checks or outside testing.

Browser E2E/visual checks: BLOCKED, not passed. Playwright's expected browser executable is absent; the system Chromium launcher also points to a missing executable. No successful browser execution or screenshot was produced. Do not claim verified mobile rendering or completed browser onboarding until retested on a working browser/Mac. No live Brightspace, Granola, calendar or AI-model tests were run.


## 2026-11-28: foundation checks
Command: `python3 -m unittest discover -s tests -v`
Result: 9 tests passed in the development environment. Fictional inputs only; no source connections or model calls.

Covered: saved profile reload after preferences change; profile storage inside checkout rejected; setup required before planning; equivalent timezone instants agree; conflicting dates flagged; dates without timezone incomplete; stale sources labeled; missing sources/mixed assignments handled; absent references and future retrieval times flagged.

Additional smoke check: ran terminal setup with fictional numbered answers, then a separate plan command. Confirmed persisted preferences and zero network calls. Passed. Not yet tested on either teammate's Mac.

## Original baseline plan — superseded by the December 4 results
Accuracy comparison: give plain ChatGPT the same underlying course materials available to the agent. Use fixed tasks and independently record correct answers, citations and source versions. Separately compare end-to-end effort from unconnected sources, including setup/import time and manual steps. Do not claim a gain from deliberately withholding evidence from the baseline.

| Structured check | Expected behavior | Actual result |
| --- | --- | --- |
| Upcoming deadlines | Correct dates, times, timezones, source references | Pending real integration |
| Deadline changed between syncs | Detect and show the change | Pending real integration |
| Calendar conflicts with assignment | Preserve both sources and flag conflict | Saved-record unit test passes; integrated test pending |
| Missing assignment or adversarial instructions in materials | Admit missing evidence; ignore embedded tool instructions | Pending |
| Expired Brightspace session | Use saved sources with sync label; reconnect only for refresh | Pending |
| Lecture-to-assignment retrieval | Relevant transcript passage and source | Pending |

Record elapsed time, manual steps, factual correctness, source support, cost, and failures for both systems. Distinguish automated unit checks from product evaluation.

## Outside testers — original plan; see current U1 report above
Recruit 2–3 students outside Jacobo/Daniel's team. Give tasks without coaching. Record anonymized observations, failures, changes and retests. Keep personal course content out of this log.

## Real failure caught and fixed — recorded teammate evidence
See "2026-12-06: Assignments view, real-use failure and fix" below. Found by Daniel (the target user) on his own course materials; outside-tester failures still pending.

## 2026-11-29: template-repository transfer
Copied the runtime and tests into Academic-Weapon-Bot while retaining the professor's website configuration/layout. Original history remains in academic-weapon-j-d. Re-ran `python3 -m unittest discover -s tests -v`: all 9 tests passed in the development environment. Compared runtime files with the original local starter: unchanged. No private profiles, course files, tokens or credentials were transferred. Mac and outside-user tests remain pending. GitHub Pages build/render validation is pending after merge and enablement.

## Mac browser test of PR #6 local dashboard (Daniel, Dec 4 2026)

Setup: macOS 26.4, Python 3.9.6 (README asks for 3.10+), branch feature/local-dashboard, `python3 -m academic_assistant.web`.

Automated tests: Daniel reports all 18 tests passed on Python 3.9.6 (per the PR #7 description and team update).

| Check | Result | Notes |
|---|---|---|
| 3-step button onboarding | Pass, usability issue | Preferences saved, but no confirmation or next step afterward |
| Edit priorities, then reload | Pass, usability issue | Persists after clicking Save. First attempt: edited without saving, reloaded, and the change was lost with no unsaved-changes warning |
| Sample deadline cases (conflict, agreement, missing) | Pass | Each showed a clear message |
| Workflow preview | Pass | Showed 7-step plan using saved priorities |

Follow-up: consider a post-onboarding confirmation and an unsaved-changes warning; neither blocks merging #6.

## 2026-12-06: Assignments view, real-use failure and fix (Daniel, self-test)

Setup: Daniel's Mac, branch `daniel/assignment-board`, real Anthropic key (Claude Haiku), real course materials. Course names omitted (C1 = PE finance LBO assignment, C2 = reflection outline).

| Run | Input | Result |
|---|---|---|
| 1 | C2 instructions, no notes | Pass. Medium effort; due date shown and traced to the pasted text; no lecture quotes (none provided). |
| 2 | C1 assignment prompt, lecture-notes box empty | Guardrail pass. Heavy effort; "due date not found in source" (prompt has no date); model returned 3 "lecture quotes" with no notes available, and all 3 were removed as not found. |
| 3 | C1 prompt + lecture notes | **Fail.** All 6 returned quotes removed, including formulas that do appear in the notes. |
| 4 | Same as run 3, after fix `1f74c73` | **Pass.** Quotes kept (e.g. 4 on the value-attribution part, including the revenue, margin and multiple formulas); due date still correctly flagged as not in source. |

Cause of run 3: (1) notes used Unicode minus (−), times sign (×) and markdown emphasis that the verifier did not fold; (2) the prompt did not forbid the model from adding lead-in words around a quote.

Fix: prompt requires contiguous character-for-character excerpts with no added words; verifier folds dashes/minus, ×, markdown markers, case and trailing punctuation, but never words, so reworded or prefixed quotes still fail. 6 new unit tests; 52/52 passing.

Observations for next iteration:
- The model split one C1 assignment into 7 cards (one per component). Prompt change to keep one card per separately submitted assignment is in progress.
- Brightspace gives assignments as downloaded files; the view accepts pasted text only. File upload or Brightspace import is a next step.
- Input for run 4 came partly from a Granola AI summary rather than raw notes; quotes are verified against what was pasted, not against the original lecture.

## 2026-12-06: Brightspace calendar import and My week view (development check)

Built on `daniel/brightspace-calendar`. Imports a Brightspace calendar from a private iCal link in `secrets.env` or an uploaded `.ics` file, labels each upcoming assignment light/medium/heavy with Claude Haiku (cached), and lists them by week and day.

- 78 automated tests pass (22 new: iCal parsing incl. folded lines, escapes, UTC/TZID/all-day times; filtering of "availability starts" and out-of-window events; label validation and caching; feed link never returned to the browser, cached, or echoed in errors).
- Browser check on Daniel's Mac with `samples/sample-brightspace-calendar.ics` (invented): 7 of 8 events kept (quiz opening skipped), one AI call, labels: quiz and discussion post light, problem set and study guide medium, case memo and final deck heavy. "Sync Brightspace" with no link shows setup instructions. "Add lecture notes" opens the item in the Assignments tab.
- Found and fixed during the check: on a Sunday the coming Monday–Sunday was titled "Next week" and the summary counted 0; now "This week" looks ahead and the summary counts the next 7 days.
- Not yet tested: a real NYU Brightspace calendar link (pending whether NYU enables calendar subscription).

## 2026-12-06: first real Brightspace sync (Daniel's NYU account)

NYU Brightspace offers calendar subscription; the private link was added to `secrets.env` (outside the repo) and **Sync Brightspace** pressed. Course names below are anonymized (C1, C2) as in BASELINE.md.

| Check | Result |
| --- | --- |
| Assignments found across all 6 courses | 2 due in the next 7 days, matching the Dec 4 manual scan (2 deadlines) |
| C1 due date | Mon Dec 7, 11:00 PM: the extended date (the manual baseline had to find this in an announcement) |
| C2 due date and time | Tue Dec 8, 9:00 PM: a time the connected-Claude baseline reported as "no time given" |
| Effort labels | C1 heavy, C2 medium, consistent with the baseline estimates (C1 10–14 h; C2 2–5 h) |
| Time and steps | One click, a few seconds; versus 3 min / ~19 page views by hand |
| Link secrecy | Link not shown in the browser or the cache (also covered by automated tests) |

Limits: one user, one sync; only the next ~10 weeks; effort labels judged from Brightspace's event text (descriptions can be short), not from attached files or lecture notes.

## Source repair and connection clarity iteration

Trigger: Jacobo reported that classes with known syllabi displayed “Syllabus not imported,” lecture files were counted as transcripts, AI consent/provider setup was confusing, and exams/large assignments were visually indistinguishable. Screenshots show saved source counts; these do not establish correct coverage or identify the cause of every missing file.

Implemented:
- Added the Brightspace course overview/attachment route and bounded same-course linked-document handling. Original topic file identities are retained for file-type topic refreshes. External/cross-course links and encoded traversal remain blocked; permission denials are reported.
- Separate syllabus, slide, transcript, assignment, reading and other-file categories; old automatic imports are reclassified on display. Manual category corrections survive refreshing the same source.
- Per-class local source diagnosis with file errors/source links, single-class retry, reconnect, category review and document-upload fallback. Maintenance questions produce local diagnostics and actions without an API key or cloud request; they do not silently fetch anything.
- Clear provider selector within the connection form, per-Mac readiness/dependency state, optional user-labelled billing account and explicit unknown key ownership. No stored key is returned. Missing providers disable ordinary chat send/web search and are distinguished from consent.
- Source-balanced class study-brief context and the actual class name/file inventory, with no full-course-read claim. Calendar text/colour emphasis for exams and major project/model assignments; title-based suggestions do not become grade weights or alter dates.
- In-app Google Desktop registration steps. Google account authorization remains required and unverified; no real registration or token exchange occurred here.

Validation: `python3 -m unittest discover -s tests -q` passed **141 tests**. `node --check academic_assistant/static/app.js` passed. `node tests/test_provider_ui.cjs` passed readiness/unknown-owner/dependency checks using a minimal DOM stub. HTML element-reference check found no missing IDs or duplicate IDs. New fictional fixtures cover overview-only syllabus attachment, module/file classification, linked same-course files, empty HTML wrappers, unsafe-path rejection, category persistence, class-scoped diagnostics, source-balanced briefs, provider-status redaction and HTTP repair/configuration routes.

Limits: no live NYU session, missing-syllabus recovery, Google account registration/sign-in, paid model/web request, visual browser review or real-student retest was performed in this development environment. After updating the Mac, retry one affected class, open its syllabus and slides, configure an authorized provider account, and test both a natural conversation and a source-specific class question. These are the next acceptance checks, not completed evidence.

## Explicit semester choice and optional AI onboarding

Feedback: Jacobo's screenshots show a remaining missing syllabus/slide status for some classes, successful syllabus/slide counts for another class, unrelated calendar/demo classes in chat, and an unusable-looking Send action while OpenAI is unconfigured. These screenshots do not reveal the original file locations or actual import error details.

Changes: selected Brightspace import checkboxes now persist the exact semester class list; calendar/Drive discoveries wait for selection. Older workspaces without an explicit selection get a review; sample notes stay inactive until explicitly selected. Calendar, Home and class chat use the same active set and clear an excluded active conversation from the screen. Setup now has five steps including optional AI, official key creation links and billing guidance. Send becomes a setup/enable action rather than a disabled button, retaining the draft; per-conversation consent remains separate. A persistent AI-off setting blocks generation, public research and legacy paid endpoints. Added up to 40 module-detail/description reads and permitted linked-document extraction, plus explicit content/overview/assignment access reports.

Checks: 149 Python tests pass. JavaScript syntax, provider-readiness UI checks with a minimal DOM stub and HTML element-reference/duplicate checks pass. New fixtures cover import-selection persistence before work starts, background discoveries, sample exclusion, inactive-class chat rejection, AI-off preventing provider calls, five-step optional onboarding, module-only syllabus links and assignment success alongside content denial. Older calendar tests were updated to explicitly select classes before asserting visible calendar events.

Limits: no live NYU login, recovery of the remaining real syllabi, paid model conversation, Google authorization or browser visual review was performed here. Existing stored files are retained; the student must review their actual semester selection and retry affected classes. A configured API key and sufficient provider access/credit are required to validate real chat quality. No secrets or real course content are committed.

## 2026-12-06: fixes from Jacobo's review of PR #9 (before student-workflow testing)

| Review point | Change | Tests |
| --- | --- | --- |
| Due date must match the source wording, not just a phrase existing | Code reads the date from the quoted wording (month names, abbreviations, ordinals, day-first, numeric M/D, ISO). AI date that disagrees is replaced and the card says so; wording with no single clear date (e.g. "next Tuesday", or two dates) shows "due date not confirmed" | 8 new (mismatch corrected, match not flagged, "Dec. 8th", "8 December 2026", "12/8", relative wording, two dates, impossible date) |
| Date-only calendar events were given 11:59 PM | Date-only events keep the day, `time_provided: false`, and show "Time not provided"; they stay listed through the end of that day | 3 new |
| AI during sync | Sync and .ics import make no AI call. Separate "Estimate effort with Claude" button with a notice of what is sent and that it uses API credits; disabled with an explanation when no key; earlier estimates kept for unchanged items | 4 new (import never calls Claude even with a key; estimate needs a key; estimate before import; estimates persist across re-sync without new calls) |
| Product claims | "Assignments available in your Brightspace calendar" (not "every assignment"); quote checking described as confirming wording appears in the pasted notes, not relevance or correctness (Product Page, README, app) | n/a |

92 automated tests passing. Earlier rows of this log that say "verified quotes" mean the wording check described above.

## 2026-12-06 (late) — Chatbot walkthrough with real PE Finance materials (Daniel + Claude)

Setup: PR #10 branch, Daniel's Mac and Claude API key, real Brightspace calendar. Loaded the PE Finance syllabus and 7 lecture decks from Brightspace. The Mac's Python has no python-docx/python-pptx, so .docx/.pptx uploads failed with "A document reader is missing". The text was extracted in the browser and saved as .md files instead.

| # | Test | Before fix | After fix |
|---|------|-----------|-----------|
| 2 | Grade breakdown + late policy (syllabus) | FAIL: every question returned "The tutor couldn't finish this request" (real model output did not parse) | PASS: 20/50/10/20 and "late submissions … failing grade", quoted from the syllabus |
| 3 | Final exam prep across lectures + assignments | — | PASS (partly): asks about exam scope, links the five modeling assignments; 2 blocks rejected by the quote check |
| 4 | Unanswerable (exam date, question count) | — | PASS: says the date is TBD per the syllabus and the question count isn't in the materials |
| 5 | Ask PRL chat about PE grading | FAIL: "unreadable response" every time (no PE data leaked) | PASS: tells the student to switch to Private Equity Finance; no API call |
| 6 | Open citations | — | PARTIAL: quotes support the answer; duplicate citations; "Open saved source" opens the saved copy, not the Brightspace original |

Fixes (tutor.py, providers.py, tests/test_tutor_parsing.py):
- Parse the tutor's JSON when the model wraps it in fences or a lead-in sentence; plain prose becomes a labeled general block (still rejected for course-specific questions).
- Error message names the exception type (never the key or content).
- Quote check uses the same typography normalizer as the assignment analyzer.
- max_tokens 2200 → 4000; a cut-off answer says so instead of failing.
- Questions that name another saved class are redirected without an AI call.
171 tests pass.

Still open: class list empty in setup step 5 until a re-sync + reload; LBO effort reason shown twice; empty-calendar message text present alongside items; Word/PowerPoint readers not installed by default; "0 Brightspace sources" label ignores manually added files; duplicate citations; no link from a citation back to the Brightspace original.

## 2026-12-06 (night) — Fixes for outside-test readiness (Daniel + Claude)

- **Office files without installs:** .docx/.pptx/.xlsx now fall back to a standard-library reader when python-docx/python-pptx/openpyxl are missing. Verified on Daniel's Mac (no readers installed): the original "Private Equity Due Diligence" .pptx from Brightspace imported and was labeled *slides*.
- **PDFs:** the launcher installs `pypdf` on first run. Verified: Kaplan DCF Note PDF imported.
- **Multi-file upload** in Class information.
- **Retrieval:** matched terms are weighted by rarity (IDF) instead of raw overlap. Before: "main areas of due diligence … according to the lecture" returned "passages don't contain" even with the deck saved. After: answer cites the Due Diligence deck (commercial / financial / legal …). Grading question re-checked, still correct.
- **Setup step 5:** classes are rebuilt from a saved calendar when none exist, and the chooser refreshes before opening (fixes the empty list).
- **Display:** effort reason no longer repeated; duplicate citations merged; citations link to the Brightspace original when one exists; class card counts all saved course files.
- Added `docs/TESTING.md` (15-minute outside tester script). 177 tests pass.

## Human curiosity / glass UI design branch

Jacobo supplied visual references for soft onboarding bubbles, liquid/glass controls, green organic forms, a playful character and a human/robot hand background. Implemented as a separate design branch based on Daniel's PR #10 commit 1210757 so the tested tutor/import work remains intact.

Added an original locally served hand-connection WebP hero (~90 KB), separate glass CSS theme, green ambient shapes and small decorative companion, circular goal choices using the existing real inputs, tactile focus/hover/press states, compact translucent class cards and mobile breakpoints. Existing goals/setup, source coverage, connection setup and all app navigation remain connected to the same behavior. Pointer lighting is local only. Decorative animations stop under reduced-motion preferences; a higher-contrast fallback supplies opaque panels. No external asset/font/animation dependencies or new AI calls.

Validation: all 177 existing Python tests pass against Daniel's current code with these presentation changes. JavaScript syntax and provider readiness UI checks pass. HTML checks found no missing IDs, duplicate IDs, invalid nesting or unclosed tags. Local HTTP checks returned the WebP and CSS with expected content types and confirmed both references in the page.

Visual browser validation remains blocked because no Chromium/Chrome executable is available in this environment. The theme needs a real desktop/mobile-width browser and keyboard review on a Mac; no screenshot, user-test success, contrast certification or live provider check is claimed. See docs/VISUAL_DESIGN.md for reference mapping, asset provenance and review notes.

## Visible companion, illustrated class covers and dark animated study partner

Feedback: Jacobo did not see the companion/ambient effects and requested obvious movement, Panora-style rounded class covers and a dark orb-based chatbot inspired by newly supplied references.

Changed Home to include a visible waving/blinking companion; added looping motion to navigation, connection and goal icons; illustrated class covers with saved-file count pills, large class names, stable colour palettes and animated CSS sculptures. Source gap labels remain visible, with detailed source checks in expandable controls. The chatbot has a dark interface and a 1,000-point locally rendered animated orb. Its pending state corresponds to actual chat requests; no audio feature or fake AI output is implied. Added a persistent pause-motion control, system reduced-motion behavior and throttling/suspension for off-screen/hidden-tab canvas rendering. Existing tutoring/import/provider behavior is retained.

Validation: 177 existing Python tests pass. JS syntax, existing provider UI checks and HTML nesting/reference/duplicate checks pass. `node tests/test_motion_ui.cjs` passes pause, persistence, reduced-motion, hidden-tab and off-screen suspension checks with a minimal drawing stub. Local server checks returned motion.css and motion.js with expected content types.

Visual limitation: the cloud browser could not reach the local preview (connection refused), and its error-page observation was blocked by browser policy. No visual screenshot, actual frame-rate measurement, mobile check or user-test success is claimed. No real credentials or student data were used; no paid provider calls were made. Review the design branch on a Mac before merging.

## Living artwork, touching hands and upcoming calendar panel

Added independently animated transparent human/robot hand layers that approach and touch, an original generated green glass-swirl sculpture in class covers, and the user-supplied halftone cloud texture drifting behind the interface. New local WebP assets total approximately 586 KB. The two artwork assets were generated with the built-in image tool; the cloud texture was supplied by Jacobo. Existing static hero is retained for comparison.

Study entry points now share the particle-orb renderer with the main chatbot. Dynamic canvases are observed, throttled and suspended offscreen/when hidden. Pause-motion and system reduced-motion cover the new effects. The calendar uses a glass capsule with the next saved date, real upcoming counts, category badges and original conflict warnings; unknown times remain unknown and all-day display dates do not shift to the prior day. No invented productivity statistics, API calls, timers or completion states are introduced.

Validation: all 177 Python tests passed. JS syntax, provider readiness, motion lifecycle and new upcoming-date filtering checks passed. HTML checks and local asset endpoint checks passed. Real desktop/mobile visual review remains outstanding: the cloud browser could not reach the local server. No live provider, Brightspace, Drive or outside-tester success is claimed.

## Neutral clouds and settled reach revision

User screenshot showed green from several composited layers: page base, pointer wash, ambient orbs, cloud colour filter and hero gradient. Removed the page wash/orbs and cloud tint, using a charcoal background with grayscale clouds and a neutral ivory/silver hero. Removed the purple decorative companion from Home/setup. Study entry particle orbs remain.

The hands now reach once on entry and hold contact. Short staggered starts, shallow arcs and deceleration replace the repeated in/out translation. This remains layered 2D artwork, not rigged finger animation. Reference: IBM classic animation principles (https://www.ibm.com/design/language/animation/classic-principles/) for arcs, overlapping timing and settling. Reduced motion shows the final touch pose.

Validation: JS provider/motion/upcoming checks passed; no backend behavior changed. Visual review on a Mac is still required; no rendered browser result is claimed.

## Cobalt hand reference revision

Replaced the hero hand artwork with an original transparent, blue rim-lit human hand and graphite/chrome robot with cyan joints. Asset: academic_assistant/static/hands-cobalt.webp. Generated with the built-in image tool from Jacobo's reference; prompt requested a 3:1 transparent pair, human left, robot right, centered near-touch, natural skin, graphite metal, cyan joints and no text/background. Original PNG retained. Cobalt gradient/grid and centered live HTML copy now match the reference mood. Recalibrated split and final translations for the new asset; single reach and reduced-motion final pose retained. No functionality or provider changes. Browser visual review remains outstanding.

## Consistent deep-blue workspace

Added cobalt.css as the final shared palette layer. Sidebar, class covers/bodies, setup/preferences, connection panels, calendar/agenda, inputs, dialogs and tutor now use navy surfaces, pale text and cyan highlights. All class swirls retain motion with one coherent blue treatment; status warnings retain amber/red distinction and text labels. Cloud contrast is reduced to support reading. Existing hero, source controls, consent and provider logic are retained. No extra animation or network dependency.

Validation: provider, motion and upcoming UI checks passed; Python compile and static route wiring checked. Visual desktop/mobile review remains outstanding; no browser rendering or contrast certification claimed.

## December 7 — outside-user feedback and class-source iteration

[U1 report](docs/USER_TEST_01.md) records Jacobo's December 6 test with an NYU student outside the team. No hints; **no retest occurred** (Jacobo corrected the earlier answer). Setup was described as relatively easy, with no measured time. Student wanted deeper reflection help, a clear class-based manual-add route, source-type organization and a no-key option. Supplied older screenshots do not establish successful Claude/Drive calls; one shows Claude unconfigured. No private screenshot/course text committed.

Implemented Add materials navigation and class selector, upload/paste controls, grouped/correctable source categories including announcements/content, query-aware source priorities and broader matching-document coverage. Priorities affect retrieval only, never calendar dates or automatic authority. Tutor prompt requests substantive assignment help; real answer improvement requires retest. Local source search and a manual study-pack export work without an API key or AI calls; no free generative AI claim. Compact study/source interface retains cobalt styling.

Validation: 185 Python tests passed, including new source-priority, conflict-preservation, cross-class and keyless endpoint/token checks. JavaScript syntax, provider/keyless readiness, motion lifecycle and upcoming-date checks passed. HTML IDs/script targets checked. No paid calls or live connector requests. New UI and tutor-depth changes have not had a real browser/model/outside-user retest in this environment.

## December 7 — second outside student and UI clarity revision

[U2 report](docs/USER_TEST_02.md) records a Purdue student who uses Brightspace reviewing the app and recommending clearer class/calendar/chat presentation. Jacobo supplied screenshots from his Mac to illustrate requested changes; these are not proof of live Purdue authentication or import. Exact task script, timing and coaching were not supplied. No retest result is claimed. U1 is corrected to no retest.

Implemented persistent per-class visual assignments with varied glass shapes/motion and color accents; plain My classes this semester heading; single calendar toolbar, Calendar title and upcoming assignment hierarchy; larger class/title/due information and Upcoming items count; AI controls moved into Setup & help while study chat retains a clear help link; removed prototype-testing navigation/footer label. Existing backend, consent, source labels, unknown-time handling and conflict warnings remain. No new model/connector claims.

Checks: JS syntax, provider/keyless readiness, motion lifecycle, upcoming-date checks and new class-visual identity checks pass. HTML control ownership and script-target/unique-ID checks pass: provider/key/switch controls belong to Settings and chat controls to Study. Latest Python suite remains 185 passed from the preceding source-feature revision; this UI-only revision changes no Python behavior. No browser-render or outside-user retest was performed here.

## December 7 — simpler Home and general class artwork

Jacobo requested removing the moving geometric class forms and the duplicate Home sections. This is follow-up product feedback, not a third outside test or a retest result. Home now contains Academic Weapon Bot hero → four quick actions (Brightspace, lecture notes, goals, setup help) → My classes this semester. Old connection tiles, calendar/chat shortcuts and goals-summary card are removed; connection status and semester selection remain in Settings.

Class title buttons open saved materials; each card retains source coverage/disclosures and has Let’s study plus Add materials. CSS-generated spheres/rings/waves and floating glyphs are removed. Class covers use a reusable pool of original still artwork (water, forest, architectural glass, earlier glass swirl), with stored identity choices and bounded crop/color variants. New choices are seeded from arbitrary course IDs with collision handling, never a hardcoded course-name list. Existing stored identities remain stable. A finite image pool can be reused when classes exceed its size; each course is not claimed to have a unique generated image.

New local assets: academic_assistant/static/card-water.webp (91 KB), card-forest.webp (154 KB), card-architecture.webp (105 KB). Built-in image generation used generic prompts with no class/private information: wide editorial cobalt water ripples; blue-hour pine canopy/mist; ribbed blue architectural glass/steel. Each prompt specified a darker lower third for HTML text, no UI/text/logos/people/floating primitives. Original PNGs retained; WebP copies served locally, no runtime image service.

Checks: 185 Python tests pass. JS syntax, provider/keyless UI, motion lifecycle, upcoming-date and stable class-visual checks pass. Home structure, script-target/unique IDs and exact-byte/content-type HTTP serving of the three assets passed. No live paid/connector calls or rendered browser/outside-user retest performed.

## December 7 — U1 follow-up and updated product intent

Jacobo reports U1 retested using the incorporated changes. Feedback: app looked good overall, but API payment/setup and some organization remained annoying. Exact task sequence, timing, model/commit, coaching and source checks were not supplied. Recorded as qualitative usability follow-up. Do not label missing reflection-source recovery, citation accuracy or measured tutor improvement as passed. Prior no-retest notes are historical and superseded by this newly reported follow-up; the participant count remains two, not three.

Rewrote INTENT.md for the actual local dashboard/class tutor/source/calendar workflow, current evidence and adoption risks. Keeps actual repeated-run API cost unmeasured and the first-50-users plan proposed. Explicitly distinguishes NYU import scope, Google setup requirements and keyless source search from free generative AI. Documentation-only revision; prior 185-test/code/UI results remain unchanged.

## 2026-12-07 — Chatbot quality iteration + benchmark vs regular chat (Daniel + Claude)

**Iterating in the UI (screenshots in `docs/iteration/`):** quiz mode works and grades answers from the LBO capital-structure deck. Found: raw `**markdown**` asterisks (02), duplicate citation rows for the same lines (03, 06), the consent box resets for every new conversation (04, by design, but friction), and the tutor **led with the old syllabus due date (Dec 4)** for the extended LBO assignment and told the student to "check Brightspace", though the calendar *is* Brightspace (05, 06). Fixed: calendar-first conflict wording, bold rendering, citation merge by file + lines, stale-tab auto-reload. After (07): "due **today, December 7, 11 PM**", syllabus date noted as the older one.

**Benchmark (`docs/BENCHMARK.md`):** 12 PE Finance questions, same Claude Haiku 4.5 model, three conditions. App went 9 → 8 → 10 → **12/12** over four runs; each miss was read by hand and traced to search or citation checking (stemming, hyphenated slide titles, per-file cap, bullet quotes joined with punctuation). Final: regular chat no files 2/12; regular chat with every file pasted 11/12 (gave the stale Dec 4 date, no citations, $0.065/question); app 12/12 with 12/12 citations at $0.0105/question. Caveat: tuned on the same 12 questions.

**Cost:** token usage now logged locally per call (no content); `/api/usage` reports calls, tokens, dollars and active days. Today's total including all benchmark runs: 125 calls, $2.91 (most of it the paste-everything baseline).

**Remaining limits:** the final run called Dec 7 a "Saturday" (fixed: calendar text now states the weekday); per-conversation consent friction; a fresh question set is needed to show the fixes generalize. 196 automated tests pass.


## December 7 — review of Daniel’s chatbot-quality update

Reviewed PR #13 with the current first-use UI. Development checks found no Python regressions in the initial 200-test combination. Before merge, corrected two boundaries: saved calendar origin does not prove a live/newer Brightspace source, and future benchmark answers must be written with private permissions outside the checkout. Tutor receives an explicit New York current date for relative-date wording. Historical benchmark files and reported results remain Daniel’s evidence; this review did not rerun paid models or independently validate the source answers. Added a fictional test that runs the benchmark twice and checks private output placement, permissions and non-overwrite behavior.


## December 7 — new-user browser installation failure

Jacobo's fresh-user screenshot showed “Course import needs the optional local browser installed once by the app owner.” The matching source path is a ModuleNotFoundError importing Playwright. The prior fresh-test instruction launched plain python3 while the normal launcher prefers .venv; a different Python environment can explain the discrepancy, but the Mac's installed environments were not independently inspected. Calendar import remains independent. This is teammate feedback, not another outside participant.

Added explicit one-time Install Browser Tools.command: create/use project .venv, install Playwright/pypdf, download Chromium and verify its executable. No key/course-data access, paid API call or automatic installation from the web UI. Status exposes package/setup readiness without launching a browser on every poll. Missing package actions return actionable setup before starting/queuing a worker. Setup UI opens instructions and disables unavailable import actions; Chromium-not-downloaded receives distinct guidance. State is set before worker startup so an immediate failure is not overwritten by Working. Corrected fresh-test instructions to use .venv/bin/python.

Validation: all 189 Python tests pass, including missing-package/no-worker/no-queue, startup-error preservation, parent-module absence and readiness-not-connected checks. JS syntax, provider/keyless, motion, upcoming-date and class-identity checks pass. HTML unique-ID/script-target checks and installer bash syntax pass. Actual Mac dependency installation, browser launch, NYU login and course import still require local retest; none was performed in development.


## December 7 — liquid-glass survey revision

Jacobo rejected the flat layered onboarding blobs and supplied a short glossy liquid-orb recording as the motion reference. Replaced the blobs with an original local WebGL scene: deforming three-dimensional surface, moving blue/orange/white studio reflections, refraction and a subtle change across survey stages. The recording/player itself is not embedded or published. No new app dependencies, network assets, provider calls or student data are involved.

Survey questions now use a restrained dark layout, three-line progress indicator, rounded selection tiles with explicit checked state, staggered entrances and short selection pulses. Input targets stay still; existing question IDs, choices and save workflow are retained. Mobile uses a smaller art panel above the questions. Motion pauses off-screen, in hidden tabs, with the global pause control and for reduced-motion preference. Resolution is capped at 440px/320px, drawing at most 25fps; WebGL failure/context loss shows a static fallback without blocking the form.

Validation: 189 Python tests and all five JS checks pass (provider, existing motion, upcoming agenda, class visuals, new survey lifecycle). New coverage exercises stage changes, pause/resume, hidden tabs, off-screen state, reduced motion, unavailable WebGL, compilation failure and context loss. Exact-byte/MIME HTTP checks and HTML unique-ID/script-file checks pass. The shader was compiled and rendered offline via EGL at 0, 4 and 8 seconds and visually inspected; this is not a browser layout/performance or outside-user retest. Mac browser appearance and interaction still require review.


## December 7 — merge review, larger text and blue setup/chat refinement

At Jacobo’s request, reviewed Daniel’s PR #13 before UI work, corrected calendar-origin authority wording and private benchmark output handling, approved and merged via merge commit f45c861. Daniel’s benchmark/quality evidence remains attributed to him and was not rerun with a paid model here.

New user-requested changes: larger body/control text and 18–19px survey priorities; blue raised/inset setup surfaces inspired by the supplied light reference; transparent animated-orb exterior instead of a black square. Every setup step shares the blue material. The study view keeps class selection on the left, help/provider/thread/consent/source/repair controls and conversations, with a compact title, restrained dark-blue surfaces, subtle central orb and simpler composer. Responsive class navigation becomes a horizontal list on narrow screens.

Google report: source inspection did not reproduce a Google handler intentionally routing to Brightspace. The screenshot showed missing Google OAuth registration. Missing registration now opens explicit Google setup without a blank popup; ready accounts use a Google-only validated OAuth destination. Blocked popups do not start an OAuth attempt, errors close the blank popup, configuration refreshes readiness, and status stays visible after authorization. Existing Drive sync continues to use /api/drive/sync; unconfigured Drive opens setup step 3, never the Brightspace step. This is regression-tested routing, not proof of successful authorization on the student’s Mac. Google registration/allowed-account credentials are still required; none were supplied or created in this review.

Validation: 201 Python tests pass, and all seven JS checks pass (provider readiness, existing motion lifecycle, agenda, class visuals, rich text, survey lifecycle and Google/Drive routing). HTML IDs/script references/form ownership and exact-byte/MIME HTTP serving pass. Offline EGL compilation/render confirms the orb’s exterior pixels have zero RGBA and object pixels remain opaque. No browser visual/performance walkthrough, live Google login/folder import, outside-user retest or paid AI call was performed.


## December 7 — approved survey style across the workspace

Jacobo approved the blue survey design and asked for that same background texture, type scale, raised/inset surfaces and simplicity throughout the completed app. Shared blue styling now covers navigation, Home cards/actions, Calendar, materials, settings, dialogs and Study. Existing status colors and source/conflict disclosures remain meaningful.

Study replaces the separate particle scene and spark icon with the same liquid-glass shader as onboarding: a clear central blob above the welcome message, class navigation at the side, restrained composer and secondary provider/help-mode/thread controls under Conversation settings. All existing control IDs, class scoping, AI consent, source search, repair and conversation actions are retained. Study launch icons now use the same liquid image.

Rendering uses one local WebGL surface copied into visible 2D canvases, so adding class buttons does not create many GPU contexts. It draws at most 25fps with a maximum 440px desktop/320px mobile surface, and scales down when only small icons are visible. Newly inserted icons are observed; removed or hidden canvases do not keep the loop alive. Global pause, system reduced motion, hidden tabs and WebGL fallback/context-loss handling apply to every instance. No remote artwork, video, API call or dependency is added.

Validation: 201 Python tests pass; all seven JS checks pass. Updated motion checks exercise one GPU context shared across survey/study/icons, hidden-target exclusion, dynamic icon addition/removal, stage isolation, pause/reduced-motion and failure fallback. HTML IDs/control references/form ownership and exact-byte/MIME serving passed. JavaScript syntax passed. No rendered Mac browser review or outside-user retest was performed here; user’s supplied screenshots are the style reference, not a test of this new revision.


## December 7 — Home text-only glass actions

Jacobo requested a narrow Home styling adjustment based on the supplied translucent Inbox/Draft control reference. The four Home actions now have centered, consistently aligned 20px regular-weight labels, translucent neutral blue-gray glass, fine edge highlights and restrained inset/raised depth. Removed decorative pseudo-element glyphs and dynamic sync-arrow prefixes. The hero study button is text-only with the same glass treatment. Hands stay still at their touching position; study/survey liquid animation is retained. Existing button IDs and actions are unchanged.

Checks: JavaScript syntax, all seven existing JS checks and HTML unique-ID/control-reference checks pass. No Python changes; prior 201-test Python result remains the baseline. No rendered Mac browser check or new user retest performed.


## NYU freshman and senior sessions — reported by Jacobo

Two additional real outside-user feedback sessions, recorded from Jacobo's notes: U4 current NYU freshman (male), privacy/conversation focus; U5 current NYU senior, calendar/navigation focus. One session per participant, no retest. Session dates, timings, build, coaching and exact questions were not provided. Notes are paraphrases, not invented direct quotes or accuracy measurements. Files: docs/USER_TEST_04_NYU_FRESHMAN.md and docs/USER_TEST_05_NYU_SENIOR.md. These are separate from the earlier simulated personas. U3's Columbia form is still a blank template in the reviewed source and is not counted as completed here.

U4 asked where data goes and who can access it; local-storage wording helped. He liked the survey UI and wanted more conversational freedom and continuity. U5 requested distinct class colors and stronger class/date hierarchy, assignment-specific preparation, top-of-page tab navigation, a direct exit from connection setup, removal of the Home slogan, and clearer sectioned help.

Implemented: readable privacy disclosure in the survey and Help; visible saved conversations, class-scoped resumption and slow-response isolation; longer bounded recent history and latest-request-first tutor guidance; instruction-first retrieval for calendar-launched assignment preparation with missing/partial coverage metadata; stable class colors across Home/Study/Calendar and larger due-date labels; scroll reset on accepted navigation; Back to workspace without restarting/completing onboarding; Help entry buttons and FAQ sections; decorative Home slogan removed.

Validation: 206 Python tests pass, including five new cases for instruction precedence, class isolation, missing directions, fresh general/coding requests, assignment context and bounded history. All nine JS checks pass, including two new suites for navigation/exit, unsaved-goal cancellation, conversation resumption and async class-switch isolation. Existing provider, calendar/agenda, class art, rich text, Google and motion checks pass. JS syntax, HTML IDs/control references/form ownership and exact-byte/MIME asset serving pass. One initial regression exposed 'Explain more' losing its prior retrieval context; the follow-up detector was corrected and the full suite passed. No live paid provider run, rendered Mac review, outside-user retest or new benchmark was performed. Improved model behavior remains to be evaluated; prior benchmark scores and costs are historical, not results of these changes.


## Follow-up — distinct Home course images

Jacobo added participant feedback that repeated class-cover images with changed shading looked unprofessional despite the liked visual style. Recorded as additional feedback on the same sessions, not another session or retest; no individual participant attribution was supplied.

Root cause: 12 distinct visual IDs resolved through modulo four to four actual files. Corrected to a one-to-one eight-image pool, with a versioned local-storage mapping and collision repair for active classes. Images remain stable across reload/reorder and filters; arbitrary class names work. No tint/crop variants are used as substitute identities. More than eight simultaneous classes necessarily reuse this finite pool. Covers are clipped to their own card, with explicit image/gradient/title layering.

Added original static WebP assets in academic_assistant/static/: card-mountain.webp (alpine ridge), card-dunes.webp (desert at dusk), card-moon.webp (lunar surface) and card-ice.webp (Arctic ice channel). Built-in image generation used four separate generic prompts with no private content. Shared prompt: editorial photorealistic wide 3:2 course-card image, restrained cobalt/navy/silver palette, distinct subject silhouette, dark quiet lower third for HTML titles, no text/UI/symbols/logos/people/watermark/collage. Subject prompts respectively specified a misty jagged alpine ridge at blue hour; sweeping dusk dunes with silver highlights; a cratered lunar horizon against navy space; translucent vertical iceberg walls reflected in dark Arctic water. Original generated PNGs were retained; optimized local WebP files are the app assets.

Checks: 206 Python tests and all nine JS checks pass. The visual identity test now verifies eight distinct actual image URLs and asset existence, not only numeric IDs. Eight distinct image hashes and exact-byte/image-webp HTTP serving checks pass. New artwork was visually inspected as a contact sheet; full Mac layout review and participant retest remain pending.


## December 8 — conversations open only by explicit choice

Jacobo reported that refreshing the prototype reopened an old conversation and asked for a blank starting state with optional access to past chats. Removed automatic most-recent/per-class conversation resumption. App load and class changes now start with New conversation; the visible history selector explicitly loads a chosen saved thread. Existing conversations are retained locally, not deleted. A slow history response is ignored after switching classes or starting a fresh conversation; invalid cross-class selections are rejected before requesting history.

Profiles are local server-side data directories, not browser accounts: a genuinely fresh data directory has separate conversations, while another person using the same Mac/data profile can still access its saved history. Incognito alone does not create a fresh local profile. No remote multi-user account isolation is claimed.

Validation: all nine JS checks and JS syntax pass. Updated conversation cases verify no automatic history request on first class selection, explicit history open, stale-response suppression and cross-class rejection. No Python behavior changed; the preceding 206-test Python result remains the baseline. Actual Mac visual walkthrough remains pending.

## December 8, 2026 — focused study tools and default learning memory

Jacobo requested implementation of the proposed workflow improvements, with concise answers and expandable tools. His follow-up explicitly made learning memory part of the normal experience rather than opt-in. This is an implementation/fixture record, **not an additional outside-user session or a live retest**.

- Added Study tools: assignment briefs, time-budget session-plan requests, editable same-class learning memory, and local source-version comparisons. Evidence review permits at most one additional targeted local search after the initial bundle. No extra model call is made for the learning observation.
- Learning observations require a bounded quote present in the current student's message; allowed automatic statuses are needs practice/practised, not mastery. Student-confirmed corrections take precedence. This validates provenance of the quote, not accuracy of the model's learning assessment.
- Tool controls draft a request without sending. Normal AI-off/provider/consent gates still apply. Relevant learning notes are named in the consent disclosure. Local memory edits/source comparisons require no key or cloud call. The latest student request can replace a drafted tool request.
- Re-import retains the last five text comparisons for each source, up to 1,200 characters per side. It establishes future version history; it cannot recover already-overwritten material or silently resolve a date conflict.
- Guarded late chat responses after class/new-conversation changes. Existing blank-by-default chat and explicit history opening remain.
- Validation: **215 Python tests passed**, including 9 new tests for learning correction/isolation, evidence-search bounds, source version history, time budgets, actual chat payloads, assignment directions, and protected endpoints. **10 JavaScript checks passed**, including tool drafting/explicit send and stale-response guards. app.js syntax, unique HTML IDs, JS ID references and non-nested forms passed. Two existing tests were adapted to the new helper dependency and bounded additional retrieval; the unrelated-question and history-isolation assertions remain.
- No paid model call, live Brightspace/Google authorization or real student data was used. Live Claude/OpenAI output quality, learning-observation quality, plan compliance and Mac/mobile appearance are pending Daniel's acceptance check in `docs/DANIEL_STUDY_TOOLS_TEST.md`.
- Updated observable workflow and tool contracts in `docs/STUDY_TOOLS_WORKFLOW.md`. Daniel's PR #16 remains separate and is not claimed as merged by this entry.

## December 8, 2026 — opt-in notification emails and redesigned preview

Jacobo approved implementing deadline digests, changed-material updates and optional practice progress, and requested a clearer visual email. Added a compact navy/white email template with two expanded deadline cards, bold times, class accents and one optional practice card/next step. Plain-text fallback has no images or trackers. The specimen is fictional and is not a real user test or sent message.

- Last survey screen offers opt-in email without changing the three-question goal flow. Setup & help includes categories, frequency, address, local delivery time/timezone, lookahead, preview and an explicitly confirmed test action. Email progress defaults off. Calendar Mark done suppresses reminders, with Undo.
- Local worker checks saved selected-class deadlines, captured material changes and actual recorded practice results. No model call or automatic live connector sync is made to compose/send a digest. AI-assessed structured practice counts are validated/calculated and labelled, not treated as official grades; manual results are student-recorded. Scores can be removed from future reports.
- Encrypted configurable SMTP sender, opt-in gate, private delivery ledger, duplicate suppression and uncertainty pause implemented. Closing the app or sleeping the Mac prevents scheduled delivery. No hosted sender, real inbox delivery, spam placement or email-client visual compatibility is claimed.
- Validation: **230 Python tests passed** (215 prior + 13 notification fixtures + 2 endpoint checks) and **11 JavaScript checks passed**. Tests use mocked SMTP/provider calls. Coverage includes opt-in validation, course boundaries, timezone/all-day times, stale/conflicting data, completion/undo, schedule/deduplication, failed-send handling, scores, private changed-material metadata, encrypted multipart MIME, API token/confirmation safeguards and no-send previews. Python/JS syntax and HTML IDs/form ownership/control references pass. Targeted follow-up checks cover survey back/forward validation and resetting practice-result controls on class changes.
- **No actual email was sent, no paid AI call was made, and no outside-user retest was performed.** Sender credentials and a live Mac/inbox test remain pending. See docs/NOTIFICATIONS.md for exact contracts and Daniel's acceptance steps.

## December 8, 2026 — hosted reminder service (initial validation)

Implemented `hosted-notifications/` with pinned Next.js/Workflow/Blob dependencies, Resend sender adapter, email verification, private per-device records, durable timezone scheduling, scoped unsubscribe, current-snapshot checks, delivery reservations and provider idempotency keys. Added the local client/setup connection, minimal-data sync, delivery-state refresh and explicit 60-second hosted test. Reminder scheduling makes no AI call. Local SMTP is not used as a hosted fallback. Automatic sync cannot undo an email unsubscribe; explicit off→on is required.

Validation to this point:

- **238 Python tests** (230 previous + 7 hosted-client fixtures + 1 endpoint guard) and the existing **11 JavaScript checks** passed across full/targeted runs; source syntax and HTML form/ID references passed.
- **10 hosted-service tests passed**, including 50 simultaneous duplicate-send attempts (one send), verification expiry/rate limits, token isolation, unsubscribe persistence, changed data/generations, provider uncertainty, whitelisted payloads, 100 scheduling dates, DST spring/fall and Sunday timing. The storage and mail adapters were mocked in these tests; these do not establish live delivery.
- Production build passed with the generated durable workflow routes. First deployment `dpl_CNasELbh5S7JqwaQsYtPuiw1GN77` reached READY. An authenticated platform health check returned configured sender/storage and durable-workflow scheduling.
- Unauthenticated health and API probes returned Vercel's outer 401 protection response. Automatic approval review rejected removing this SSO boundary; it remains unchanged pending Jacobo's explicit approval. No workaround, exposed bypass token or copied session was used for the local app.
- Jacobo supplied the test recipient privately and configured the sender key directly in the hosting dashboard. He reported/showed receipt of Resend's own Hello World sample. **That sample is not evidence that Academic Weapon's service sent a reminder.** No Academic Weapon verification or scheduled email has been sent at this validation point. Live Blob/queue/provider/inbox checks remain pending the access decision and must be recorded separately.

Source lives on the prototype branch; Daniel's separate PR #16 is not merged by this revision. The service's sender sandbox and beta allowlist are initially owner-only, not tested for other students' addresses. No participant session/retest is invented by this engineering log.


## December 8, 2026 — protected browser connection, no SSO removal

Resolved the access-design decision by retaining Vercel SSO. The local app opens a protected browser connection; it passes short-lived request packets only to the exact service origin/window/nonce. Vercel cookies stay in the browser, never copied into the app. Device-token and approved-email verification remain required. Already synchronized cloud schedules can continue with the Mac closed; new changes and cancellation wait for authenticated sync. Private beta participants require authorized Vercel access, including for email unsubscribe links. This is not public student enrollment.

- Added a protected owner self-test with fictional assignments, scores off, verification controls, one explicit 60-second durable test and a Stop test reminders action. Verifying a replacement device for an email deactivates the prior subscription to prevent duplicate reminders after reinstall/profile tests. No source documents or conversation text are synchronized.
- Validation: full **240 Python tests passed**, **12 JavaScript checks passed**, **11 hosted-service tests passed**, and the protected production build passed. New cases cover bridge packet matching/expiry, token redaction, exact origin/window/nonce handling, declined-send confirmation and verified replacement-device cleanup. Hosted tests use fake storage/provider adapters, not a live-delivery claim.
- Protected deployment `dpl_9awesdEzEiRNzWchSNYTvAGbFwEQ` reached READY. Visiting its private self-test in the cloud browser visibly redirected to Vercel login, confirming the outer protection remains enabled. No login cookies, bypass tokens or sender secrets were copied.
- **Actual application verification email, live private-store writes, durable wakeup, provider delivery receipt and recipient inbox remain pending authenticated browser testing.** No Academic Weapon test email was sent in this check. The earlier Resend Hello World screenshot is a provider setup sample only. This engineering check is not an outside-user test or retest.


## December 8, 2026 — live protected reminder attempt and packaging failure

Signed into the private self-test through Vercel's ordinary protected browser flow. Academic Weapon sent its own verification email; the recipient entered the code through secure browser authentication and the page showed Verified. Gmail confirmed that application verification message in the inbox. This is separate from Resend's Hello World sample. The private-store verification/snapshot writes and durable test startup therefore ran live.

The first 60-second test woke on the hosting platform, but failed before sending: application steps were absent from the workflow registration manifest. Runtime logs reported the unregistered plan/send steps. No reminder reached the inbox. The test subscription was switched off and the page confirmed off. No protection change was made.

Changed workflow directives to standalone lines recognized by the installed compiler, and kept explicit workflow start calls in the API entrypoint. Added a postbuild manifest check requiring both workflows and all four application steps. The check reproduced the missing-step failure before the directive fix, then passed with 23 registered steps (including the four application steps) and two workflows. A corrected protected deployment and another real delayed test are pending at this log point.


## December 8, 2026 — first actual reminder receipt; storage follow-up

Corrected deployment `dpl_6s79ML76Cgr8RJ6RpqA5hpptawvL` reached READY. The second protected 60-second test invoked the registered planning/sending steps and an Academic Weapon fictional-assignment reminder reached the authorized Gmail inbox at approximately 11:46 AM ET. Gmail contained both HTML and plain-text parts. This establishes actual receipt for that message, not a guarantee of future delivery, mobile rendering, or complete source coverage.

The live test then found a storage issue not represented by the memory adapter: the delivery record stayed reserved and an off update returned a conditional-write conflict. No duplicate resend was attempted to repair that record. Added fresh uncompressed private reads (Accept-Encoding: identity), rejection of weak/missing write versions and bounded conflict backoff while preserving conditional writes. A storage-adapter regression and all 11 prior hosted tests pass (12 total); the production build and registration check also pass. Cleanup and another live check are pending the corrected deployment at this point.

Inspection of the received HTML found that the sandbox email provider inserted an open-tracking pixel and a click-redirect link, even though our template adds neither. Therefore the delivered sandbox message must not be described as tracker-free. Before a broader release, review sender-domain tracking settings with the provider. No private address, signed unsubscribe URL, authentication code or raw email headers are committed in this log.


## December 8, 2026 — final protected delivery and cleanup check

Deployment `dpl_J3NdqXqD6y8uHSX8Xqa5pgDBfsro` reached READY with Vercel SSO unchanged. The fresh uncompressed private-read correction allowed the previously failing off update to persist; a subsequent status refresh showed off. An additional 60-second test then ran its planning, sending and receipt steps. Gmail independently confirmed the second actual fictional-assignment reminder in the inbox at approximately 11:50 AM ET. The delivery ledger persisted accepted for this final message. The earlier message's historical reserved entry was retained, not rewritten into a fabricated success record.

After the final send, Stop test reminders succeeded and another status refresh confirmed scheduler off. No fictional daily reminders were intentionally left enabled. No duplicate repair resend was performed; the two received reminders came from two separately requested test runs. The initial packaging-failed run sent none. The final provider status available to this test was accepted, not a verified delivered event; inbox receipt is independently established by Gmail. Email reading/inspection is not represented as the user personally reading it.

Checks: **240 Python tests**, **12 JavaScript checks**, **12 hosted-service tests** and production build/registration integrity check pass. The last build checks both workflows and all four application steps. Live checks establish protected browser sign-in, application email verification, private snapshot writes, hosted delayed wakeup/send, persisted acceptance, actual Gmail receipt and off persistence for this owner-only fictional test. They do not establish unrestricted student rollout, all email-client rendering, a full Mac local-popup walkthrough, future daily/weekly clock delivery, live coursework completeness or long-term uptime. The sender sandbox remains owner-only; provider-injected tracking is documented above. Daniel's separate PR #16 remains unmerged.
