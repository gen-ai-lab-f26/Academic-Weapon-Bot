# Outside-user test 01 — setup, course coverage and reflection help

## Session and evidence

- **Participant:** U1, an NYU student outside Jacobo and Daniel's team. Identity and private course content omitted.
- **Session date:** December 6, 2026, based on Jacobo's December 7 report that the test was yesterday.
- **Observer/reporter:** Jacobo. This is a team-reported session, not independently observed by the coding assistant.
- **Coaching:** Jacobo explicitly confirmed no hints were given.
- **Retest update, reported December 7:** Jacobo now reports that U1 used the incorporated changes in a follow-up session. The student said the app looked good overall; remaining annoyances were having to pay/configure an API key and some organizational issues. Exact retest timing, commit, prompts, coaching and task-by-task outcomes were not recorded. The earlier “no retest” correction described the state before this newly reported follow-up. This is qualitative usability feedback, not a verified source-accuracy or missing-material recovery pass.
- **Version:** exact branch/commit and model/API configuration not recorded. Supplied screenshots show an earlier green interface; one shows “Claude is not connected on this Mac.” They establish interface/coverage confusion, not a successful model request or Google authorization. Jacobo separately reports a conversation took place.
- **Method:** notes reconstructed from Jacobo's report and supplied screenshots. No timed recording, raw chat transcript, source-answer ground truth or exact task wording supplied. Feedback below is paraphrased, not verbatim quotation.

## Task and reported behavior

The student went through the initial goals/preferences, connected Brightspace and Google Drive for transcripts, then discussed an upcoming reflection assignment with the Academic Weapon chatbot. “Log in” here describes the reported connection flow; the local prototype does not implement an app account system.

| Step | Reported outcome | Evidence limit |
| --- | --- | --- |
| Initial setup and goals | Student completed the setup flow; described it as relatively easy and quick | No elapsed time or completion recording |
| Brightspace and transcript connections | Jacobo reports both were connected | No connector logs or successful import report supplied for this session |
| Reflection-assignment conversation | Student received help but wanted more depth | Exact prompt, model response and account not recorded; screenshots alone do not verify the request |
| Material coverage | Student identified relevant information the app had missed or could not access | Missing document names and retrieval ground truth not supplied; import vs classification vs ranking cause unknown |
| Recovery | Student could not readily find a clear place to add the missing information by class | Existing upload path was nested in Class information; screenshots support discoverability concerns |

## Feedback and product implications

1. Add an obvious class-labelled route for missing assignments, announcements, notes and other materials.
2. Organize evidence by source type; study help should emphasize relevant assignment instructions, slide decks and lecture material, while deadline questions should surface relevant assignment dates, announcements/corrections and syllabi.
3. Reduce visible controls and long file lists; keep the interface clean.
4. Offer a useful route for people who do not want to buy/configure an API key.
5. Make reflection help more substantive and connect the task to relevant course evidence.

This is useful qualitative evidence, not a measured time saving or proof of superiority over ChatGPT/Claude. One outside participant has been reported; do not count this as two or three testers.

## December 7 implementation response

- Dedicated **Add materials** navigation, class selector, file upload and pasted text. Saved files are grouped in expandable source categories. Manual additions remain local and available to that class's retrieval. Adding text does not create/change calendar events.
- Added announcement and course-content categories with editable classification. Query-aware lexical retrieval boosts relevant study/deadline categories and gives other matching documents an opportunity before one long deck fills every slot. Relevance remains necessary; source type does not establish correctness, authority, recency or completeness. Conflicting source dates are retained.
- Tutor instructions now request task requirements, connected concepts, worked reasoning/examples and practical next steps when appropriate. Existing quote checks remain. The reported retest provides general usability feedback, without a response transcript or a specific depth/accuracy measurement.
- **Find sources · no key:** local excerpts with locators plus a reviewable/copyable study pack for manual use in the student's own chatbot. No AI is generated or provider contacted by this mode; this is not a free hosted chatbot or a connection to a consumer subscription.
- More compact study header and grouped source controls, retaining the consistent blue interface.

## Automated checks and reported retest

185 Python tests pass. Provider-readiness/keyless UI, motion, upcoming-date and JS syntax checks pass. HTML IDs/script targets checked. New fixtures cover category priority, relevance over category, multiple-document coverage, conflicting date preservation, local search with AI off, missing token denial and cross-class isolation. No real model, Brightspace or Drive requests were made in development.

### Retest outcome as reported

| Concern | Follow-up feedback | Status supported by this report |
| --- | --- | --- |
| General experience after changes | Student said everything else looked good | Positive qualitative feedback; not a complete task-by-task pass |
| API access | Having to pay for an API key was annoying | Adoption barrier remains; local source finder is available, but no free hosted AI |
| Organization | Some organizational issues remained | Partial improvement; exact controls/issues not specified |
| Missing source, answer depth and source links | No specific action/result supplied | Not independently checked; do not mark recovery or citation accuracy as passed |

The observer did not report opening answer source links to verify support, nor adding a particular missing assignment document during the retest. Those were previously suggested checks, not observed outcomes. No time saving, retrieval completeness or answer-quality score is inferred. Two sessions with U1 still count as one outside participant.
