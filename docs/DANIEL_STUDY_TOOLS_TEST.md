# Daniel: study-tool acceptance check

Build: PR #14, Study tools revision (December 8, 2026). These are **test instructions, not completed user-test results**. Use a temporary data directory and fictional files for the safety checks. Real course files, answers, keys and screenshots containing them must not be committed.

## Start and locate

Open Study partner → select a class → expand **Study tools**. New tools do not enable AI or send requests merely by being opened. Assignment and session controls draft a message; review it and click Send with normal provider consent. Learning memory is part of normal chat, not a separate opt-in. API consent still controls sending its relevant notes to a model.

## Test cases

| Case | Action | Expected result |
| --- | --- | --- |
| Assignment directions | Add a fictional reflection assignment with a word limit and rubric, plus a related lecture. Prepare an assignment using its title. | Brief distinguishes deliverable, supported requirements, supporting lecture, next steps and gaps. Requirements cite actual saved excerpts; advice is labelled general. |
| Missing rubric | Remove the rubric document, start a fresh chat and repeat. | At most one additional local retrieval after the initial bundle; no invented rubric or claim that no rubric exists anywhere. Open Evidence checked to inspect the limitation. |
| Latest request wins | Draft a brief, then replace the drafted message with “Explain how to sort a Python list.” | Free conversation answers the new request without forcing the assignment tool. |
| Learning continuity | Actually answer a practice question incorrectly or explicitly describe a difficulty. Start a new chat in the same class and ask about that topic. | A specific, evidenced learning observation can be saved; later context includes relevant notes. Asking for an explanation alone is not proof of mastery. Model extraction quality must be assessed live. |
| Correct memory | In Learning memory, edit an observation and mark Rechecked by me. Repeat a related question. | Correction persists. Automated observations do not overwrite student-confirmed notes on the same topic. Removing a note removes it from future learning-record context; old chat text still exists. |
| Class isolation | Put different learning notes and documents in two classes, then switch classes. | Notes, excerpts and source updates remain in their own class. A new chat opens blank; saved history is explicitly selectable. |
| Time budget | Plan 30 minutes for an assignment, with progress Started. | Draft contains actual input. Model plan fits 30 minutes, considers relevant learning notes and up to three upcoming saved calendar excerpts, and does not promise completion or invent grade weights. No calendar event is written. |
| Source change | Re-import the same fictional external source with a changed instruction/date. Re-sync unchanged once more. | Course updates shows before/after changed lines and saved version times. Unchanged sync adds no change. Date conflict is not silently resolved. Only changes captured after this revision are available. |
| AI off / no consent | Disable AI, or remove conversation consent. Open local tools, edit a memory note, inspect source updates; try sending. | Local actions work. Sending course context still requires AI setup/on and consent. No model call to create a local note or compare versions. |
| Navigation race | Send a request and switch classes before its reply completes. | Original class keeps its saved response; late reply does not replace the current class UI. |
| Readability | Use phone-width and normal laptop layouts. Ask for both a short answer and a full practice test. | Tools stay collapsed until opened; controls fit. Short answers are concise; requested detail is not suppressed. Keyboard focus and labels work. |

## Record what actually happened

For each case record: build SHA, date, provider/model, input (fictional or redacted), expected vs actual, pass/fail, and a brief observation. Record API usage when available; do not invent timing, cost or accuracy. Fix any failure and record a separate retest if one actually happens.

**Live model quality, macOS rendering and actual course connector behavior: pending Daniel's test.** Automated fixtures verify data flow and boundaries, not that every generated brief, plan or learning observation will be correct.

Integration note: Daniel's separate PR #16 remains open. Its structured-response schema will need the learning-observation field when those branches are combined; this revision does not claim his separate PR has been merged.

Notification follow-up: see [NOTIFICATIONS.md](NOTIFICATIONS.md) for the survey/preferences/preview, Mark done, practice-score and one-real-test-email checklist. These are pending live checks; automated fixtures use mocked SMTP and do not send email.

Hosted follow-up: select Always-on hosted, save opt-in, request and enter the email code, sync reminders, then schedule the explicit 60-second test. Once the server confirms scheduling, close the **local app**. Check the actual inbox and refresh delivery status after reopening. Repeating this test requires a fresh explicit confirmation; normal duplicate checks should never generate extra mail. Verify a signed email unsubscribe remains off after the app re-syncs. The sender sandbox/allowlist may initially permit only the project owner's address; do not label that as tested for Daniel's or outside students' addresses.
