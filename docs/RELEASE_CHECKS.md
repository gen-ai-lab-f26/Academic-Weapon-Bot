# Student-owned notification release checks

The student-owned Google Apps Script route is implemented. It uses a per-profile private installer and matching Google deployment; scheduled email can run in the student's account independently of the local app. New profiles have no default shared reminder endpoint. Setup requires manual Google authorization/deployment; this is not a one-click integration.

Validation: 247 Python tests and 13 JavaScript checks passed. New fixtures exercise separate-profile pairing keys, owner/account binding, constrained HTTPS redirects, token-protected endpoints, minimal snapshots, 50 duplicate scheduler executions, staged storage failure, property-size limits, quota exhaustion, uncertain-send pause, unsubscribe persistence and expiry. HTML IDs, script references and non-nested forms also passed.

**Live Google authorization, deployment, timer execution and inbox receipt for this new route remain unverified.** Successful testing of a different email service does not validate this route. See student-notifications/README.md for installation and limits.

Publication scope: application code, fictional tests, neutral setup instructions, removal of full private benchmark responses/contact paths and omission of one identifying screenshot. Existing failure/fix evidence otherwise remains unchanged. Historical commits and GitHub contributor metadata are not erased. No API key, pairing key or generated private installer is included; variable names and template placeholders are not credentials.
