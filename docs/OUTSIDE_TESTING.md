# Outside tester plan

Goal: 2-3 NYU students outside the team use the app, uncoached, before Dec 8. We record where they get stuck, not only whether it runs.

## Recruiting message
"Can I borrow 15 minutes of your laptop for a class project? You'd try a student assistant app in Terminal while I watch and stay quiet. Your preferences and saved course files stay on your Mac and are not uploaded to our GitHub repository. The optional connection test contacts NYU for normal sign-in and course access; no AI provider is connected."

## Tasks (tester gets only the README)
1. Get the app running and finish setup. Success: profile prints their answers.
2. Change one preference. Success: profile shows the change.
3. Run plan "What assignments are due next week?" and explain the output. Success: they understand it is a proposed workflow, not a real answer.
4. Optional, once the Brightspace probe is merged: run it on one of their own courses.

## Record per tester
Minutes per task; observed actions and where they stopped (their words); any help given (record it, and distinguish assisted results from uncoached results); expected vs. actual; would-use score 1-5 and why.

## Rules
No coaching. Testers use their own Mac and login. IDs T1-T3 only: no names, course names or profile answers in the repo.

## Dry run: Daniel's Mac, 2026-12-01
- Environment: macOS 26.4, Python 3.9.6 (Apple default). README states Python 3.10+.
- setup, profile, plan and the unit tests all ran; 9/9 tests passed. Confirm or correct the 3.10+ requirement.
- Usability issue: README lists four commands in one block. Pasting them together queued later commands while setup waited for answers. README should say to run setup alone first.
- plan prints raw JSON. Task 3 tests whether a non-technical student understands it.
- Real NYU data and outside testers: not run yet.
- This is a teammate dry run, not one of the required 2–3 outside tests. The four tasks are an initial usability plan; the final evaluation still needs at least five structured checks, including an adversarial/failure check, plus a fair baseline. Python 3.9.6 compatibility here applies to the foundation only, not the optional browser dependency.
