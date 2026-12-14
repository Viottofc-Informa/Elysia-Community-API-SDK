from elysia_community_api.models import (
    ChatRequest,
    ChatResponse,
    ContentUploadRequest,
    SupportedLanguage,
    ModelProvider,
    SupportedModel,
    OutputType,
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
    assert SupportedModel.GPT_5_4 == "gpt-5.4"
    assert SupportedModel.GPT_5_4_MINI == "gpt-5.4-mini"
    assert SupportedModel.CLAUDE_SONNET_5_EU == "eu.anthropic.claude-sonnet-5"
    assert SupportedModel.DEEPSEEK_V4_PRO == "DeepSeek-V4-Pro"


def test_output_type_values():
    assert OutputType.MARKDOWN == "markdown"
    assert OutputType.HTML == "html"


def test_chat_request_defaults_match_spec():
    """Defaults must match __CompletionRequest in the official spec v2.0.0."""
    request = ChatRequest(app_id="test-123", query="Hello")
    assert request.app_id == "test-123"
    assert request.query == "Hello"
    assert request.response_language == SupportedLanguage.ENGLISH_US
    assert request.tokens == 40960
    assert request.model == ModelProvider.AWS
    assert request.name_of_model == SupportedModel.CLAUDE_SONNET_5_EU
    assert request.output_type == OutputType.MARKDOWN


def test_content_upload_request_creation():
    request = ContentUploadRequest(
        app_id="test-123",
        id="doc-456",
        title="Test Document"
    )
    assert request.app_id == "test-123"
    assert request.id == "doc-456"
    assert request.title == "Test Document"
