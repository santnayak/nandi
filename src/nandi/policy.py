# Policy enforcement logic
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class PolicyResult:
    decision: str  # "allow" or "deny"
    reason: str


def evaluate_policy(payload: Any) -> PolicyResult:
    """
    Simple policy evaluation. Can be extended with custom rules.
    For MVP, always allow.
    """
    # Example: check for blocked keywords
    # if "bad_word" in str(payload):
    #     return PolicyResult(decision="deny", reason="Contains blocked content")
    
    return PolicyResult(decision="allow", reason="")
