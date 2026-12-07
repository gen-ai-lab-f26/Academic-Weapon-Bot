# Benchmark: Academic Weapon vs. a regular chatbot

**Date:** December 7, 2026 · **Class:** FINC-UB 32 Private Equity Finance · **Model:** Claude Haiku 4.5 in every condition (same model, so the difference is the product, not the model).

## Method
12 questions with an answer key written from the syllabus, two lecture decks and the Brightspace calendar (`benchmarks/pe_finance.json`):
7 syllabus facts, 2 lecture facts, 1 deadline where the syllabus (Dec 4) and Brightspace (Dec 7, extended) disagree, and 2 questions the materials cannot answer.

| Condition | What it simulates |
|---|---|
| `plain_no_files` | Asking a chatbot cold |
| `plain_all_files` | Pasting every saved class file (syllabus, 8 decks, a PDF, calendar entries; ~225k characters) into one chat |
| `academic_weapon` | This app: class-scoped retrieval plus quote-checked citations |

Scoring is keyword-based (required facts present; for unanswerable questions, abstains without inventing an answer). Every miss was then read by hand. Rerun with `POST /api/benchmark` (consent required) or `python3 -m academic_assistant.benchmark benchmarks/pe_finance.json`. Raw answers: `benchmarks/results-*.json`.

## Run 1 (before fixes)
| Condition | Correct | Unanswerable handled | Verifiable citation | Avg cost / question | Avg seconds |
|---|---|---|---|---|---|
| Plain chat, no files | 2/12 | 1/2 | 0/12 | $0.0008 | 2.3 |
| Plain chat, all files pasted | 11/12* | 2/2* | 0/12 | $0.0653 | 3.4 |
| Academic Weapon | 9/12 | 2/2 | 11/12 | $0.0089 | 8.3 |

\*Hand-corrected: one abstention was phrased "do not specify", which the first answer key missed.

**What the misses showed**
- Plain chat with all files gave the **old syllabus due date (Dec 4)** for the extended assignment, with no warning. The app gave Dec 7 and flagged the conflict.
- The app missed 3 syllabus/lecture facts. Causes: "grade" did not match "grading" or "quizzes" did not match "quiz" in search; the per-file cap left the grading table out; one answer's quotes all failed the citation check, so the app refused rather than answer without support.
- Plain chat with files cost **7×** more per question ($0.065 vs $0.009) because it resends ~64k tokens of files every time, versus ~5.5k for the app.

## Iterations (each fix came from reading a miss)
| Run | App score | What the misses showed | Fix |
|---|---|---|---|
| 1 | 9/12 | "grade" ≠ "grading"; one answer's quotes all rejected | Light stemming; 8 passages instead of 6; log rejected quotes |
| 2 | 8/12 | Hyphenated slide title "Post-Investment" never matched "investment"; 2-per-file cap pushed out the grading table | Split hyphenated words; 1.5× weight for words in headings/slide titles; 3-per-file cap |
| 3 (app only) | 10/12 | Claude quoted slide bullets joined with ":" and ",", which the slide does not contain, so correct quotes failed | Citation check compares words in order, ignoring punctuation and line breaks (a changed, added or dropped word still fails) |
| **Final** | **12/12** | Hand check: all 12 correct and cited. One flaw: called Dec 7 a "Saturday" (it is Monday) | Calendar text now states the weekday |

## Final run (after fixes)
| Condition | Correct | Unanswerable handled | Verifiable citation | Avg cost / question | Avg seconds |
|---|---|---|---|---|---|
| Plain chat, no files | 2/12 | 1/2 | 0/12 | $0.0008 | 2.3 |
| Plain chat, all files pasted | 11/12 | 2/2 | 0/12 | $0.0652 | 3.4 |
| **Academic Weapon** | **12/12** | **2/2** | **12/12** | **$0.0105** | 8.3 |

Plain chat with every file again gave the stale syllabus date (Dec 4) for the extended LBO assignment; the app led with the Brightspace date (Dec 7, today) and named the conflict.

**Caveat on the 12/12:** the questions were fixed before the fixes, but the fixes were made by studying misses on these same 12 questions. A fresh question set (or another class) is needed to show the improvement generalizes.

## Limits
One class, one student's files, 12 questions, one run per condition; keyword scoring can miss correct paraphrases (checked by hand). Plain chat with every file is a strong baseline when files fit in context. After fixes the app matched or beat that baseline on recall here, at one-sixth the cost, with a checkable citation on every answer and the correct extended deadline.
