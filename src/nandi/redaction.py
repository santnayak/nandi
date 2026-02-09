from __future__ import annotations

import json
import re
from typing import Any

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
OPENAI_KEY_RE = re.compile(r"\bsk-[A-Za-z0-9]{16,}\b")
IP_RE = re.compile(r"\b(\d{1,3}\.){3}\d{1,3}\b")
# More specific path pattern: Unix absolute paths with at least 2 segments, avoiding model names
PATH_RE = re.compile(r"(?:/[a-zA-Z0-9_\-]+){2,}(?:/[a-zA-Z0-9_\-\.]+)*")  # /home/user or /etc/config/file.txt

# Date patterns (multiple formats)
DATE_ISO_RE = re.compile(r"\b\d{4}[-/]\d{1,2}[-/]\d{1,2}\b")  # YYYY-MM-DD or YYYY/MM/DD
DATE_US_RE = re.compile(r"\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b")  # MM/DD/YYYY or DD-MM-YY
DATE_WRITTEN_RE = re.compile(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b", re.IGNORECASE)  # February 9, 2026
DATE_WRITTEN_REV_RE = re.compile(r"\b\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b", re.IGNORECASE)  # 9 February 2026


def _redact_text(s: str) -> str:
    s = EMAIL_RE.sub("<REDACTED:EMAIL>", s)
    s = OPENAI_KEY_RE.sub("<REDACTED:API_KEY>", s)
    s = IP_RE.sub("<REDACTED:IP>", s)
    # Redact dates in various formats
    s = DATE_WRITTEN_RE.sub("<REDACTED:DATE>", s)
    s = DATE_WRITTEN_REV_RE.sub("<REDACTED:DATE>", s)
    s = DATE_ISO_RE.sub("<REDACTED:DATE>", s)
    s = DATE_US_RE.sub("<REDACTED:DATE>", s)
    # Optional: filesystem paths can be very useful for debugging; redact if you want maximum privacy
    s = PATH_RE.sub("<REDACTED:PATH>", s)
    return s


def redact_payload(payload: Any) -> Any:
    """
    Redact string fields in a JSON-like object. Keeps structure intact.
    """
    if isinstance(payload, str):
        return _redact_text(payload)
    if isinstance(payload, list):
        return [redact_payload(x) for x in payload]
    if isinstance(payload, dict):
        return {k: redact_payload(v) for k, v in payload.items()}
    return payload


def to_json_limited(obj: Any, max_chars: int) -> str:
    s = json.dumps(obj, ensure_ascii=False)
    if len(s) <= max_chars:
        return s
    return s[:max_chars] + "...<TRUNCATED>"
