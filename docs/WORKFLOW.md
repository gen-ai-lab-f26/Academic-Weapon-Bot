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
