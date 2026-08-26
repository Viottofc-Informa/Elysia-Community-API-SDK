from elysia_community_api.models import (
    ChatRequest,
    ChatResponse,
    ContentUploadRequest,
    SupportedLanguage,
    ModelProvider,
    SupportedModel,
)


def test_supported_language_values():
    assert SupportedLanguage.ENGLISH_UK == "English (UK)"
    assert SupportedLanguage.ENGLISH_US == "English (US)"
    assert SupportedLanguage.PORTUGUESE == "Portuguese"


def test_model_provider_values():
    assert ModelProvider.AZURE == "azure"
    assert ModelProvider.AWS == "aws"


def test_supported_model_values():
    assert SupportedModel.GPT_4O == "gpt-4o"
    assert SupportedModel.GPT_5 == "gpt-5"


def test_chat_request_creation():
    request = ChatRequest(app_id="test-123", query="Hello")
    assert request.app_id == "test-123"
    assert request.query == "Hello"
    assert request.response_language == SupportedLanguage.ENGLISH_US


def test_content_upload_request_creation():
    request = ContentUploadRequest(
        app_id="test-123",
        id="doc-456",
        title="Test Document"
    )
    assert request.app_id == "test-123"
    assert request.id == "doc-456"
    assert request.title == "Test Document"
