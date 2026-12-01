# Evaluation and testing log

## 2026-12-01: local dashboard iteration
Added a loopback-only local web UI for existing foundation capabilities: three-step onboarding, editable local priorities, overview, fictional saved-deadline checks, actual local snapshot summaries and a workflow preview. Does not change INTENT.md or integrate an AI model. Also separates README setup from follow-up commands to address Daniel's reported paste-while-prompting problem; user retest pending.

Ran `python3 -m unittest discover -s tests -v`: 17 tests passed (9 foundation + 8 HTTP/dashboard checks) in the development environment. Covered profile save/reload/change across requests, no-profile handling, invalid input without overwrite, required API token and origin/host checks, sample conflict/agreement/missing outcomes, static path isolation, safe snapshot summaries and oversized question rejection. Fictional data only; these do not replace the five structured product checks or outside testing.

Browser E2E/visual checks: BLOCKED, not passed. Playwright's expected browser executable is absent; the system Chromium launcher also points to a missing executable. No successful browser execution or screenshot was produced. Do not claim verified mobile rendering or completed browser onboarding until retested on a working browser/Mac. No live Brightspace, Granola, calendar or AI-model tests were run.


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
