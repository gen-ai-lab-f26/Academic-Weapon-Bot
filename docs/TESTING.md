# Outside tester script (about 15 minutes)

Run on Daniel's Mac with his Claude API key. The tester drives; the observer (Daniel or Jacobo) only reads the prompts aloud and takes notes. Don't help unless the tester is stuck for more than 60 seconds. Write down where they got stuck, because that is a finding.

## Before the tester sits down (observer)
1. Double-click `Start Academic Weapon.command` and leave its Terminal window open.
2. Open http://127.0.0.1:8765 in Chrome.
3. Have the tester's own course files ready in Downloads (one syllabus + 2–3 lecture decks or PDFs from one class). Ask them to download these from Brightspace before the session.
4. Note the tester's name/initials, their class, and the start time.

## Tasks (read each one aloud)
1. **Find your next deadline.** "Using the app, tell me what's due next and when." Note whether they find Calendar and whether the date and time match Brightspace.
2. **Add your class files.** "Add the syllabus and slides you downloaded to your class." (Home → class card → Class information → Add course files. Several files can be selected at once.) Note how many saved and how many were skipped.
3. **Ask the chatbot five questions** for that class. Tick "Allow AI for this conversation" first.
   - a. Something whose answer is in the syllabus (grading, late policy, office hours).
   - b. "Help me prepare for the final/next exam."
   - c. Something the materials can't answer (e.g., "How many questions are on the final?").
   - d. A concept question from a lecture ("Explain X like I'm in the class").
   - e. Ask about a *different* class by name while in this class's chat.
4. **Check one citation.** "Open a source under one answer. Does it actually say what the bot claimed?"

## For each chatbot answer, record
| Q | Correct? (Y / N / partly) | What you expected | Which file *should* have supported it | Citation matched? | Notes |
|---|---|---|---|---|---|

## Wrap-up questions (2 minutes)
1. On a scale of 1–5, how likely are you to use this the week before a final?
2. What was the most useful thing it did?
3. What almost made you give up?
4. What would you pay attention to that we didn't show?

## After the session
Copy the table and answers into `TEST_LOG.md` under a dated heading ("Outside test #N — initials, class"), including anything that failed. Then fix the top issue and retest it.
