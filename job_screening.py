"""Strict, evidence-based screening for fully remote, Iran-eligible, low-friction roles."""

from __future__ import annotations

import html
import re
from typing import Any, Dict, List, Tuple


REMOTE_CONFLICT = re.compile(
    r"\b(?:hybrid|on[ -]?site|in[ -]?office|office[ -]based|partly remote|partially remote|"
    r"remote[- ]first with office days|must commute)\b|"
    r"\b(?:\d+|one|two|three|four|five)\s+days?\s+(?:per|a)\s+week\s+(?:in|at)\s+(?:the\s+)?office\b",
    re.IGNORECASE,
)

IRAN_EXCLUSION = re.compile(
    r"\b(?:not\s+(?:open|available|eligible|supported)|cannot|can't|can not|unable to|not able to|"
    r"do not|don't|excluding|except(?: for)?|exclude|restricted from|prohibited from|"
    r"not hiring|not accepting)\b.{0,70}\biran\b|"
    r"\bno\s+(?:applicants?|candidates?|hiring|applications?)\s+(?:from|in)\b.{0,70}\biran\b|"
    r"\biran\b.{0,70}\b(?:not\s+(?:open|available|eligible|supported)|cannot|can't|"
    r"can not|unable to|excluded|not hiring|not accepting|restricted|prohibited)\b|"
    r"\biran\b.{0,80}\bsanction(?:ed|s)?\b|\bsanction(?:ed|s)?\b.{0,80}\biran\b",
    re.IGNORECASE | re.DOTALL,
)

IRAN_ALLOWED = re.compile(
    r"\b(?:remote(?:\s+work)?\s+(?:from|in|within)\s+iran|"
    r"(?:based|located|residing)\s+in\s+iran|"
    r"(?:applicants?|candidates?|residents?|employees?)\s+(?:based\s+|located\s+|residing\s+)?(?:in|from)\s+iran|"
    r"residents?\s+of\s+iran|"
    r"iranian\s+(?:applicants?|candidates?|residents?|employees?)|"
    r"(?:open|available|eligible|accepting|hiring)\s+(?:applicants?|candidates?|employees?)\s+from\s+iran|"
    r"iran\s+(?:is\s+)?(?:included|eligible|accepted|supported))\b",
    re.IGNORECASE,
)

WORLDWIDE_ALLOWED = re.compile(
    r"\bremote(?:\s+work)?\s+(?:available\s+)?worldwide\b|"
    r"\bworldwide\s+(?:remote|role|position|opening|applicants?|applications?)\b|"
    r"\bwork(?:ing)?\s+from\s+anywhere(?:\s+in\s+the\s+world)?\b|"
    r"\bremote(?:ly)?\s+from\s+anywhere(?:\s+in\s+the\s+world)?\b|"
    r"\b(?:open\s+to|accept(?:ing)?|welcome)\s+(?:applicants?|candidates?|applications?)\s+from\s+all\s+countries\b|"
    r"\ball\s+countries\s+(?:are\s+)?(?:eligible|accepted|supported)\b",
    re.IGNORECASE,
)

REGION_ONLY = re.compile(
    r"\b(?:remote|work|hiring|open|roles?|positions?|applicants?|candidates?)\s+(?:only\s+)?"
    r"(?:in|within|from|for|limited\s+to)\s+(?:the\s+)?"
    r"(?:u\.?s\.?|u\.?s\.?a\.?|united states|north america|canada|europe|european union|eu|eea|"
    r"united kingdom|uk|great britain|australia|new zealand|india|singapore|japan|south korea|apac)"
    r"(?:\s+only)?\b|"
    r"\b(?:u\.?s\.?|u\.?s\.?a\.?|united states|north america|europe|european union|eu|eea|"
    r"united kingdom|uk|australia|new zealand|india|singapore|japan|south korea|apac)\s+only\b|"
    r"\b(?:must be|requirement is|applicants? must be|candidates? must be)\s+"
    r"(?:based|located|resident|residing)\s+in\s+(?:the\s+)?"
    r"(?:u\.?s\.?|u\.?s\.?a\.?|united states|north america|canada|europe|eu|eea|"
    r"united kingdom|uk|australia|new zealand|india|singapore|japan|south korea|apac)\b",
    re.IGNORECASE,
)

