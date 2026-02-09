from __future__ import annotations

from nandi.config import settings
from nandi.sinks.base import Sink


def build_sink() -> Sink:
    """Build the appropriate sink based on settings."""
    if settings.sink == "sqlite":
        from nandi.sinks.sqlite import SQLiteSink
        return SQLiteSink()
    elif settings.sink == "console":
        from nandi.sinks.console import ConsoleSink
        return ConsoleSink()
    else:
        # Default to console
        from nandi.sinks.console import ConsoleSink
        return ConsoleSink()
