# First Brightspace connection test (local only)

This step opens an app-controlled browser on your Mac and saves the selected course homepage's visible text and navigation. It is a feasibility probe, not a completed assignment/document importer. It never asks for a password in Terminal, submits coursework, extracts browser cookies into chat, or calls an AI provider.

## Before installing
Check macOS in Apple menu → About This Mac. Current Playwright documentation lists macOS 14+; report your version if older instead of changing your operating system for this test. Python 3.10+ is required by this project. Installing Chromium takes disk space; no course videos/audio are downloaded.

## Install once, from the repository folder

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-browser.txt
python -m playwright install chromium
```

Playwright documentation: https://playwright.dev/python/docs/intro and https://playwright.dev/python/docs/api/class-browsertype#browser-type-launch-persistent-context

## Run

Use the normal course URL copied from Brightspace, replacing COURSE_NUMBER:

```bash
python -m academic_assistant.brightspace https://brightspace.nyu.edu/d2l/home/COURSE_NUMBER
```

Sign in normally in the separate browser (including NYU verification if requested). If login returns to the Brightspace homepage, navigate to the requested course. Wait until course text and navigation are loaded. Return to Terminal and type `yes`. The tool validates the page address and checks for navigation before saving. If it fails, report the short Terminal message; do not share cookies or full profile/session files. It may require adaptation to NYU's rendered navigation.

The first test needs a student confirmation; this is for validating access, not the intended permanent upload workflow. The next importer must retrieve assignments/documents automatically after this access path is proven.

## Where data goes
On macOS: `~/Library/Application Support/AcademicWeapon/brightspace/` (unless an outside-repository data-directory override is set). `courses/COURSE_NUMBER/homepage.json` contains the source URL, timestamp, content hash, partial-coverage status, visible course text and sanitized navigation. It overwrites that course's last homepage snapshot only after a successful read; this is not change tracking yet.

`browser-session/` holds a separate local browser profile with session cookies. A live session can be reused; NYU still controls expiration. This folder is sensitive and is not encrypted by this app. Never copy it into GitHub or send it to a teammate. To disconnect locally, close the browser, then delete that session folder using Finder. Each teammate signs into their own account. The browser still contacts NYU and its sign-in services normally.

No grades, assignments or documents are deliberately enumerated by this probe, but course-homepage text can contain personal academic information. It stays local. The tool does not load iframes' text or guarantee complete shadow-root content, does not extract deadlines, and does not certify that all materials are available.

## Next checkpoint
Confirm the correct course opens and a snapshot is saved; then examine navigation locally to implement assignment retrieval and one course-file download. Do not treat this homepage snapshot as deadline verification or a completed sync.
