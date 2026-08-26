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
    """Supported AI models."""
    GPT_4O = "gpt-4o"
    GPT_5 = "gpt-5"
    GPT_5_MINI = "gpt-5-mini"
    CLAUDE_3_7_SONNET_US = "us.anthropic.claude-3-7-sonnet-20250219-v1:0"
    CLAUDE_3_7_SONNET_EU = "eu.anthropic.claude-3-7-sonnet-20250219-v1:0"
    CLAUDE_SONNET_4_US = "us.anthropic.claude-sonnet-4-20250514-v1:0"
    CLAUDE_SONNET_4_EU = "eu.anthropic.claude-sonnet-4-20250514-v1:0"
    CLAUDE_SONNET_4_5_US = "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
    CLAUDE_SONNET_4_5_EU = "eu.anthropic.claude-sonnet-4-5-20250929-v1:0"
    CLAUDE_SONNET_4_6_US = "us.anthropic.claude-sonnet-4-6"
    CLAUDE_SONNET_4_6_EU = "eu.anthropic.claude-sonnet-4-6"
    DEEPSEEK_V4_FLASH = "DeepSeek-V4-Flash"


@dataclass
class ChatRequest:
    """Request model for chat completion."""
    app_id: str
    query: str
    response_language: SupportedLanguage = field(default=SupportedLanguage.ENGLISH_US)
    tokens: int = field(default=41974)
    model: ModelProvider = field(default=ModelProvider.AZURE)
    name_of_model: SupportedModel = field(default=SupportedModel.GPT_4O)
    chat_session: Optional[str] = field(default=None)
    collection_name: str = field(default="content_vectorstore")
    sources: Optional[List[str]] = field(default=None)
    output_type: str = field(default="markdown")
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
