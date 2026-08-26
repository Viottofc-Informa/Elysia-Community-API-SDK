import pytest
from unittest.mock import Mock, patch, MagicMock
from elysia_community_api.chat import ChatService
from elysia_community_api.models import SupportedModel, ModelProvider, SupportedLanguage


def test_chat_service_initialization():
    auth = Mock()
    service = ChatService(
        auth=auth,
        base_url="https://api.stage.ai.informa.com",
        app_id="test-app"
    )
    assert service.base_url == "https://api.stage.ai.informa.com"
    assert service.app_id == "test-app"


@patch('elysia_community_api.chat.requests.post')
def test_complete_success(mock_post):
    mock_response = Mock()
    mock_response.text = """event: token\ndata: {"content": "Hello"}\n\nevent: token\ndata: {"content": " World"}\n\nevent: final_response\ndata: {"answer": "Hello World", "sources": []}\n"""
    mock_response.raise_for_status = Mock()
    mock_post.return_value = mock_response

    auth = Mock()
    auth.get_auth_header.return_value = {"Authorization": "Bearer token"}

    service = ChatService(auth=auth, base_url="https://api.stage.ai.informa.com", app_id="test-app")

    response = service.complete(query="Test query")

    assert response.answer == "Hello World"
    mock_post.assert_called_once()


@patch('elysia_community_api.chat.requests.post')
def test_complete_with_custom_model(mock_post):
    mock_response = Mock()
    mock_response.text = """event: final_response\ndata: {"answer": "Response"}\n"""
    mock_response.raise_for_status = Mock()
    mock_post.return_value = mock_response

    auth = Mock()
    auth.get_auth_header.return_value = {"Authorization": "Bearer token"}

    service = ChatService(auth=auth, base_url="https://api.stage.ai.informa.com", app_id="test-app")

    service.complete(
        query="Test",
        model=ModelProvider.AZURE,
        name_of_model=SupportedModel.GPT_4O,
        response_language=SupportedLanguage.ENGLISH_UK
    )

    call_args = mock_post.call_args
    payload = call_args[1]["json"]
    assert payload["model"] == "azure"
    assert payload["name_of_model"] == "gpt-4o"
    assert payload["response_language"] == "English (UK)"


@patch('elysia_community_api.chat.requests.get')
def test_get_history_success(mock_get):
    mock_response = Mock()
    mock_response.json.return_value = {
        "data": [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi there!"}
        ],
        "message": "Success",
        "status": "200"
    }
    mock_response.raise_for_status = Mock()
    mock_get.return_value = mock_response

    auth = Mock()
    auth.get_auth_header.return_value = {"Authorization": "Bearer token"}

    service = ChatService(auth=auth, base_url="https://api.stage.ai.informa.com", app_id="test-app")

    history = service.get_history(session_id="test-session-123")

    assert len(history.data) == 2
    assert history.data[0].role == "user"
    assert history.data[0].content == "Hello"


@patch('elysia_community_api.chat.requests.post')
def test_complete_with_sources(mock_post):
    mock_response = Mock()
    mock_response.text = """event: final_response\ndata: {"answer": "Found in document", "sources": ["doc1.pdf"]}\n"""
    mock_response.raise_for_status = Mock()
    mock_post.return_value = mock_response

    auth = Mock()
    auth.get_auth_header.return_value = {"Authorization": "Bearer token"}

    service = ChatService(auth=auth, base_url="https://api.stage.ai.informa.com", app_id="test-app")

    response = service.complete(
        query="Find info",
        sources=["document.pdf"],
        collection_name="my-collection"
    )

    assert response.answer == "Found in document"
