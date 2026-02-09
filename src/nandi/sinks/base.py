from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass
class CallEvent:
    """Represents a single API call event."""
    id: str
    route: str
    client_ip: str
    user_agent: str
    upstream_base_url: str
    upstream_status: int
    model: str
    req_json: str
    req_redacted_json: str
    resp_json: str
    latency_ms: int
    policy_mode: str
    policy_decision: str
    policy_reason: str


class Sink(Protocol):
    """Protocol for event sinks."""
    
    def emit(self, event: CallEvent) -> None:
        """Emit a call event."""
        ...
