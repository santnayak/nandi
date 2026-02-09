from __future__ import annotations

import logging
import sqlite3
from nandi.config import settings
from nandi.sinks.base import CallEvent, Sink

logger = logging.getLogger(__name__)


class SQLiteSink(Sink):
    """SQLite sink for persisting events."""
    
    def __init__(self):
        self.db_path = settings.sqlite_path
        self._init_db()
    
    def _init_db(self) -> None:
        """Initialize database schema."""
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS calls (
                    id TEXT PRIMARY KEY,
                    route TEXT,
                    client_ip TEXT,
                    user_agent TEXT,
                    upstream_base_url TEXT,
                    upstream_status INTEGER,
                    model TEXT,
                    req_json TEXT,
                    req_redacted_json TEXT,
                    resp_json TEXT,
                    latency_ms INTEGER,
                    policy_mode TEXT,
                    policy_decision TEXT,
                    policy_reason TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
        finally:
            conn.close()
    
    def emit(self, event: CallEvent) -> None:
        """Persist event to SQLite."""
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute("""
                INSERT INTO calls (
                    id, route, client_ip, user_agent, upstream_base_url,
                    upstream_status, model, req_json, req_redacted_json,
                    resp_json, latency_ms, policy_mode, policy_decision, policy_reason
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                event.id, event.route, event.client_ip, event.user_agent,
                event.upstream_base_url, event.upstream_status, event.model,
                event.req_json, event.req_redacted_json, event.resp_json,
                event.latency_ms, event.policy_mode, event.policy_decision,
                event.policy_reason
            ))
            conn.commit()
            logger.info(f"Persisted call {event.id} to SQLite")
        except Exception as e:
            logger.error(f"Failed to persist to SQLite: {e}")
        finally:
            conn.close()
