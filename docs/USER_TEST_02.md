# Outside-user test 02 — Purdue student usability feedback

## Session and evidence

- **Participant:** U2, a Purdue student who uses Brightspace, outside Jacobo/Daniel's team. Identity omitted.
- **Date:** December 7, 2026, based on Jacobo's report that the session had just happened.
- **Reporter:** Jacobo. Session reconstructed from his report, not directly observed by the coding assistant.
- **Scope:** usability review of class cards, calendar, study partner, setup and navigation. No exact task script, elapsed time, success rate, coaching details or model transcript supplied. Add materials was described as fine.
- **Screenshots:** Jacobo took these on his own Mac to illustrate the requested fixes. They show repeated class artwork and crowded calendar controls, not Purdue course data or a verified Purdue Brightspace connection.
- **Retest:** no retest outcome reported. The changes below require a new observed session.

## Paraphrased feedback and response

| Area | Feedback | December 7 response |
| --- | --- | --- |
| Class recognition | Same animation on every class makes the cards hard to distinguish | Initial response used varied glass forms. Follow-up removed moving geometric primitives in favor of persistent still image choices (water, forest, architecture, glass artwork) with crop/color variants. Actual class names remain visible; color is not the only cue |
| Home wording | Replace marketing-style section heading | “My classes this semester” |
| Calendar controls | Class filter, Brightspace sync, ICS upload and effort estimate should be together | One top toolbar; existing controls/consent behavior retained |
| Calendar heading | Clear page name and purpose | “Calendar” and “All upcoming assignments” |
| Upcoming items | Larger and easier to scan; class first, assignment, date, importance | Class/title/due hierarchy and explicit Upcoming items count for next seven days; time-not-provided and conflict labels preserved |
| Calendar lower section | Keep the existing calendar structure | Day strip/list and source/conflict semantics retained |
| Study partner | Clear product name; full page should feel like the chatbot | “Academic Weapon Study Partner”; compact header and retained orb, conversation-centered layout |
| Setup | Settings should not crowd the chatbot | New Setup & help sidebar page contains AI switch, provider/key setup and connection shortcuts; chat retains its help link and per-conversation data consent |
| Navigation | Remove prototype/testing wording from student experience | Removed prototype-testing sidebar group and footer label; no claim that the app is production-ready |
| Add materials | Current direction is acceptable | Retained class-labelled upload/paste and grouped source workflow |

## Limits and next retest

This is a qualitative outside-student review, not evidence of successful Purdue imports, measured time savings or improved chatbot accuracy. The current course connector remains NYU-specific; a Purdue student using Brightspace does not establish cross-institution support. No raw screenshots/private class data were committed.

New automated checks verify visual identity allocation remains stable across reorder/reload/selection/new classes and preserves existing assignments. Existing provider/keyless, motion and upcoming-date tests pass. HTML checks confirm unique/retained controls and that setup controls moved to Settings without duplicating IDs. No rendered desktop/mobile/browser usability success is claimed.

Ask U2 to identify and open a class, find its next due assignment/time, sync or upload a calendar, enter a study conversation and find AI setup without hints. Record the actions, elapsed time, confusion and outcomes. Do not prefill results. U1 subsequently had a reported usability retest; see USER_TEST_01.md. Specific missing-material recovery and answer-source verification remain undocumented.
