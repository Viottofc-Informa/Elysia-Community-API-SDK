"""
Shared HTTP helper.

Used by the admin services only. The older services (auth, chat, content,
utilities) predate it and call `requests` directly; they are left alone to keep
this change surgical. New code should use `request_json`.
"""
import logging
from typing import Any, Dict, Optional

import requests

from .auth import CognitoAuth

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT = 120


def request_json(
    auth: CognitoAuth,
    method: str,
    url: str,
    *,
    params: Optional[Dict[str, Any]] = None,
    json: Optional[Dict[str, Any]] = None,
    timeout: int = DEFAULT_TIMEOUT,
) -> Any:
    """
    Send a JSON request with the auth header and raise on HTTP errors.

    Args:
        auth: Cognito authentication instance
        method: HTTP method (GET, POST, PUT, DELETE)
        url: Full request URL
        params: Query parameters
        json: Request body, serialised as JSON
        timeout: Request timeout in seconds. The older services pass no timeout
            at all, so a stalled call can hang forever; new code always sets one.

    Returns:
        Parsed JSON body, or an empty dict for 204/empty responses.

    Raises:
        requests.HTTPError: If the API returns a non-2xx status.
    """
    headers = {**auth.get_auth_header(), "Content-Type": "application/json"}
    logger.debug("%s %s", method, url)

    response = requests.request(
        method,
        url,
        headers=headers,
        params=params,
        json=json,
        timeout=timeout,
    )
    response.raise_for_status()

    return response.json() if response.content else {}
