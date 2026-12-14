"""
Main client module for Elysia Community API SDK.

Provides a unified interface to all API services with automatic
authentication management.
"""
import os
import logging
from typing import Optional

from dotenv import load_dotenv

from .auth import CognitoAuth
from .chat import ChatService
from .content import ContentService
from .utilities import UtilitiesService
from .admin_brands import AdminBrandsService
from .admin_widget import AdminWidgetService

logger = logging.getLogger(__name__)


class ElysiaClient:
    """
    Main client for Elysia Community API.

    Provides unified access to chat, content, and utilities services
    with automatic authentication management via AWS Cognito.

    Credentials can be loaded from environment variables (recommended)
    or passed directly to the constructor.

    Example:
        # Load from .env file
        client = ElysiaClient()

        # Or pass credentials directly
        client = ElysiaClient(
            hostname="https://api.stage.ai.informa.com",
            app_id="my-app",
            client_id="my-client-id",
            client_secret="my-secret"
        )

        # Use services
        response = client.chat.complete(query="Hello")
        upload = client.content.get_signed_url(content_id="doc-1", title="My Doc")
        encrypted = client.utilities.encrypt_filter({"category": "reports"})

    Environment Variables:
        ELYSIA_HOSTNAME: API base URL (e.g., https://api.stage.ai.informa.com)
        ELYSIA_COGNITO_DOMAIN: Cognito pool domain (e.g., https://idp.dev.ai.informa.com)
        ELYSIA_APP_ID: Application ID from onboarding
        ELYSIA_CLIENT_ID: Client ID from AWS Cognito
        ELYSIA_CLIENT_SECRET: Client secret from AWS Cognito
    """

    def __init__(
        self,
        hostname: Optional[str] = None,
        app_id: Optional[str] = None,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        cognito_domain: Optional[str] = None,
        load_env: bool = True
    ):
        """
        Initialize Elysia API client.

        Args:
            hostname: API base URL (overrides ELYSIA_HOSTNAME)
            app_id: Application ID (overrides ELYSIA_APP_ID)
            client_id: Cognito client ID (overrides ELYSIA_CLIENT_ID)
            client_secret: Cognito client secret (overrides ELYSIA_CLIENT_SECRET)
            cognito_domain: Cognito domain (overrides ELYSIA_COGNITO_DOMAIN)
            load_env: Whether to load .env file (default: True)
        """
        if load_env:
            load_dotenv()

        # Get configuration from environment or parameters
        self.base_url = (hostname or os.getenv("ELYSIA_HOSTNAME", "")).rstrip('/')
        self.app_id = app_id or os.getenv("ELYSIA_APP_ID", "")
        cognito_url = (cognito_domain or os.getenv("ELYSIA_COGNITO_DOMAIN", "")).rstrip('/')
        client_id_val = client_id or os.getenv("ELYSIA_CLIENT_ID", "")
        client_secret_val = client_secret or os.getenv("ELYSIA_CLIENT_SECRET", "")

        # Validate required configuration
        if not self.base_url:
            raise ValueError(
                "Missing ELYSIA_HOSTNAME environment variable or hostname parameter"
            )
        if not self.app_id:
            raise ValueError(
                "Missing ELYSIA_APP_ID environment variable or app_id parameter"
            )
        if not cognito_url or not client_id_val or not client_secret_val:
            raise ValueError(
                "Missing authentication configuration. Required: "
                "ELYSIA_COGNITO_DOMAIN, ELYSIA_CLIENT_ID, ELYSIA_CLIENT_SECRET"
            )

        # Initialize authentication
        self._auth = CognitoAuth(
            cognito_domain=cognito_url,
            client_id=client_id_val,
            client_secret=client_secret_val
        )

        # Initialize services
        self._chat = ChatService(
            auth=self._auth,
            base_url=self.base_url,
            app_id=self.app_id
        )

        self._content = ContentService(
            auth=self._auth,
            base_url=self.base_url,
            app_id=self.app_id
        )

        self._utilities = UtilitiesService(
            auth=self._auth,
            base_url=self.base_url
        )

        self._admin_brands = AdminBrandsService(
            auth=self._auth,
            base_url=self.base_url
        )

        self._admin_widget = AdminWidgetService(
            auth=self._auth,
            base_url=self.base_url
        )

        logger.debug(f"ElysiaClient initialized for app: {self.app_id}")

    @property
    def auth(self) -> CognitoAuth:
        """Get authentication handler."""
        return self._auth

    @property
    def chat(self) -> ChatService:
        """Get chat service."""
        return self._chat

    @property
    def content(self) -> ContentService:
        """Get content service."""
        return self._content

    @property
    def utilities(self) -> UtilitiesService:
        """Get utilities service."""
        return self._utilities

    @property
    def admin_brands(self) -> AdminBrandsService:
        """Get admin brands service (brands, inference config, node prompts)."""
        return self._admin_brands

    @property
    def admin_widget(self) -> AdminWidgetService:
        """Get admin widget service (features, branding, auth config)."""
        return self._admin_widget

    def get_token(self) -> str:
        """
        Get current authentication token.

        Returns:
            str: Access token for API authentication
        """
        return self._auth.get_token()

    def get_auth_header(self) -> dict:
        """
        Get Authorization header with Bearer token.

        Returns:
            dict: Header dict with Authorization key
        """
        return self._auth.get_auth_header()
