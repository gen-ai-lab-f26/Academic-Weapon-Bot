"""Explicit workflow planning and deterministic saved-source checks."""
from datetime import datetime, timedelta, timezone
from .profile import load_profile

TOOLS = {
    "brightspace_sync": "not_connected",
    "course_search": "local_class_text_lexical_retrieval",
    "granola_transcript_search": "not_connected",
    "calendar_read": "not_connected",
    "deadline_verifier": "saved_record_comparison_only",
    "answer_reviewer": "quote_membership_only_not_semantic_verification",
    "web_search": "not_connected",
}

def plan_request(question):
    if not question.strip():
        raise ValueError("Enter a question.")
    profile = load_profile()  # Reload every request; do not rely on chat memory.
    if profile is None:
        raise ValueError("Run setup first so the assistant knows your priorities.")
    return {
        "status": "workflow_plan_only",
        "question": question,
        "profile": profile,
        "steps": ["Read saved priorities", "Choose sources and check freshness",
                  "Retrieve evidence", "Compare deadlines when relevant",
                  "Draft a direct answer", "Review factual support", "Show sources and sync status"],
        "tools": dict(TOOLS),
        "network_calls": 0,
        "login_required": False,
        "notice": "No course answer generated. Source connections and model are not implemented.",
    }

def _instant(value):
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.utcoffset() is None:
        raise ValueError("A timezone is required.")
    return result

def verify_deadline(records, now=None, max_age=timedelta(days=7)):
    """Compare records for one assignment. Freshness is configurable, not proof of currency."""
    now = now or datetime.now(timezone.utc)
    if now.utcoffset() is None:
        raise ValueError("now requires a timezone")
    if not records:
        return {"status": "missing", "sources": [], "checked_live": False}
    assignment_ids = {r.get("assignment_id") for r in records}
    if len(assignment_ids) != 1 or None in assignment_ids or "" in assignment_ids:
        raise ValueError("Compare sources for exactly one identified assignment.")
    evidence, instants = [], set()
    incomplete = False
    for record in records:
        item = dict(record)
        try:
            if not record.get("source_id") or not record.get("source_location"):
                raise ValueError("Missing source reference")
            due = _instant(record["due_at"])
            fetched = _instant(record["retrieved_at"])
            if fetched > now:
                raise ValueError("Future retrieval time")
            item["freshness"] = "stale" if now - fetched > max_age else "within_age_limit"
            item["validation"] = "valid"
            instants.add(due)
        except (KeyError, ValueError, TypeError, AttributeError):
            item["validation"] = "incomplete_or_invalid"
            item["freshness"] = "unknown"
            incomplete = True
        evidence.append(item)
    status = "conflict" if len(instants) > 1 else "incomplete" if incomplete else "single_source" if len(records) == 1 else "agreement"
    return {"status": status, "sources": evidence, "checked_live": False,
            "notice": "Compared saved records only. A recent sync does not guarantee no later updates."}

