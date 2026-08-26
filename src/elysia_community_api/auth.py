"""
Authentication module for Elysia Community API using AWS Cognito OAuth2.
"""
import base64
import logging
from typing import Dict, Optional

import requests

logger = logging.getLogger(__name__)


class CognitoAuth:
    """
    Handles AWS Cognito OAuth2 client credentials authentication flow.

    This class manages token acquisition and caching for API requests.
    Tokens are automatically refreshed when needed.

    Example:
        auth = CognitoAuth(
            cognito_domain="https://idp.dev.ai.informa.com",
            client_id="your-client-id",
            client_secret="your-client-secret"
        )
        token = auth.get_token()
        headers = auth.get_auth_header()
    """

    def __init__(
        self,
        cognito_domain: str,
        client_id: str,
        client_secret: str
    ):
        """
        Initialize Cognito authentication handler.

        Args:
            cognito_domain: Cognito pool domain URL
            client_id: Application client ID
            client_secret: Application client secret
        """
        self.cognito_domain = cognito_domain.rstrip('/')
        self.client_id = client_id
        self.client_secret = client_secret
        self._token: Optional[str] = None

    def get_token(self) -> str:
        """
        Retrieve authentication token from Cognito.

        Retrieves a new token if none exists, otherwise returns cached token.

        Returns:
            str: Access token for API authentication

        Raises:
            RuntimeError: If token cannot be retrieved from response
            requests.HTTPError: If authentication request fails
        """
        if self._token:
            logger.debug("Using cached authentication token")
            return self._token

        url = f"{self.cognito_domain}/oauth2/token"

        headers = {
            "Content-Type": "application/x-www-form-urlencoded"
        }

        params = {
            "grant_type": "client_credentials",
            "scope": "iris.apis/ai"
        }

        logger.debug("Requesting new authentication token from Cognito")

        response = requests.post(
            url,
            headers=headers,
            params=params,
            auth=(self.client_id, self.client_secret)
        )

        response.raise_for_status()

        token_data = response.json()
        token = token_data.get("access_token")

        if not token:
            raise RuntimeError(
                f"Authentication failed: No access token in response. "
                f"Response data: {token_data}"
            )

        self._token = token
        logger.info("Successfully obtained authentication token")

        return token

    def get_auth_header(self) -> Dict[str, str]:
        """
        Get Authorization header with Bearer token.

        Returns:
            Dict[str, str]: Header dict with Authorization key
        """
        token = self.get_token()
        return {"Authorization": f"Bearer {token}"}

    def clear_token(self) -> None:
        """
        Clear cached token to force re-authentication.

        Call this method if token becomes invalid or after token expiry.
        """
        self._token = None
        logger.debug("Authentication token cleared from cache")


def load_auth_from_env() -> CognitoAuth:
    """
    Create CognitoAuth instance from environment variables.

    Required environment variables:
        - ELYSIA_COGNITO_DOMAIN
        - ELYSIA_CLIENT_ID
        - ELYSIA_CLIENT_SECRET

    Returns:
        CognitoAuth: Configured authentication instance

    Raises:
        ValueError: If required environment variables are missing
    """
    import os

    required_vars = [
        "ELYSIA_COGNITO_DOMAIN",
        "ELYSIA_CLIENT_ID",
        "ELYSIA_CLIENT_SECRET"
    ]

    missing = [var for var in required_vars if not os.getenv(var)]
    if missing:
        raise ValueError(
            f"Missing required environment variables: {', '.join(missing)}"
        )

    return CognitoAuth(
        cognito_domain=os.getenv("ELYSIA_COGNITO_DOMAIN"),
        client_id=os.getenv("ELYSIA_CLIENT_ID"),
        client_secret=os.getenv("ELYSIA_CLIENT_SECRET")
    )