EASY_APPLICATION = (
    (re.compile(r"\beasy[ -]apply\b", re.IGNORECASE), "explicit Easy Apply"),
    (re.compile(r"\bquick[ -]apply\b", re.IGNORECASE), "explicit Quick Apply"),
    (re.compile(r"\bone[ -]click(?:\s+(?:application|apply))?\b|\bapply\s+in\s+one\s+click\b", re.IGNORECASE), "one-click application"),
    (re.compile(r"\bapply\s+(?:by|via)\s+email\b", re.IGNORECASE), "apply by email"),
    (re.compile(r"\bemail\s+(?:your\s+)?(?:cv|resume)\b", re.IGNORECASE), "email CV/resume route"),
    (re.compile(r"\bsend\s+(?:your\s+)?(?:cv|resume)\s+(?:directly\s+)?(?:to|via\s+email)\b", re.IGNORECASE), "direct CV/resume email route"),
    (re.compile(r"\bsubmit\s+(?:your\s+)?(?:cv|resume)\s+by\s+email\b", re.IGNORECASE), "submit CV/resume by email"),
)


def _plain_text(value: Any) -> str:
    text = html.unescape(str(value or ""))
    return re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", text)).strip()


def _combined_text(job: Any) -> str:
    tags = getattr(job, "tags", []) or []
    parts = [
        getattr(job, "title", ""),
        getattr(job, "location", ""),
        " ".join(str(tag) for tag in tags),
        getattr(job, "description", ""),
        getattr(job, "url", ""),
        getattr(job, "apply_url", ""),
    ]
    return _plain_text(" ".join(str(part or "") for part in parts))


def assess_remote(job: Any) -> Tuple[str, str]:
    """A remote-only source is evidence unless the posting contradicts it."""
    text = _combined_text(job)
    if REMOTE_CONFLICT.search(text):
        return "rejected", "Posting mentions hybrid, on-site, or office-based work"
    evidence = _plain_text(getattr(job, "remote_evidence", ""))
    if not evidence:
        return "unverified", "No explicit remote-workplace evidence in the source data"
    return "confirmed", evidence


def assess_iran_eligibility(job: Any) -> Tuple[str, str]:
    """Require Iran-specific or explicit worldwide eligibility; remote alone is insufficient."""
    text = _combined_text(job)
    if IRAN_EXCLUSION.search(text):
        return "excluded", "Posting explicitly excludes Iran or cites Iran-related restrictions"
    if REGION_ONLY.search(text):
        return "excluded", "Posting limits applicants to a region that excludes Iran"

    location = _plain_text(getattr(job, "location", ""))
    if re.search(r"\biran\b", location, re.IGNORECASE):
        return "confirmed", "Posting location explicitly includes Iran"
    match = IRAN_ALLOWED.search(text)
    if match:
        return "confirmed", "Posting explicitly names applicants or remote work from Iran"

    if re.search(r"\b(?:worldwide|anywhere|global|all countries)\b", location, re.IGNORECASE):
        return "confirmed", "Posting location explicitly says worldwide/all countries"
    match = WORLDWIDE_ALLOWED.search(text)
    if match:
        return "confirmed", "Posting explicitly allows worldwide/all-country remote applicants"
    return "unverified", "No explicit Iran or worldwide applicant-eligibility statement"


def assess_simple_application(job: Any) -> Tuple[str, str]:
    """Only count explicit low-friction application instructions, not a generic job link."""
    text = _combined_text(job)
    apply_url = _plain_text(getattr(job, "apply_url", ""))
    if apply_url.lower().startswith("mailto:"):
        return "confirmed", "direct email application link"
    for pattern, evidence in EASY_APPLICATION:
        match = pattern.search(text)
        if match:
            nearby = text[max(0, match.start() - 24):match.end() + 24]
            if re.search(r"\b(?:not|no longer|isn't|is not)\s+$", nearby[:match.start() - max(0, match.start() - 24)], re.IGNORECASE):
                continue
            return "confirmed", evidence
    return "unverified", "No explicit Easy Apply, Quick Apply, one-click, or direct email route"


def screen_job(job: Any) -> Dict[str, Any]:
    remote_status, remote_evidence = assess_remote(job)
    iran_status, iran_evidence = assess_iran_eligibility(job)
    application_status, application_evidence = assess_simple_application(job)
    failures: List[str] = []
    if remote_status != "confirmed":
        failures.append("fully remote status is not confirmed")
    if iran_status != "confirmed":
        failures.append("Iran eligibility is not confirmed")
    if application_status != "confirmed":
        failures.append("a simple application route is not confirmed")
    return {
        "remote_status": remote_status,
        "remote_evidence": remote_evidence,
        "iran_status": iran_status,
        "iran_evidence": iran_evidence,
        "application_status": application_status,
        "application_evidence": application_evidence,
        "screening_passed": not failures,
        "screening_reasons": failures,
    }
