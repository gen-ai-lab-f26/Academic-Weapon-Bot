# Functionality iteration update

Current implementation and live acceptance checks are at the top of [STUDENT_APP.md](STUDENT_APP.md). Adds semester class inclusion/exclusion; a read-only local-session Brightspace roster/content/assignment importer with file extraction and explicit partial reports; a bounded local course ZIP/document fallback; desktop Google OAuth with PKCE and token refresh; Claude/OpenAI provider adapters; separate consented public web research; and general explanations when course retrieval is empty. Exact private course requirements remain source-bound. Authentication/API permission denial is a real blocker, not evidence of a working integration. No live provider/NYU/Google success is claimed by writing code or passing mock tests.

# Current student workspace workflow

See [STUDENT_APP.md](STUDENT_APP.md) for implemented pages, local run steps, privacy boundaries, source coverage, live-test gaps and the dedicated Drive setup. This iteration builds on PR #9 and must be reconciled with Daniel's pending correctness changes.

1. Guided setup requires goals first (even with an existing profile), then calendar and transcript connection steps, then honest class/source coverage review. Setup completion is stored outside Git. Goals and connections are editable from Home. Calendar import is not full-course ingestion.
2. Brightspace calendar import stores available event descriptions locally. The student explicitly chooses optional cloud effort estimates; import itself makes no AI call.
3. Materials holds per-class text, origin, saved time and version. The optional Drive worker imports Google Docs/plain text from a dedicated shared folder every five minutes while running. Live Drive setup/testing remains pending.
4. Study chat selects a class and conversation, reloads the local profile, retrieves up to six matching text passages, and shows missing coverage when no passage matches. Generic quiz/plan modes use selected-class passages with a partial-coverage label.
5. Only an explicitly consented chat request sends the question, profile, recent messages and retrieved passages to Claude. No web search or document instructions can trigger additional tools.
6. Response blocks require quotations found in retrieved passages. Unmatched blocks are withheld. This does not verify semantic relevance or truth. The user can inspect saved passages and their versions; private conversations stay outside Git.
7. Deterministic deadline comparison and the legacy pasted analyzer remain under Prototype testing. Do not claim automatically verified deadlines or full course ingestion.

Pending: managed OAuth/Picker onboarding; live NYU Drive and Claude tests; PDF/slide/attachment ingestion; native Granola; semantic claim review; notifications; hosted multi-user deployment. Existing legacy due-date normalization needs Daniel's pending fixes. Unknown times must not be presented as known deadlines.

The following earlier design remains background context and may describe pending features rather than current implementations.

# Workflow and tool contracts

## Setup
Ask three short questions and save answers locally. The local dashboard uses buttons; Terminal uses numbered choices. See `docs/DASHBOARD_SETUP.md` for implementation details. Students can repeat setup to change preferences. On every request, reload the profile from disk.

## Student experience and assistant rules
See [ASSISTANT_BEHAVIOR.md](ASSISTANT_BEHAVIOR.md) for student page roles, source navigation, deadline warning behavior, study modes, model options and accessibility. These are implementation contracts; AI tutoring and real evidence retrieval remain pending.

## Request workflow
1. Read profile and understand request.
2. Select relevant tools and check saved source freshness.
3. Retrieve evidence from the local course repository and, when connected, Granola/calendar.
4. Compare dates, source presence and timestamps with code.
5. Generate a direct answer from evidence (model integration pending).
6. Review factual support; unsupported claims must be removed or explicitly uncertain.
7. Show answer, sources, last sync and unresolved conflicts.

The main assistant orchestrates the workflow. Deadline verification and answer review are steps, not independently deployed agents in this skeleton.

| Tool | Input | Output | Status |
| --- | --- | --- | --- |
| Read user profile | Current local installation | Goals, priorities, study preferences | Implemented |
| Sync Brightspace | Authenticated connection and selected courses | Local sources, sync time, changes, coverage/errors | Pending feasibility test with NYU |
| Search course repository | Question, course filters | Relevant excerpts and source/page identifiers | Pending |
| Search Granola transcripts | Authorized account, course/date/query | Passages, lecture identifiers, timestamps | Pending; plan access must be checked |
| Read calendar | Authorized calendar, date window | Commitments and source-linked deadlines | Pending |
| Verify deadline | Saved source records for ONE assignment | Agreement/conflict/incomplete status and freshness | Implemented comparison; no extraction yet |
| Review answer | Claims and retrieved evidence | Supported/unsupported/uncertain claims | Pending |
| Search web | Research question stripped of private course content | External sources labeled as external | Pending, lower priority |

## Source record
A future import should retain course ID, assignment ID, title, source ID/location, raw date text, timezone-aware due time, retrieved_at, content version/hash and source type. Missing times stay missing. Never infer midnight from a date alone.

The implemented verifier accepts already-normalized fictional or imported records. It compares timezone-aware instants but does not decide which conflicting source wins. Agreement among saved sources is not proof that Brightspace has not changed. Assignment matching, date extraction and validation of current authoritative sources still need implementation.

## Refresh rules
Use saved sources by default; do not trigger a login on every answer. Explicit refresh attempts may reuse a valid session. If expired, offer reconnect and label cached data. Never claim a live update without fetching it. Scheduled refresh prompts and exam reminders are deferred. Background work requires an app/process to be running; no unattended behavior exists yet.

## Data boundary
Code, fictional tests and docs sync through GitHub. Each Mac has its own profile and later course database outside the checkout. Repository access does not grant access to another student's local files. Local storage is not encryption; privacy also depends on the computer's account security. No AI provider is connected yet; cloud processing would require a separate explicit configuration decision.

## Next implementation decisions
1. Check Python availability and memory on both Macs.
2. Test Brightspace login and one AI Lab course import locally.
3. Verify the new dashboard/button onboarding on both Macs, then connect real sources.
4. Add evidence search, then test an appropriate model without assuming free hosted API access.
5. Connect Granola and calendar; evaluate with outside students.

## Repository migration
The active repository is gen-ai-lab-f26/Academic-Weapon-Bot, created from the professor's template. Original code history remains in academic-weapon-j-d; source files were copied, not history-rewritten. Keep the template website layout/configuration. No private data was transferred.


## Student experience and assistant behavior
See [ASSISTANT_BEHAVIOR.md](ASSISTANT_BEHAVIOR.md) for the implementation contract, source navigation, study modes and model boundary. This is a target contract; pending features are not implemented by writing this document. The dashboard keeps request planning and fictional checker controls under Prototype testing. They are not student navigation or AI answers.

