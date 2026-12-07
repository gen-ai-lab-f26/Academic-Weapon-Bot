# Academic Weapon Bot — product intent

**Team:** Jacobo Bustos and Daniel · **Updated:** December 7, 2026

## User and problem
Daniel is an NYU Stern senior taking six courses. Deadlines, assignment instructions, slides and lecture guidance live in different places. Finding the right context to understand an assignment or study for an exam takes repeated gathering. His baseline took 3 minutes to scan deadlines and another 5 to interpret one assignment’s files; some method guidance existed only in lecture notes. [Baseline](docs/BASELINE.md)

## Before and after
**Before:** check course pages, download files, locate lecture notes and paste context into a chatbot. In Daniel’s single baseline run, plain ChatGPT omitted one of two assignments; connected Claude handled deadlines well but lacked lecture guidance.

**With Academic Weapon:** save study goals, select semester classes, connect Brightspace calendar/course sources and optionally a dedicated Drive transcript folder. Inspect missing sources, upload information by class, view dates and ask the class study partner questions. It retrieves saved excerpts, personalizes explanations and shows sources. Coverage can be partial.

## Core claim and differentiation
**Claim to test:** a persistent class workspace reduces repeated context gathering and connects assignment requirements to lecture guidance better than a general chatbot given the same materials. Our value is class-scoped retrieval, missing-source recovery, calendar context and traceable evidence. Broad accuracy/time superiority remains unproven.

## Working prototype and human checks
The local dashboard includes guided setup, source uploads/categories, calendar, Claude/OpenAI class chat, optional effort estimates and keyless source search. Relevant assignments/slides/transcripts are favored for study; announcements/assignment dates/syllabi for deadline questions. Priority does not establish authority. Students review conflicting dates and important source passages. Quote checks confirm wording exists, not truth or relevance. No autonomous submissions or grade/calendar changes.

Files, profiles, conversations and keys stay outside GitHub on the Mac. Consented AI sends questions, preferences, recent messages and excerpts to the selected provider; public research requires separate consent. Imports/local search make no AI calls. Google setup/authorization and remaining syllabus recovery need further verification. The course connector is NYU-specific; Purdue UI feedback does not prove Purdue integration.

## Evidence and riskiest assumption
185 automated tests pass. Daniel recorded real model/import/retrieval failures and fixes. Two outside students gave feedback. In a reported NYU retest, the student found the app good overall but still disliked API payment/setup and some organization; source accuracy and time savings were not measured. [Testing log](TEST_LOG.md)

**Risk:** gathering/retrieving enough relevant evidence with little enough setup to beat students’ existing workflows. Missing files and API payment remain barriers. Keyless mode provides excerpts/manual chatbot handoff, not free generative AI.

## Measured improvement over a regular chatbot
Same model, same 12 PE Finance questions, answer key from the syllabus, decks and Brightspace calendar ([method and raw results](docs/BENCHMARK.md)):

| | Correct | Verifiable citation | Cost / question |
|---|---|---|---|
| Regular chat, no files | 2/12 | 0/12 | $0.0008 |
| Regular chat, every file pasted | 11/12 | 0/12 | $0.065 |
| Academic Weapon, first run | 9/12 | 11/12 | $0.009 |
| **Academic Weapon, after 3 fix rounds** | **12/12** | **12/12** | **$0.011** |

Against a cold chatbot the improvement is large (2 → 12 of 12). Against a student who pastes every file, recall is similar (11 vs 12), so the measured advantage is **a checkable citation on every answer, the correct extended deadline (pasted-files chat gave the stale syllabus date), about 6× lower cost per question**, and no re-pasting. Caveat: fixes were tuned on these same 12 questions, and this is one class and one student's files; a fresh question set is the next check.

## Whether students keep using it after setup
**Not yet measured; no retention claim.** Setup was completed by Daniel and outside testers in supervised sessions only. Plan: (1) the local usage log timestamps every AI call without content, and `/api/usage` reports distinct active days since first use; (2) ask each outside tester and Daniel to keep the app through finals; (3) check on Dec 15 and Dec 22. Success = at least half of setup completers use it on 3+ separate days in the two weeks after setup. The main risks to retention are the API key/payment step and adding files by hand.

## Costs and first 50 users
AI uses the configured provider’s API account, separately from consumer subscriptions.

**Measured API cost (Dec 7, Claude Haiku 4.5 at $1/$5 per million input/output tokens; token counts logged locally per call, no content):**
- One study-partner question: **~$0.01** (≈5,500–6,500 input tokens of retrieved excerpts + answer; $0.009–$0.011 across four benchmark runs of 12 questions).
- One study session (≈10 questions): **~$0.10**. A heavy finals week (≈100 questions): **~$1**.
- The same model with every class file pasted into each question costs **~$0.065 per question (about 6× more)**, because it resends ~64k tokens each time.
- Syncing Brightspace and importing files make no AI calls. Effort estimates are a separate, optional call.
The app keeps a running total at `/api/usage` (calls, tokens, dollars) so these figures can be rechecked.

**Proposed rollout:** five supported NYU classmates, fifteen peer referrals after fixing setup failures, then thirty through student groups. Provide a setup guide/team support contact; track completed setup, repeat use and support time. This plan is not executed.

## Boundaries
Deferred: push/email reminders, direct Granola ingestion, full-course automatic understanding, hosted multi-user accounts and cross-institution imports. Immediate goal: reliable source-backed class help with honest coverage limits.
