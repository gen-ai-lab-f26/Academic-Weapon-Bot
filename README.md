# Academic Weapon Bot

Academic assistant by Jacobo and Daniel. Goal: connect course sources once, track deadlines, and answer from course materials with clear evidence.

## What works today
- Three short onboarding questions in the terminal.
- Persistent student profile stored outside the code repository.
- A workflow planner that reads that profile for every request.
- Deadline comparison for saved, normalized source records.

This is a foundation, not a connected AI assistant yet. Brightspace, Granola, calendar access, web search, an AI model and a dashboard are pending. No paid services are used.

## Run on your Mac
You need Python 3.10 or newer. First check `python3 --version`. If unavailable or older, stop and ask for setup help.

Clone this repository using your GitHub client, or in Terminal:

```bash
git clone https://github.com/gen-ai-lab-f26/Academic-Weapon-Bot.git
cd Academic-Weapon-Bot
```

Then:

```bash
python3 -m academic_assistant setup
python3 -m academic_assistant profile
python3 -m academic_assistant plan "What assignments are due next week?"
python3 -m unittest discover -s tests -v
```

The plan command shows the proposed workflow; it does not answer course questions or contact any source. Repeat setup to change preferences. No dependencies need installing.

On macOS the profile is stored under `~/Library/Application Support/AcademicWeapon/profile.json`. Other systems use `~/.local/share/academic-weapon/`. An optional ACADEMIC_ASSISTANT_DATA_DIR shell variable overrides this location; paths inside a Git checkout are rejected. Do not copy real profiles into the repo.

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

## First local Brightspace access test
An optional browser-based feasibility probe is now available: see [the setup guide](docs/BRIGHTSPACE_SETUP.md). It opens a separate local browser for student sign-in, then saves a course-homepage text snapshot and navigation outside the repository. Live NYU access has not been validated yet. This is not assignment extraction, document import or a complete sync. Existing onboarding commands still need no dependencies; the probe requires Playwright/Chromium in a virtual environment and a compatible macOS version.
