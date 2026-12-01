# Local dashboard

Run from the active project folder:

```bash
python3 -m academic_assistant.web
```

This opens http://127.0.0.1:8765/ on your computer. Keep Terminal open while using it; Control+C stops it. If it does not open, paste that URL into your browser. A free port can be selected with `--port 8766`. No packages, cloud account or API key are required for the dashboard. Your already-saved Terminal preferences will load automatically.

## What the dashboard actually does
- My priorities: button-based setup/editing, saved through the same local profile code as Terminal.
- Overview: reflects saved priorities and counts actual local homepage snapshots.
- Deadline demo: invokes the real checker on explicitly fictional records, never personal coursework.
- Course library: lists existing local homepage snapshots with retrieval times. It does not sign in or import documents; PR #4 is a separate access probe.
- Workflow preview: accepts a natural-language request but displays a plan only. It reloads the profile and makes zero source/model calls.

A progress report, actual course deadline dashboard, tutor, notification scheduler, AI chat and source connections remain pending. The Python 3.10+ support statement is unchanged; Daniel reported the foundation works on 3.9.6, but full dependency compatibility is not established.

See [the complete assignment checklist](docs/REQUIREMENTS.md). Browser rendering, Mac launch and integrated source testing still need verification.

## Implementation
`python3 -m academic_assistant.web` starts a loopback-only standard-library server. Browser onboarding saves through profile.py; the server reloads preferences for each workflow preview. The deadline-demo endpoint calls verify_deadline on fictional records with explicit sample/coverage labels. The course-library endpoint lists safe numeric-ID homepage snapshots already stored locally; it does not expose raw snapshot text, private filesystem paths or session cookies. No sign-in, AI answer generation, weekly schedule or notifications are initiated by the UI.

Only the main assistant's request plan and saved-record deadline checker currently execute. Source retrieval, factual-support review, chat generation and tutor steps remain pending. The planned end-to-end workflow remains profile → source selection/freshness → evidence retrieval → date checks → answer → support review → source-linked display. A workflow preview is not evidence that all these steps work.

## First Mac check
1. Confirm your saved priorities appear, or complete the three button questions.
2. Change one preference, reload the page and confirm it persists.
3. Open Deadline demo and try conflict, agreement and missing-source cases. All are fictional.
4. Enter a question in Workflow preview; confirm it uses your updated priorities and does not pretend to answer.
5. Open Course library; it should remain empty until local snapshots exist. Do not upload anything to GitHub to populate it.
6. Record observed results and failures in TEST_LOG.md using anonymized details.

Browser testing in the development environment was blocked by missing browser executables, so the first Mac run is still needed. Report any browser console error or visible failure without sharing private course files or session data.


## Student navigation update
My week is the assignment landing page (currently empty because import is pending). Study with me describes the future tutor and explicitly says it is disconnected. Course materials lists actual local homepage snapshots; My preferences saves at the final button. Open Prototype testing in the sidebar for the fictional deadline checker and developer workflow inspector.

For the sample mismatch, inspect both dates, then use Show deadline passage on each source card. The passages and page references are invented, not imported. No real course opens or refreshes yet. Motion honors the browser's reduced-motion preference; verify keyboard focus, disclosure controls, narrow layout and reduced motion during Mac testing.
