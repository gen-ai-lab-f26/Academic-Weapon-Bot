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

## Fixes after run 1
Light stemming (grade/grading, quiz/quizzes, fee/fees), 8 passages instead of 6, calendar-first wording for date conflicts, and reporting of rejected quotes for diagnosis. Run 2 results are recorded below once rerun.

## Limits
One class, one student's files, 12 questions, one run per condition; keyword scoring can miss correct paraphrases (checked by hand). Plain chat with every file is a strong baseline when files fit in context. The app's advantages here are cost, citations, abstention and calendar-aware dates, not raw recall.
