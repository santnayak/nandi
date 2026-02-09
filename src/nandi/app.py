# Entry point for the Nandi app
from __future__ import annotations

import logging
import time
import uuid
from typing import Any, Dict

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from nandi.config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
from nandi.redaction import redact_payload, to_json_limited
from nandi.policy import evaluate_policy
from nandi.upstream import post_chat_completions
from nandi.sinks import build_sink
from nandi.sinks.base import CallEvent

app = FastAPI(title="Nandi", version="0.1.0")
sink = build_sink()


@app.get("/health")
async def health() -> Dict[str, str]:
    return {"status": "ok", "sink": settings.sink}


@app.post("/api/v1/chat/completions")
@app.post("/v1/chat/completions")
async def chat_completions(req: Request) -> JSONResponse:
    call_id = str(uuid.uuid4())
    t0 = time.perf_counter()

    route = req.url.path
    client_ip = (req.client.host if req.client else "") or ""
    user_agent = req.headers.get("user-agent", "")

    payload: Dict[str, Any] = await req.json()

    # Enforce non-streaming for MVP
    if payload.get("stream") is True:
        return JSONResponse(
            status_code=400,
            content={"error": {"message": "Streaming not supported in MVP. Set stream=false.", "type": "nandi_mvp"}},
        )

    model = str(payload.get("model", ""))

    # Redaction
    redacted_obj: Any = payload
    if settings.redaction_enabled:
        redacted_obj = redact_payload(payload)

    # Policy
    policy_mode = settings.policy_mode
    policy_decision = "allow"
    policy_reason = ""

    if policy_mode in ("log", "enforce"):
        pr = evaluate_policy(redacted_obj)
        policy_decision, policy_reason = pr.decision, pr.reason

        if policy_mode == "enforce" and policy_decision == "deny":
            latency_ms = int((time.perf_counter() - t0) * 1000)
            # Log denied call (no upstream)
            sink.emit(
                CallEvent(
                    id=call_id,
                    route=route,
                    client_ip=client_ip,
                    user_agent=user_agent,
                    upstream_base_url=settings.upstream_base_url,
                    upstream_status=403,
                    model=model,
                    req_json=to_json_limited(payload, settings.max_log_chars),
                    req_redacted_json=to_json_limited(redacted_obj, settings.max_log_chars),
                    resp_json=to_json_limited({"error": {"message": "Blocked by policy", "reason": policy_reason}}, settings.max_log_chars),
                    latency_ms=latency_ms,
                    policy_mode=policy_mode,
                    policy_decision=policy_decision,
                    policy_reason=policy_reason,
                )
            )
            return JSONResponse(
                status_code=403,
                content={"error": {"message": "Blocked by policy", "reason": policy_reason, "type": "nandi_policy"}},
            )

    # Upstream call - send REDACTED data to upstream LLM
    status, upstream_data = await post_chat_completions(redacted_obj, dict(req.headers))
    latency_ms = int((time.perf_counter() - t0) * 1000)

    # Persist event
    sink.emit(
        CallEvent(
            id=call_id,
            route=route,
            client_ip=client_ip,
            user_agent=user_agent,
            upstream_base_url=settings.upstream_base_url,
            upstream_status=status,
            model=model,
            req_json=to_json_limited(payload, settings.max_log_chars),
            req_redacted_json=to_json_limited(redacted_obj, settings.max_log_chars),
            resp_json=to_json_limited(upstream_data, settings.max_log_chars),
            latency_ms=latency_ms,
            policy_mode=policy_mode,
            policy_decision=policy_decision,
            policy_reason=policy_reason,
        )
    )

    return JSONResponse(status_code=status, content=upstream_data)


def run() -> None:
    import uvicorn

    uvicorn.run("nandi.app:app", host=settings.host, port=settings.port, reload=False)
