"""
Data models and enums for Elysia Community API.
"""
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum


class SupportedLanguage(str, Enum):
    """Supported response languages."""
    ENGLISH_UK = "English (UK)"
    ENGLISH_US = "English (US)"
    PORTUGUESE = "Portuguese"
    GERMAN = "German"
    FRENCH = "French"
    SPANISH = "Spanish"
    TURKISH = "Turkish"
    DUTCH = "Dutch"
    SIMPLIFIED_CHINESE = "Simplified Chinese"
    JAPANESE = "Japanese"
    ARABIC = "Arabic"


class ModelProvider(str, Enum):
    """Available model providers."""
    AZURE = "azure"
    AWS = "aws"


class SupportedModel(str, Enum):
    """
    Supported AI models.

    Mirrors `NameOfModel` in the official spec (v2.0.0).
    See architecture/spec.md and tests/fixtures/elysia_openapi.json.

    Note: GPT_4O is listed in the API's own enum but rejected at runtime with
    a 422 'model name is not a valid value'. It is kept here because the spec
    is the source of truth; do not use it as a default.
    """
    GPT_4O = "gpt-4o"
    GPT_5_4 = "gpt-5.4"
    GPT_5_4_MINI = "gpt-5.4-mini"
    CLAUDE_SONNET_4_6_US = "us.anthropic.claude-sonnet-4-6"
    CLAUDE_SONNET_4_6_EU = "eu.anthropic.claude-sonnet-4-6"
    CLAUDE_SONNET_5_US = "us.anthropic.claude-sonnet-5"
    CLAUDE_SONNET_5_EU = "eu.anthropic.claude-sonnet-5"
    DEEPSEEK_V4_PRO = "DeepSeek-V4-Pro"


class OutputType(str, Enum):
    """Response format returned by the chat completion endpoint."""
    MARKDOWN = "markdown"
    HTML = "html"


@dataclass
class ChatRequest:
    """Request model for chat completion."""
    app_id: str
    query: str
    response_language: SupportedLanguage = field(default=SupportedLanguage.ENGLISH_US)
    tokens: int = field(default=40960)
    model: ModelProvider = field(default=ModelProvider.AWS)
    name_of_model: SupportedModel = field(default=SupportedModel.CLAUDE_SONNET_5_EU)
    chat_session: Optional[str] = field(default=None)
    collection_name: str = field(default="content_vectorstore")
    sources: Optional[List[str]] = field(default=None)
    output_type: OutputType = field(default=OutputType.MARKDOWN)
    metadata: Optional[Dict[str, Any]] = field(default=None)


@dataclass
class ChatResponse:
    """Response model for chat completion."""
    answer: str
    session_id: Optional[str] = None


@dataclass
class ContentUploadRequest:
    """Request model for getting signed URL."""
    app_id: str
    id: str
    title: str
    collection_name: Optional[str] = field(default=None)


@dataclass
class ContentUploadResponse:
    """Response model for signed URL."""
    signed_url: str
    s3_key: str


@dataclass
class ChatHistoryMessage:
    """Individual message in chat history."""
    role: str
    content: str
    timestamp: Optional[str] = None


@dataclass
class ChatHistoryResponse:
    """Response model for chat history."""
    data: List[ChatHistoryMessage]
    message: str
    status: str
