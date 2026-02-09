from __future__ import annotations

import logging
from nandi.sinks.base import CallEvent, Sink

logger = logging.getLogger(__name__)


class ConsoleSink(Sink):
    """Simple console logger sink."""
    
    def emit(self, event: CallEvent) -> None:
        logger.info("=" * 80)
        logger.info(f"Call ID: {event.id}")
        logger.info(f"Route: {event.route}")
        logger.info(f"Client: {event.client_ip} ({event.user_agent})")
        logger.info(f"Model: {event.model}")
        logger.info(f"🌐 Upstream URL: {event.upstream_base_url}/chat/completions")
        logger.info(f"📡 Upstream Status: {event.upstream_status}")
        logger.info(f"⏱️  Latency: {event.latency_ms}ms")
        logger.info(f"Policy: {event.policy_mode} -> {event.policy_decision} {event.policy_reason}")
        logger.info(f"📤 Request: {event.req_json[:200]}...")
        logger.info(f"🔒 Redacted: {event.req_redacted_json[:200]}...")
        logger.info(f"📥 Response: {event.resp_json[:200]}...")
        logger.info("=" * 80)
