"""
Elysia Community API SDK

A Python SDK for the Elysia Community API - complete AI solutions through a single API.

Example:
    from elysia_community_api import ElysiaClient

    client = ElysiaClient()
    response = client.chat.complete(query="Hello, how are you?")
    print(response.answer)
"""

__version__ = "0.1.0"

from .client import ElysiaClient
from .auth import CognitoAuth
from .chat import ChatService
from .content import ContentService
from .utilities import UtilitiesService
from .models import (
    ChatRequest,
    ChatResponse,
    ChatHistoryResponse,
    ChatHistoryMessage,
    ContentUploadRequest,
    ContentUploadResponse,
    SupportedLanguage,
    ModelProvider,
    SupportedModel,
)

__all__ = [
    "ElysiaClient",
    "CognitoAuth",
    "ChatService",
    "ContentService",
    "UtilitiesService",
    "ChatRequest",
    "ChatResponse",
    "ChatHistoryResponse",
    "ChatHistoryMessage",
    "ContentUploadRequest",
    "ContentUploadResponse",
    "SupportedLanguage",
    "ModelProvider",
    "SupportedModel",
]
