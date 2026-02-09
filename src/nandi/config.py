# Configuration loader for Nandi


from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    host: str = os.getenv("NANDI_HOST", "0.0.0.0")
    port: int = int(os.getenv("NANDI_PORT", "8080"))

    upstream_base_url: str = os.getenv("UPSTREAM_BASE_URL", "https://openrouter.ai/api/v1").rstrip("/")
    upstream_api_key: str = os.getenv("UPSTREAM_API_KEY", "")

    sink: str = os.getenv("NANDI_SINK", "sqlite").lower()
    sqlite_path: str = os.getenv("NANDI_SQLITE_PATH", "./nandi.db")

    redaction_enabled: bool = os.getenv("NANDI_REDACTION_ENABLED", "true").lower() == "true"
    policy_mode: str = os.getenv("NANDI_POLICY_MODE", "log").lower()  # off|log|enforce

    max_log_chars: int = int(os.getenv("NANDI_MAX_LOG_CHARS", "200000"))


settings = Settings()
