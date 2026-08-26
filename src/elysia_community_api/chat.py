"""
Chat service module for Elysia Community API.
"""
import json
import logging
from typing import Optional, List, Dict, Any

import requests

from .auth import CognitoAuth
from .models import (
    ChatResponse,
    ChatHistoryResponse,
    ChatHistoryMessage,
    SupportedLanguage,
    ModelProvider,
    SupportedModel,
)

logger = logging.getLogger(__name__)


class ChatService:
    """
    Service for chat completion and history operations.

    Provides methods for sending chat queries and retrieving chat history.
    Supports streaming responses via Server-Sent Events (SSE).

    Example:
        chat = ChatService(auth=auth, base_url="https://api.stage.ai.informa.com", app_id="my-app")
        response = chat.complete(query="Hello")
        history = chat.get_history(session_id="uuid")
    """

    def __init__(self, auth: CognitoAuth, base_url: str, app_id: str):
        """
        Initialize chat service.

        Args:
            auth: Cognito authentication instance
            base_url: API base URL
            app_id: Application ID
        """
        self.auth = auth
        self.base_url = base_url.rstrip('/')
        self.app_id = app_id

    def complete(
        self,
        query: str,
        model: ModelProvider = ModelProvider.AZURE,
        name_of_model: SupportedModel = SupportedModel.GPT_4O,
        response_language: SupportedLanguage = SupportedLanguage.ENGLISH_US,
        tokens: int = 41974,
        chat_session: Optional[str] = None,
        collection_name: str = "content_vectorstore",
        sources: Optional[List[str]] = None,
        output_type: str = "markdown",
        metadata: Optional[Dict[str, Any]] = None
    ) -> ChatResponse:
        """
        Send a chat completion request and return the final response.

        This method handles Server-Sent Events (SSE) streaming and extracts
        the final_response event containing the complete answer.

        Args:
            query: User prompt/question
            model: Model provider (azure or aws)
            name_of_model: Specific model name
            response_language: Desired response language
            tokens: Maximum tokens to process
            chat_session: Session ID for conversation context (UUID format)
            collection_name: Collection name for RAG context
            sources: List of document sources to include as context
            output_type: Output format (markdown, html)
            metadata: Optional metadata for filtering

        Returns:
            ChatResponse: Contains the AI-generated answer

        Raises:
            requests.HTTPError: If API request fails
            RuntimeError: If final_response event not found in stream
        """
        url = f"{self.base_url}/v1/ai/chat/stream/completion"

        headers = {
            **self.auth.get_auth_header(),
            "Content-Type": "application/json"
        }

        payload = {
            "appId": self.app_id,
            "query": query,
            "model": model.value,
            "name_of_model": name_of_model.value,
            "response_language": response_language.value,
            "tokens": tokens,
            "collection_name": collection_name,
            "output_type": output_type
        }

        if chat_session:
            payload["chat_session"] = chat_session

        if sources:
            payload["sources"] = sources

        if metadata:
            payload["metadata"] = metadata

        logger.debug(f"Sending chat completion request: {url}")

        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()

        return self._parse_sse_response(response.text)

    def _parse_sse_response(self, text: str) -> ChatResponse:
        """
        Parse Server-Sent Events response to extract final answer.

        Args:
            text: Raw SSE response text

        Returns:
            ChatResponse: Parsed response with answer

        Raises:
            RuntimeError: If final_response event not found
        """
        lines = text.strip().split('\n')

        for i, line in enumerate(lines):
            if 'event: final_response' in line:
                if i + 1 < len(lines):
                    data_line = lines[i + 1]

                    if data_line.startswith('data: '):
                        json_content = data_line[6:]

                        try:
                            data = json.loads(json_content)
                            return ChatResponse(
                                answer=data.get('answer', ''),
                                session_id=data.get('session_id')
                            )
                        except json.JSONDecodeError:
                            continue

        raise RuntimeError(
            "Could not extract final answer from SSE response. "
            "The 'final_response' event was not found in the stream."
        )

    def get_history(self, session_id: str) -> ChatHistoryResponse:
        """
        Retrieve chat history for a specific session.

        Args:
            session_id: Session UUID

        Returns:
            ChatHistoryResponse: Complete chat history with messages

        Raises:
            requests.HTTPError: If API request fails
        """
        url = f"{self.base_url}/v1/ai/chat/session/{session_id}"

        headers = self.auth.get_auth_header()

        logger.debug(f"Fetching chat history for session: {session_id}")

        response = requests.get(url, headers=headers)
        response.raise_for_status()

        data = response.json()

        messages = [
            ChatHistoryMessage(
                role=msg.get("role", ""),
                content=msg.get("content", ""),
                timestamp=msg.get("timestamp")
            )
            for msg in data.get("data", [])
        ]

        return ChatHistoryResponse(
            data=messages,
            message=data.get("message", ""),
            status=data.get("status", "")
        )
