# Academic Weapon

Know what you owe, how heavy it is, and what your professor said about it in class, in one place.

[Code](https://github.com/gen-ai-lab-f26/Academic-Weapon-Bot) · [Testing log](https://github.com/gen-ai-lab-f26/Academic-Weapon-Bot/blob/main/TEST_LOG.md) · [Baseline](https://github.com/gen-ai-lab-f26/Academic-Weapon-Bot/blob/main/docs/BASELINE.md)

**Status: working local prototype.** Paste an assignment, its syllabus and your lecture notes; get an effort label, a traced due date and the exact lecture lines that matter. Automatic Brightspace and Granola import are next.

## Who it's for
**Student:** an NYU Stern senior taking six courses (Daniel, a team member) who checks each course page separately and records lectures in Granola. 2–3 outside NYU students are testing it before the demo.

**The problem is not finding dates.** In our timed baseline, scanning all six courses for deadlines took 3 minutes. Understanding one assignment well enough to judge its size took another 5. And the professor's guidance on *how* to do the work lived only in lecture notes, not in Brightspace or the six attachments.

**With Academic Weapon:** one card per assignment with a light / medium / heavy effort label and a one-line reason, a due date traced to the source text, and the professor's own words from lecture attached to the assignment they are about.

## See it work
![Academic Weapon dashboard: an assignment card with a heavy effort label, a traced due date and verified lecture quotes](screenshot-dashboard.png)

*Screenshot uses an invented sample assignment. 90-second demo video: [link pending].*

## How it works
1. Paste the assignment text, optionally the syllabus, and your lecture notes into the Assignments tab.
2. One call to Claude (Haiku) extracts each assignment, an effort label and candidate lecture quotes.
3. **Code checks every claim before you see it:**
   - each lecture quote must appear word for word in your notes, or it is removed and shown as *removed: not found in your notes*;
   - each due date must trace to a phrase in the assignment or syllabus, or it is shown as *due date not found in source*; when the source has no year, code (not the model) picks it.
4. You review the card. Nothing is submitted, scheduled or changed for you.

Everything runs on your laptop. Your profile, key and pasted text stay off GitHub.

## Evidence
### Baseline: what a student does today ([details](https://github.com/gen-ai-lab-f26/Academic-Weapon-Bot/blob/main/docs/BASELINE.md))

| Approach | Time and effort | What it missed |
| --- | --- | --- |
| Brightspace by hand | 3 min to scan 6 courses; +5 min to read one assignment's files | Lecture-only method guidance |
| Plain ChatGPT | ~8 min downloading and pasting; wrong lecture note on first try | Silently dropped one of two assignments |
| Claude with email and calendar connected | Near-zero setup; strong on deadlines | Lecture guidance (no notes) |
| **Academic Weapon** | Paste once | Quotes and dates verified in code; still needs manual paste |

### Product checks (Dec 6, real course materials, Daniel)

| Check | Result |
| --- | --- |
| Effort label and reason on a real reflection assignment | Pass: medium, due date traced to the source |
| Lecture notes left empty | **Guardrail pass:** model produced 3 "lecture quotes" with no notes; all 3 removed |
| Real LBO assignment + lecture notes | **Fail, then fixed:** all 6 real quotes wrongly removed; fixed and retested (below) |
| Due date with no year ("Friday, December 11") | **Fail, then fixed:** model guessed the wrong year; year now set in code |
| Automated tests | 56 passing (verification, key handling, local-only storage) |

### Outside testers
[3 NYU students outside the team, uncoached, Dec 7. Results pending.]

### What broke, and what we changed
**Real lecture quotes were rejected.** On a real LBO assignment with real notes, all 6 quotes were removed, including formulas that were in the notes. Cause: the notes used a math minus sign (−), a times sign (×) and bold markers, and the model added lead-in words. Fix: the prompt now requires exact excerpts, and the checker ignores typography but never words. Retest: the quotes, including the formulas, came through. [Details in the testing log.](https://github.com/gen-ai-lab-f26/Academic-Weapon-Bot/blob/main/TEST_LOG.md)

## What it costs
About $0.001–$0.02 per Analyze click, estimated from Claude Haiku's token prices; not yet measured over repeated runs. At 50 students analyzing 10 assignments a week (500 clicks), roughly $0.50–$10 a week. Each student uses their own key; there is no server to pay for.

## Our call
**Promising, not finished.** The verification works and caught real model errors on real coursework. The core value, linking lecture notes to assignments, works when the student pastes the notes. The riskiest step is still automatic import from Brightspace and Granola (Granola's API needs a paid plan); until then, pasting is the honest version.

## Build log
### Foundation · November 28
Terminal onboarding, local preferences, request planning and saved-deadline comparison. 9 tests.

### Template migration · November 29
Moved into the class template repository; product brief (INTENT.md) drafted.

### Dashboard and testing plan · December 1–4
Local browser dashboard and Brightspace sign-in probe; outside tester plan; Mac browser test of the dashboard; timed baseline against Brightspace, ChatGPT and connected Claude.

### Assignments view · December 6
AI effort labels with quote and due-date verification, local key storage, dark interface. Two real failures found and fixed the same night.

### Final demo · December 8
[Pending.]

## Who did what
**Daniel:** product brief sections, outside tester plan, Mac testing, timed baseline, Assignments view (built with Claude Code) and its real-use testing and fixes.

**Jacobo:** [to confirm] foundation and template transfer, local dashboard, Brightspace access probe, requirements audit.

Models and tools: Claude Haiku at runtime; Codex and Claude Code for implementation; Python standard library plus the `anthropic` package.
