"""
Elysia Community API SDK

A Python SDK for the Elysia Community API - complete AI solutions through a single API.

Example:
    from elysia_community_api import ElysiaClient

    client = ElysiaClient()
    response = client.chat.complete(query="Hello, how are you?")
    print(response.answer)
"""

__version__ = "0.2.0"

from .client import ElysiaClient
from .auth import CognitoAuth
from .chat import ChatService
from .content import ContentService
from .utilities import UtilitiesService
from .admin_brands import AdminBrandsService
from .admin_widget import AdminWidgetService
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
    OutputType,
)

__all__ = [
    "ElysiaClient",
    "CognitoAuth",
    "ChatService",
    "ContentService",
    "UtilitiesService",
    "AdminBrandsService",
    "AdminWidgetService",
    "ChatRequest",
    "ChatResponse",
    "ChatHistoryResponse",
    "ChatHistoryMessage",
    "ContentUploadRequest",
    "ContentUploadResponse",
    "SupportedLanguage",
    "ModelProvider",
    "SupportedModel",
    "OutputType",
]
