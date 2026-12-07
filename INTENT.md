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
189 automated tests pass. Daniel recorded real model/import/retrieval failures and fixes. Two outside students gave feedback. In a reported NYU retest, the student found the app good overall but still disliked API payment/setup and some organization; source accuracy and time savings were not measured. [Testing log](TEST_LOG.md)

**Risk:** gathering/retrieving enough relevant evidence with little enough setup to beat students’ existing workflows. Missing files and API payment remain barriers. Keyless mode provides excerpts/manual chatbot handoff, not free generative AI.

## Costs and first 50 users
AI uses the configured provider’s API account, separately from consumer subscriptions. **Actual complete-run cost and repeated-run average remain unmeasured.** Measure model/token usage and charges before claiming a budget.

**Proposed rollout:** five supported NYU classmates, fifteen peer referrals after fixing setup failures, then thirty through student groups. Provide a setup guide/team support contact; track completed setup, repeat use and support time. This plan is not executed.

## Boundaries
Deferred: push/email reminders, direct Granola ingestion, full-course automatic understanding, hosted multi-user accounts and cross-institution imports. Immediate goal: reliable source-backed class help with honest coverage limits.
