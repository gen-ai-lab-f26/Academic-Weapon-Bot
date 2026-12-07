"""Persistent preferences, deliberately outside any Git checkout."""
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

USES = ("Deadlines", "Exam preparation", "Understanding materials", "Planning my week")
GOALS = ("Improve grades", "Understand subjects better", "Stay organized", "Balance my time")
STYLES = ("Short sessions across several days", "Longer sessions near the exam", "A mix", "I'm not sure")

def data_directory():
    override = os.environ.get("ACADEMIC_ASSISTANT_DATA_DIR")
    if override:
        path = Path(override).expanduser().resolve()
        if not Path(override).expanduser().is_absolute():
            raise ValueError("Data directory must be an absolute path outside your repository.")
    elif sys.platform == "darwin":
        path = Path.home() / "Library" / "Application Support" / "AcademicWeapon"
    else:
        path = Path.home() / ".local" / "share" / "academic-weapon"
    path = path.resolve()
    code_root = Path(__file__).resolve().parent.parent
    if path == code_root or code_root in path.parents or any((p / ".git").exists() for p in (path, *path.parents)):
        raise ValueError("Choose a data directory outside every Git checkout.")
    return path

def validate(profile):
    if not isinstance(profile, dict) or profile.get("schema_version") != 1:
        raise ValueError("Unsupported profile format; run setup again.")
    for field, choices, maximum in (("main_uses", USES, 2), ("semester_goals", GOALS, len(GOALS))):
        values = profile.get(field)
        if not isinstance(values, list) or not 1 <= len(values) <= maximum or any(v not in choices for v in values) or len(set(values)) != len(values):
            raise ValueError("Invalid " + field)
    if profile.get("study_style") not in STYLES:
        raise ValueError("Invalid study_style")
    return profile

def save_profile(main_uses, semester_goals, study_style):
    profile = validate(dict(schema_version=1, main_uses=main_uses, semester_goals=semester_goals,
                            study_style=study_style, updated_at=datetime.now(timezone.utc).isoformat()))
    directory = data_directory()
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    temporary = directory / "profile.tmp"
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as output:
        json.dump(profile, output, indent=2)
        output.write("\n")
    temporary.replace(directory / "profile.json")
    return profile

def load_profile():
    path = data_directory() / "profile.json"
    if not path.exists():
        return None
    return validate(json.loads(path.read_text()))


def load_secrets():
    """Read KEY=VALUE pairs from secrets.env in the data directory.

    Sets each key in os.environ only when the variable is not already present.
    Skips blank lines and lines beginning with #. Never logs values.
    Raises ValueError (via data_directory) if the data directory is inside a
    git checkout.
    """
    path = data_directory() / "secrets.env"
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip()
        if key and key not in os.environ:
            os.environ[key] = value
