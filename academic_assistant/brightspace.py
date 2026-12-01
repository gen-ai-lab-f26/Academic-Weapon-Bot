"""Local, student-driven Brightspace access test. No assignment import yet."""
import argparse
import hashlib
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit, urlunsplit
from .profile import data_directory

HOST = "brightspace.nyu.edu"

def course_identity(url):
    parsed = urlsplit(url)
    match = re.fullmatch(r"/d2l/home/([1-9][0-9]*)/?", parsed.path)
    if parsed.scheme != "https" or parsed.netloc != HOST or parsed.query or parsed.fragment or not match:
        raise ValueError("Use the normal NYU course URL: https://brightspace.nyu.edu/d2l/home/COURSE_NUMBER")
    return match.group(1)

def safe_links(raw_links, base_url):
    """Keep Brightspace navigation, never arbitrary query parameters or login links."""
    result, seen = [], set()
    for link in raw_links:
        try:
            parsed = urlsplit(urljoin(base_url, link.get("href") or ""))
            if parsed.scheme != "https" or parsed.netloc != HOST or not parsed.path.startswith("/d2l/"):
                continue
            if re.search(r"login|logout|auth|token|password", parsed.path, re.I):
                continue
            query = [(k, v) for k, v in parse_qsl(parsed.query) if k in ("ou", "tId") and v.isdigit()]
            url = urlunsplit(("https", HOST, parsed.path, urlencode(query), ""))
            label = str(link.get("text") or "").strip()[:200]
            if not label or url in seen:
                continue
            seen.add(url)
            result.append({"label": label, "url": url})
        except (TypeError, ValueError):
            continue
    return result[:200]

def snapshot(course_url, current_url, title, text, raw_links, has_password=False):
    """Validate before saving. Does not certify assignment or deadline coverage."""
    course_id = course_identity(course_url)
    if current_url.rstrip("/") != course_url.rstrip("/") or has_password:
        raise ValueError("Not on the requested course homepage. Finish signing in and open that course, then retry.")
    links = safe_links(raw_links, course_url)
    if not text.strip() or not any(re.search(r"/d2l/(le|lms|lp)/", link["url"]) for link in links):
        raise ValueError("Course navigation was not detected. Nothing was saved; the page may still be loading or access may be restricted.")
    limit = 300000
    return {"schema_version": 1, "course_id": course_id, "source_url": course_url,
            "page_title": title, "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "coverage": "course_homepage_only", "assignments_imported": False,
            "text_truncated": len(text) > limit, "text": text[:limit],
            "content_sha256": hashlib.sha256(text.encode()).hexdigest(), "navigation": links}

def save_snapshot(value):
    course_id = str(value["course_id"])
    if not re.fullmatch(r"[1-9][0-9]*", course_id):
        raise ValueError("Invalid course identifier")
    root = data_directory()
    directory = root / "brightspace" / "courses" / course_id
    # Reject symlinks before creating anything outside the validated private root.
    if root not in directory.resolve().parents:
        raise ValueError("Course storage must stay under the private data directory")
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temporary = tempfile.mkstemp(prefix="snapshot-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "w") as output:
            json.dump(value, output, indent=2)
            output.write("\n")
        Path(temporary).replace(directory / "homepage.json")
    finally:
        Path(temporary).unlink(missing_ok=True)
    return directory / "homepage.json"

def inspect_course(course_url, prompt=input):
    course_identity(course_url)
    try:
        from playwright.sync_api import sync_playwright, Error
    except ImportError:
        raise ValueError("Browser dependency missing. Follow docs/BRIGHTSPACE_SETUP.md to install it in .venv.") from None
    root = data_directory()
    session = root / "brightspace" / "browser-session"
    if root not in session.resolve().parents:
        raise ValueError("Browser session must stay under the private data directory")
    session.mkdir(parents=True, exist_ok=True, mode=0o700)
    print("Opening a separate local browser. Sign into NYU there; never enter your password in Terminal.")
    print("Open the requested course homepage and wait for its navigation to finish loading.")
    print("The local browser profile retains session cookies so it can reuse an unexpired login.")
    try:
        with sync_playwright() as browser:
            context = browser.chromium.launch_persistent_context(str(session), headless=False, accept_downloads=False)
            try:
                page = context.pages[0] if context.pages else context.new_page()
                page.goto(course_url, wait_until="domcontentloaded", timeout=60000)
                if prompt("When the correct course is visible, type yes here to save its visible text locally (anything else cancels): ").strip().lower() != "yes":
                    print("Cancelled. No course snapshot saved; the local browser session may have been retained.")
                    return None
                # Locator evaluation pierces open shadow roots, which Brightspace navigation can use.
                raw_links = page.locator("a[href]").evaluate_all("nodes => nodes.map(a => ({href:a.href,text:a.innerText || a.getAttribute('aria-label') || ''}))")
                text = page.locator("body").inner_text(timeout=10000)
                value = snapshot(course_url, page.url, page.title(), text, raw_links,
                                 has_password=page.locator('input[type="password"]:visible').count() > 0)
                destination = save_snapshot(value)
                print("Course homepage snapshot saved locally. Assignments and documents are NOT imported yet.")
                print("Saved navigation entries:", len(value["navigation"]))
                print("Local file:", destination)
                return destination
            finally:
                context.close()
    except Error:
        raise ValueError("Browser connection test failed. Check Chromium installation, internet access and the NYU sign-in window. No successful sync is claimed; retry with the setup guide.") from None

def main():
    parser = argparse.ArgumentParser(description="Test local access to one NYU Brightspace course")
    parser.add_argument("course_url")
    args = parser.parse_args()
    try:
        inspect_course(args.course_url)
    except (ValueError, OSError) as error:
        parser.exit(1, str(error) + "\n")
    except (EOFError, KeyboardInterrupt):
        parser.exit(1, "\nCancelled. No successful sync is claimed.\n")

if __name__ == "__main__":
    main()
