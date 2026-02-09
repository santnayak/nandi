# Upstream request/response logic
from __future__ import annotations

import logging
from typing import Any, Dict, Tuple

import httpx

from nandi.config import settings

logger = logging.getLogger(__name__)


async def post_chat_completions(payload: Dict[str, Any], headers: Dict[str, str]) -> Tuple[int, Dict[str, Any]]:
    """
    Forward chat completion request to upstream API.
    Returns (status_code, response_json)
    """
    url = f"{settings.upstream_base_url}/chat/completions"
    
    # Filter and prepare headers
    filtered_headers = {
        k: v for k, v in headers.items()
        if k.lower() not in ["host", "content-length", "transfer-encoding"]
    }
    
    # Add API key if configured
    if settings.upstream_api_key:
        filtered_headers["Authorization"] = f"Bearer {settings.upstream_api_key}"
    
    logger.info(f"Forwarding to: {url}")
    logger.info(f"Request payload: {payload}")
    
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                url,
                json=payload,
                headers=filtered_headers
            )
            
            logger.info(f"Upstream status: {response.status_code}")
            logger.info(f"Response: {response.text[:500]}")
            
            try:
                resp_data = response.json()
            except Exception:
                resp_data = {"error": {"message": response.text, "type": "upstream_error"}}
            
            return response.status_code, resp_data
            
    except Exception as e:
        logger.error(f"Upstream request failed: {e}")
        return 500, {"error": {"message": str(e), "type": "upstream_connection_error"}}
