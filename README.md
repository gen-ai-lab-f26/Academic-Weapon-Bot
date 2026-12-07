# Academic Weapon Bot

**Functionality update:** see the first section of [docs/STUDENT_APP.md](docs/STUDENT_APP.md) for the local course-content importer, Google sign-in registration, semester filtering, Claude/OpenAI chat and consented web search. Live NYU/Google/API validation is still required; calendar sync alone is not full course import.

**Student onboarding iteration:** see [docs/STUDENT_APP.md](docs/STUDENT_APP.md) for the guided first-run setup, three-page navigation, class chat, optional dedicated Drive folder setup, privacy boundaries and a reproducible sample test. This branch is stacked on PR #9; reconcile Daniel’s fixes before merging.

Academic assistant by Jacobo and Daniel. Goal: connect course sources once, track deadlines, and answer from course materials with clear evidence.

## What works today
- Three short onboarding questions in Terminal or a local browser dashboard.
- Persistent student profile stored outside the code repository.
- A workflow planner that reads that profile for every request.
- Deadline comparison for saved, normalized source records.
- Local dashboard with editable priorities, fictional deadline examples, saved-course summaries and a workflow preview.

This is a foundation, not a connected AI assistant yet. Brightspace, Granola, calendar access, web search, an AI model are pending. The dashboard is a local foundation interface, not an AI chat. No paid services are used.

## Run on your Mac
You need Python 3.10 or newer. First check `python3 --version`. If unavailable or older, stop and ask for setup help.

Clone this repository using your GitHub client, or in Terminal:

```bash
git clone https://github.com/gen-ai-lab-f26/Academic-Weapon-Bot.git
cd Academic-Weapon-Bot
```

Run the browser dashboard:

```bash
python3 -m academic_assistant.web
```

It opens http://127.0.0.1:8765/ locally. Keep Terminal running; Control+C stops it. If the browser does not open, paste that address into your browser. Use `--port 8766` if the port is occupied. No dependencies are required for this interface. Do not upload private files to the public GitHub Pages site; it is only the product description page.

Or run Terminal setup **by itself**, answer all three questions, and wait for it to finish:

```bash
python3 -m academic_assistant setup
```

After setup finishes, run each of these separately:

```bash
python3 -m academic_assistant profile
```

```bash
python3 -m academic_assistant plan "What assignments are due next week?"
```

```bash
python3 -m unittest discover -s tests -v
```

The plan command shows the proposed workflow; it does not answer course questions or contact any source. Repeat setup to change preferences. No dependencies need installing.

On macOS the profile is stored under `~/Library/Application Support/AcademicWeapon/profile.json`. Other systems use `~/.local/share/academic-weapon/`. An optional ACADEMIC_ASSISTANT_DATA_DIR shell variable overrides this location; paths inside a Git checkout are rejected. Do not copy real profiles into the repo.

### My week — Brightspace calendar

The **My week** tab lists the upcoming assignments available in your Brightspace calendar (next ~10 weeks), grouped by week and day. Assignments a professor never added to the calendar will not appear. Events that only have a date show *Time not provided*.

Syncing sends nothing to Claude. **Estimate effort with Claude** is a separate button: it sends each not-yet-estimated assignment's title, course and description to Claude (Haiku) for a light / medium / heavy label and a one-sentence reason, and uses your API credits (about 1¢ per 20 assignments). Estimates are cached, so later syncs keep them without new calls.

Two ways to connect:

1. **Calendar link (automatic):** in Brightspace open **Calendar → Subscribe**, copy the link, and add one line to the same `secrets.env` file as your API key:
   ```
   BRIGHTSPACE_ICAL_URL=webcal://...your private link...
   ```
   Restart the dashboard and press **Sync Brightspace**. The link works like a password: it is never shown in the browser, written to the cache, or committed. If it leaks, reset it in Brightspace.
2. **Calendar file (manual):** export your Brightspace calendar as an `.ics` file and press **Upload .ics file**.

No Brightspace account? Upload `samples/sample-brightspace-calendar.ics` (invented courses and assignments) to try it. Without an API key the calendar still works, without effort labels.

Each item has **Add lecture notes →**, which opens it in the Assignments tab so you can paste notes. Quotes are shown only if their exact wording appears in your pasted notes; that confirms the wording, not that the line is relevant or correct.

### Assignments view — API key setup

The Assignments tab uses Claude (Haiku) and requires an Anthropic API key. The dashboard loads it automatically from a file named `secrets.env` in the same data directory as your profile. Create the file once:

**macOS:**
```
~/Library/Application Support/AcademicWeapon/secrets.env
```

**Other systems:**
```
~/.local/share/academic-weapon/secrets.env
```

The file format is one `KEY=VALUE` per line; blank lines and lines starting with `#` are ignored:

```
# Anthropic API key for the Assignments view
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

The key is loaded only if it is not already set in the shell. It is never printed or logged. The file must stay outside this repository — the same rule as your profile. You can also set the variable in your shell before starting the server if you prefer not to use the file.

Dashboard behavior and limits: [DASHBOARD_SETUP.md](docs/DASHBOARD_SETUP.md).

## Understand the files
| File | Purpose |
| --- | --- |
| INTENT.md | Product scope, user and honest claims |
| docs/WORKFLOW.md | Tools, review steps and data boundaries |
| academic_assistant/profile.py | Saves and loads each student's preferences |
| academic_assistant/workflow.py | Plans a request and compares deadline evidence |
| tests/test_foundation.py | Checks the foundation using fictional data |
| TEST_LOG.md | Automated results and future user-test records |
| AGENTS.md | Instructions for Codex and Claude Code |
| docs/index.md | Draft product page |

## Working together
Each teammate clones the same repository to their Mac. Each uses their own branch, local data and login credentials. Pull the latest main before starting; open a pull request when a small change is ready. Review and merge it, then pull main again. A branch is a separate workspace for code changes; a pull request is the review page for combining them.

Before creating your own commits, configure your identity in this repository:

```bash
git config user.name "Your Name"
git config user.email "YOUR_VERIFIED_GITHUB_EMAIL"
```

Use your own name and verified GitHub email, not your partner's. The course requires meaningful commits on two different days in each build week (Nov 24–30 and Dec 1–7). Automated uploads should not be treated as proof of both teammates' contributions.

## Class setup and product page
This is the active, public, template-based class repository. The starter code and completed documentation were transferred from [the original repository](https://github.com/gen-ai-lab-f26/academic-weapon-j-d), which retains the original commits. This transfer copies file contents; it does not recreate the old commit history here. Use this new repository for ongoing work and update any class submission links.

After merging the transfer, enable the Product Page: Settings → Pages → Deploy from a branch → main → /docs → Save. Expected address: https://gen-ai-lab-f26.github.io/Academic-Weapon-Bot/ (not claimed live until verified). This is a description of the product, separate from the future local dashboard.

Template website configuration and layout are retained. The template demo image remains a placeholder and is not displayed as our product. Do not commit personal course files or keys. Each teammate needs repository access and their own correctly attributed meaningful commits on two days per build week.

