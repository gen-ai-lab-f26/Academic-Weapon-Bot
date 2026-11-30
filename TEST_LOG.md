# Evaluation and testing log

## 2026-11-28: foundation checks
Command: `python3 -m unittest discover -s tests -v`
Result: 9 tests passed in the development environment. Fictional inputs only; no source connections or model calls.

Covered: saved profile reload after preferences change; profile storage inside checkout rejected; setup required before planning; equivalent timezone instants agree; conflicting dates flagged; dates without timezone incomplete; stale sources labeled; missing sources/mixed assignments handled; absent references and future retrieval times flagged.

Additional smoke check: ran terminal setup with fictional numbered answers, then a separate plan command. Confirmed persisted preferences and zero network calls. Passed. Not yet tested on either teammate's Mac.

## Fair baseline plan — NOT RUN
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

## Outside testers — NOT RUN
Recruit 2–3 students outside Jacobo/Daniel's team. Give tasks without coaching. Record anonymized observations, failures, changes and retests. Keep personal course content out of this log.

## Real failure caught and fixed
[Pending actual user testing. Do not invent a failure.]

## 2026-11-29: template-repository transfer
Copied the runtime and tests into Academic-Weapon-Bot while retaining the professor's website configuration/layout. Original history remains in academic-weapon-j-d. Re-ran `python3 -m unittest discover -s tests -v`: all 9 tests passed in the development environment. Compared runtime files with the original local starter: unchanged. No private profiles, course files, tokens or credentials were transferred. Mac and outside-user tests remain pending. GitHub Pages build/render validation is pending after merge and enablement.

## 2026-11-30: local Brightspace access probe
Added an optional Playwright-based, student-driven homepage connection test. Ran `python3 -m unittest discover -s tests -v`: all 16 tests passed in the development environment (9 existing + 7 new). New checks cover course-URL validation, sanitized/deduplicated navigation, rejection of login/wrong-course states, rejection of missing navigation, partial-coverage labels and local private-file persistence, unsafe path rejection, and symlink escape rejection before filesystem creation. CLI `--help` smoke check passed. Tests used fictional data only and did not connect to NYU. Live login, actual NYU navigation selectors, browser execution on Mac, session reuse and expiry, assignment/file import and product benchmarking remain untested. No student content or browser session is committed.
