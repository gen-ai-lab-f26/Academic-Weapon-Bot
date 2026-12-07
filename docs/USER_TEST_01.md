# Outside-user test 01 — setup, course coverage and reflection help

## Session and evidence

- **Participant:** U1, an NYU student outside Jacobo and Daniel's team. Identity and private course content omitted.
- **Session date:** December 6, 2026, based on Jacobo's December 7 report that the test was yesterday.
- **Observer/reporter:** Jacobo. This is a team-reported session, not independently observed by the coding assistant.
- **Coaching:** Jacobo explicitly confirmed no hints were given.
- **Retest:** Jacobo confirmed a retest occurred. The intervening change, exact retest task and result have not yet been supplied. This does not establish a successful fix/retest, and it cannot validate the new December 7 changes below.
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
- Tutor instructions now request task requirements, connected concepts, worked reasoning/examples and practical next steps when appropriate. Existing quote checks remain. This prompt change has not yet been validated against a real model in this iteration.
- **Find sources · no key:** local excerpts with locators plus a reviewable/copyable study pack for manual use in the student's own chatbot. No AI is generated or provider contacted by this mode; this is not a free hosted chatbot or a connection to a consumer subscription.
- More compact study header and grouped source controls, retaining the consistent blue interface.

## Checks and next retest

185 Python tests pass. Provider-readiness/keyless UI, motion, upcoming-date and JS syntax checks pass. HTML IDs/script targets checked. New fixtures cover category priority, relevance over category, multiple-document coverage, conflicting date preservation, local search with AI off, missing token denial and cross-class isolation. No real model, Brightspace or Drive requests were made in development.

For a new observed retest on this revision: ask U1 to add the previously missing reflection material to the right class without hints, find/open the saved source, ask the same reflection question using the same model/settings, and assess whether the answer uses the newly added evidence. Separately try source search with AI off. Record time, actions, problems and exact outcomes; do not prefill Pass. Live tutor depth, new upload discoverability and actual connector behavior remain unverified.
