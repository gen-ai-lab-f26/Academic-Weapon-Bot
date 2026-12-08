# Student-owned notification release checks

The student-owned Google Apps Script route is implemented. It uses a per-profile private installer and matching Google deployment; scheduled email can run in the student's account independently of the local app. New profiles have no default shared reminder endpoint. Setup requires manual Google authorization/deployment; this is not a one-click integration.

Validation: 247 Python tests and 13 JavaScript checks passed. New fixtures exercise separate-profile pairing keys, owner/account binding, constrained HTTPS redirects, token-protected endpoints, minimal snapshots, 50 duplicate scheduler executions, staged storage failure, property-size limits, quota exhaustion, uncertain-send pause, unsubscribe persistence and expiry. HTML IDs, script references and non-nested forms also passed.

**Live Google authorization, deployment, timer execution and inbox receipt for this new route remain unverified.** Successful testing of a different email service does not validate this route. See student-notifications/README.md for installation and limits.

Publication scope: application code, fictional tests, neutral setup instructions, removal of full private benchmark responses/contact paths and omission of one identifying screenshot. Existing failure/fix evidence otherwise remains unchanged. Historical commits and GitHub contributor metadata are not erased. No API key, pairing key or generated private installer is included; variable names and template placeholders are not credentials.


## Combined content-sync integration

Combined the content-sync/study-mode branch with the current workspace, learning memory, source-version comparisons, practice summaries and student-owned reminders. Conflict resolution preserves assignment-first retrieval, bounded evidence review, saved-chat isolation and student-edited request precedence. The structured model schema includes both learning observations and practice grading; code still validates the student quote and calculates scores. Re-import keeps category overrides and source changes.

The browser-to-app sync now requires the explicitly opened Brightspace window, exact origin, a random session nonce and an approved class. Semester selection excludes future-ranked terms from the default latest-term choice. This still reads only supported accessible content and does not establish exhaustive import coverage.

Validation: **256 Python tests and 14 JavaScript checks passed**. New integration cases cover actual structured-reply handling with learning/practice persistence, source classification plus version changes, and refusal of wrong window/origin/nonce/unselected-class sync messages. No paid AI request or new live connector test was performed. The original contributor's live observations remain in the original commit history; this integration does not invent a new test. Existing main failure/fix evidence is unchanged; additional screenshots were not imported into the release tree.

The new student-owned Google notification route still needs a real student authorization/deployment and independent inbox test. No shared hosted sender is enabled for new profiles.
