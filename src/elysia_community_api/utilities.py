"""
Utilities service module for Elysia Community API.
"""
import logging
from typing import Dict, Any

import requests

from .auth import CognitoAuth

logger = logging.getLogger(__name__)


class UtilitiesService:
    """
    Service for utility operations like encryption.

    Provides encryption for metadata filters used in chat completions.
    Encrypted filters allow secure filtering of RAG context.

    Example:
        utils = UtilitiesService(auth=auth, base_url="https://api.stage.ai.informa.com")

        encrypted = utils.encrypt_filter({
            "category": "reports",
            "author": "john.doe",
            "tags": ["urgent"]
        })

        # Use encrypted filter in chat
        chat.complete(
            query="Find reports",
            metadata={"context": encrypted}
        )
    """

    def __init__(self, auth: CognitoAuth, base_url: str):
        """
        Initialize utilities service.

        Args:
            auth: Cognito authentication instance
            base_url: API base URL
        """
        self.auth = auth
        self.base_url = base_url.rstrip('/')

    def encrypt_filter(self, filter_data: Dict[str, Any]) -> str:
        """
        Encrypt metadata filter for use in chat completion queries.

        This encryption is client-specific and allows secure filtering
        of RAG context when querying documents.

        Args:
            filter_data: Dictionary containing filter criteria. Supported fields:
                - title: str
                - category: str
                - author: str
                - tags: List[str]
                - regions: List[str]
                - accessGroups: List[str]
                - Any custom metadata fields

        Returns:
            str: Encrypted filter string for use in metadata context

        Raises:
            requests.HTTPError: If API request fails

        Example:
            filter_data = {
                "title": "Q4 Report",
                "category": "Financial",
                "tags": ["urgent", "quarterly"],
                "regions": ["US", "EU"]
            }
            encrypted = utils.encrypt_filter(filter_data)
        """
        url = f"{self.base_url}/v1/ai/encrypt-filter"

        headers = {
            **self.auth.get_auth_header(),
            "Content-Type": "application/json"
        }

        logger.debug(f"Encrypting filter with {len(filter_data)} fields")

        response = requests.post(url, headers=headers, json=filter_data)
        response.raise_for_status()

        data = response.json()
        encrypted = data.get("encrypted_filter", "")

        logger.debug(f"Filter encrypted successfully")

        return encrypted
