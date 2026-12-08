# Academic Weapon

The assignments in your Brightspace calendar in one view, with optional light / medium / heavy effort estimates and the lines from your lecture notes that mention each one.

[Code](https://github.com/gen-ai-lab-f26/Academic-Weapon-Bot) · [Testing log](https://github.com/gen-ai-lab-f26/Academic-Weapon-Bot/blob/main/TEST_LOG.md) · [Baseline](https://github.com/gen-ai-lab-f26/Academic-Weapon-Bot/blob/main/docs/BASELINE.md)

**Status: working local prototype.** One click imports the upcoming assignments available in your Brightspace calendar; effort estimates from Claude are a separate, optional step. Paste lecture notes into any assignment to pull out lines that mention it. Automatic Granola import is next.

*Limits: an assignment that a professor never put on the Brightspace calendar will not appear. Quote checking confirms that a quote's wording appears in the notes you pasted; it does not confirm that the line is relevant or correct.*

## Who it's for
**Student:** an NYU Stern senior taking six courses (Daniel, a team member) who checks each course page separately and records lectures in Granola. 2–3 outside NYU students are testing it before the demo.

**The problem is not finding dates.** In our timed baseline, scanning all six courses for deadlines took 3 minutes. Understanding one assignment well enough to judge its size took another 5. And the professor's guidance on *how* to do the work lived only in lecture notes, not in Brightspace or the six attachments.

**With Academic Weapon:** press Sync and the assignments in your Brightspace calendar appear by week and day. Press *Estimate effort with Claude* to add a light / medium / heavy label and a one-line reason to each. Open any assignment to add lecture notes; lines Claude picks out are shown only if that exact wording appears in your notes.

## See it work
**[▶ Watch the 90-second demo](https://drive.google.com/file/d/1hkgLZnM2dvBb7JVerEBKXnCT8moxXNrw/view)**

![Academic Weapon home screen on the current build: Sync Brightspace, Connect lecture notes and setup actions above the student's class cards, each showing saved syllabus and slide files](product-screenshot.png)

*Screenshot: current merged build on December 8, 2026, from a real student workspace; no emails, keys or private messages shown.*

## How it works
1. **My week:** Sync Brightspace reads your private Brightspace calendar link (or an uploaded .ics file) and lists the upcoming assignments in it by week and day. Syncing sends nothing to Claude. Events with only a date show *Time not provided* rather than a made-up time.
2. **Optional:** *Estimate effort with Claude* sends each assignment's title, course and description to Claude (Haiku) for a light / medium / heavy label with a reason. The button says what is sent and that it uses API credits; labels are cached, so later syncs do not re-send unchanged assignments.
3. **Add lecture notes** on any assignment opens it in the Assignments tab: paste notes, and Claude proposes the lecture lines that matter.
4. **Code checks quotes and dates before you see them:**
   - each lecture quote must appear word for word in the notes you pasted, or it is removed and shown as *removed: not found in your notes*. This confirms the wording exists in your notes, not that the line is relevant or correct, so read it in context;
   - each due date must trace to a phrase in the pasted assignment or syllabus, and code reads the date from that wording: if the AI's date differs, the wording wins and the card says so; if the wording has no single clear date, it shows *due date not confirmed*; if the phrase isn't found, *due date not found in source*. When no year is written, code (not the model) picks it.
5. You review. Nothing is submitted, scheduled or changed for you.

Everything runs on your laptop. Your profile, API key, Brightspace calendar link and pasted text stay off GitHub; the calendar link is never shown in the browser.

## Evidence
### Baseline: what a student does today ([details](https://github.com/gen-ai-lab-f26/Academic-Weapon-Bot/blob/main/docs/BASELINE.md))

| Approach | Time and effort | What it missed |
| --- | --- | --- |
| Brightspace by hand | 3 min to scan 6 courses; +5 min to read one assignment's files | Lecture-only method guidance |
| Plain ChatGPT | ~8 min downloading and pasting; wrong lecture note on first try | Silently dropped one of two assignments |
| Claude with email and calendar connected | Near-zero setup; strong on deadlines | Lecture guidance (no notes) |
| **Academic Weapon** | One click to sync Brightspace; paste notes per assignment | Lecture notes still pasted by hand (no Granola import yet) |

### Product checks (Dec 6, real course materials, Daniel)

| Check | Result |
| --- | --- |
| Real Brightspace sync, all 6 courses | **Pass:** one click found the same 2 deadlines as the manual scan, with the extended due date and a due time the connected-Claude baseline missed; labeled heavy and medium, matching the baseline estimates |
| Effort label and reason on a real reflection assignment | Pass: medium, due date traced to the source |
| Lecture notes left empty | **Guardrail pass:** model produced 3 "lecture quotes" with no notes; all 3 removed |
| Real LBO assignment + lecture notes | **Fail, then fixed:** all 6 real quotes wrongly removed; fixed and retested (below) |
| Due date with no year ("Friday, December 11") | **Fail, then fixed:** model guessed the wrong year; year now set in code |
| Automated tests | 78 passing (calendar parsing, verification, link and key secrecy, local-only storage) |

### Outside testers
[3 NYU students outside the team, uncoached, Dec 7. Results pending.]

### What broke, and what we changed
**Real lecture quotes were rejected.** On a real LBO assignment with real notes, all 6 quotes were removed, including formulas that were in the notes. Cause: the notes used a math minus sign (−), a times sign (×) and bold markers, and the model added lead-in words. Fix: the prompt now requires exact excerpts, and the checker ignores typography but never words. Retest: the quotes, including the formulas, came through. [Details in the testing log.](https://github.com/gen-ai-lab-f26/Academic-Weapon-Bot/blob/main/TEST_LOG.md)

## What it costs
About $0.001–$0.02 per Analyze click, estimated from Claude Haiku's token prices; not yet measured over repeated runs. At 50 students analyzing 10 assignments a week (500 clicks), roughly $0.50–$10 a week. Each student uses their own key; there is no server to pay for.

## Our call
**Promising, not finished.** Brightspace import works on a real NYU account, and the verification caught real model errors on real coursework. Lecture notes are still pasted by hand: Granola's API needs a paid plan. Effort labels come from Brightspace's short event text, not from attached files, so heavy assignments with thin descriptions can be under-labeled.

## Build log
### Foundation · November 28
Terminal onboarding, local preferences, request planning and saved-deadline comparison. 9 tests.

### Template migration · November 29
Moved into the class template repository; product brief (INTENT.md) drafted.

### Dashboard and testing plan · December 1–4
Local browser dashboard and Brightspace sign-in probe; outside tester plan; Mac browser test of the dashboard; timed baseline against Brightspace, ChatGPT and connected Claude.

### Assignments view and Brightspace sync · December 6
AI effort labels with quote and due-date verification, local key storage, dark interface, Brightspace calendar import with an effort-ranked weekly view, and a double-click launcher. Three real failures found and fixed the same night; first real Brightspace sync passed.

### Final demo · December 8
[Pending.]

## Who did what
**Daniel:** product brief sections, outside tester plan, Mac testing, timed baseline, Assignments view and Brightspace calendar sync (built with Claude Code and Claude), real-use testing and fixes, Product Page.

**Jacobo:** [to confirm] foundation and template transfer, local dashboard, Brightspace access probe, requirements audit.

Models and tools: Claude Haiku at runtime; Codex and Claude Code for implementation; Python standard library plus the `anthropic` package.
