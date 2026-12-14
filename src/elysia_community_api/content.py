"""
Content service module for Elysia Community API.
"""
import logging
from typing import Optional, List, Dict, Any
from pathlib import Path

import requests

from .auth import CognitoAuth
from .models import ContentUploadResponse

logger = logging.getLogger(__name__)


class ContentService:
    """
    Service for content upload, management and ingestion operations.

    Handles file uploads to S3, file listing, deletion, and document ingestion
    for vector database storage (RAG).

    Example:
        content = ContentService(auth=auth, base_url="https://api.stage.ai.informa.com", app_id="my-app")

        # Get signed URL for upload
        upload_info = content.get_signed_url(content_id="doc-123", title="My Doc")

        # Upload file to S3
        content.upload_file(upload_info.signed_url, "./document.pdf")

        # Start ingestion
        content.ingest(file_name="document.pdf")
    """

    def __init__(self, auth: CognitoAuth, base_url: str, app_id: str):
        """
        Initialize content service.

        Args:
            auth: Cognito authentication instance
            base_url: API base URL
            app_id: Application ID
        """
        self.auth = auth
        self.base_url = base_url.rstrip('/')
        self.app_id = app_id

    def get_signed_url(
        self,
        content_id: str,
        title: str,
        collection_name: Optional[str] = None
    ) -> ContentUploadResponse:
        """
        Get AWS S3 signed URL for direct file upload.

        Args:
            content_id: Unique identifier for the content (unique within collection)
            title: Display title for the document
            collection_name: Target collection (uses default if not specified)

        Returns:
            ContentUploadResponse: Contains signed_url and s3_key

        Raises:
            requests.HTTPError: If API request fails
        """
        url = f"{self.base_url}/v1/ai/content/url"

        headers = {
            **self.auth.get_auth_header(),
            "Content-Type": "application/json"
        }

        payload = {
            "app_id": self.app_id,
            "id": content_id,
            "title": title
        }

        if collection_name:
            payload["collection_name"] = collection_name

        logger.debug(f"Requesting signed URL for content: {content_id}")

        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()

        data = response.json()

        return ContentUploadResponse(
            signed_url=data.get("signed_url", ""),
            s3_key=data.get("s3_key", ""))

    def upload_file(self, signed_url: str, file_path: str) -> bool:
        """
        Upload file directly to AWS S3 using signed URL.

        Args:
            signed_url: Pre-signed S3 URL from get_signed_url()
            file_path: Local path to file for upload

        Returns:
            bool: True if upload successful

        Raises:
            requests.HTTPError: If upload fails
            FileNotFoundError: If local file does not exist
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        logger.debug(f"Uploading file to S3: {file_path}")

        with open(file_path, 'rb') as f:
            response = requests.put(signed_url, data=f)
            response.raise_for_status()

        logger.info(f"Successfully uploaded file: {file_path.name}")

        return True

    def list_files(
        self,
        prefix: str = "",
        collection_name: Optional[str] = None
    ) -> List[str]:
        """
        List files in S3 bucket for the application.

        Args:
            prefix: Optional folder path prefix to filter results
            collection_name: Filter by collection name

        Returns:
            List[str]: List of file paths (S3 keys)

        Raises:
            requests.HTTPError: If API request fails
        """
        url = f"{self.base_url}/v1/ai/content/apps/{self.app_id}/files"

        headers = self.auth.get_auth_header()

        params = {}
        if prefix:
            params["prefix"] = prefix
        if collection_name:
            params["collection_name"] = collection_name

        logger.debug(f"Listing files with prefix: {prefix}")

        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()

        return response.json()

    def delete_files(
        self,
        file_paths: List[str],
        collection_name: Optional[str] = None
    ) -> bool:
        """
        Delete one or more files from S3.

        Args:
            file_paths: List of S3 object keys to delete
            collection_name: Collection context for deletion

        Returns:
            bool: True if deletion request accepted

        Raises:
            requests.HTTPError: If API request fails
        """
        url = f"{self.base_url}/v1/ai/content/apps/{self.app_id}/delete/files"

        headers = {
            **self.auth.get_auth_header(),
            "Content-Type": "application/json"
        }

        payload = {"file_paths": file_paths}

        if collection_name:
            params = {"collection_name": collection_name}
        else:
            params = None

        logger.debug(f"Deleting files: {file_paths}")

        response = requests.post(url, headers=headers, json=payload, params=params)
        response.raise_for_status()

        logger.info(f"Successfully requested deletion of {len(file_paths)} files")

        return True

    def ingest(
        self,
        file_name: str,
        collection_name: Optional[str] = None,
        user_email: Optional[str] = None
    ) -> bool:
        """
        Start document ingestion for indexing in vector database.

        This process chunks, indexes and stores document embeddings for RAG.
        An email notification is sent when ingestion completes.

        Args:
            file_name: Name of file in S3 to process
            collection_name: Target collection (uses default if not specified)
            user_email: Email for completion notification

        Returns:
            bool: True if ingestion request accepted

        Raises:
            requests.HTTPError: If API request fails
        """
        url = f"{self.base_url}/v1/ai-ingestion/process-documents"

        headers = {
            **self.auth.get_auth_header(),
            "Content-Type": "application/json"
        }

        payload = {
            "appId": self.app_id,
            "file_name": file_name
        }

        if collection_name:
            payload["collection_name"] = collection_name
        if user_email:
            payload["user_email"] = user_email

        logger.debug(f"Starting ingestion for file: {file_name}")

        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()

        logger.info(f"Ingestion started for file: {file_name}")

        return True

    def get_widget_config(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Fetch the widget configuration for this app.

        POST /v1/ai/content/widget/config/{app_id}

        Args:
            metadata: Widget initialisation metadata. Must contain a 'context'
                key — the API requires it (WidgetInitMetadata.context).

        Returns:
            Dict[str, Any]: Widget configuration.

        Raises:
            requests.HTTPError: If API request fails
        """
        url = f"{self.base_url}/v1/ai/content/widget/config/{self.app_id}"

        headers = {
            **self.auth.get_auth_header(),
            "Content-Type": "application/json"
        }

        logger.debug(f"Fetching widget config for app: {self.app_id}")

        response = requests.post(url, headers=headers, json={"metadata": metadata})
        response.raise_for_status()

        return response.json()
