"""Unit tests for the chat operations added in v0.2.0."""
from unittest.mock import Mock, patch

import pytest

from elysia_community_api.chat import ChatService
from elysia_community_api.content import ContentService

BASE = "https://api.stage.ai.informa.com"

SSE_BODY = (
    "event: final_response\n"
    'data: {"answer": "Paris", "session_id": "abc"}\n'
)

ERROR_SSE_BODY = (
    "event: error\n"
    'data: {"message": "Sorry Elysia encountered an internal error."}\n'
)


@pytest.fixture
def chat_service():
    auth = Mock()
    auth.get_auth_header.return_value = {"Authorization": "Bearer token"}
    return ChatService(auth=auth, base_url=BASE, app_id="test-app")


# -- get_history -----------------------------------------------------------


@patch("elysia_community_api.chat.requests.get")
def test_get_history_without_created_by_sends_no_params(mock_get, chat_service):
    response = Mock()
    response.json.return_value = {"data": [], "message": "ok", "status": "200"}
    response.raise_for_status = Mock()
    mock_get.return_value = response

    chat_service.get_history(session_id="sess-1")

    _, kwargs = mock_get.call_args
    assert kwargs["params"] is None


@patch("elysia_community_api.chat.requests.get")
def test_get_history_with_created_by_sends_param(mock_get, chat_service):
    response = Mock()
    response.json.return_value = {"data": [], "message": "ok", "status": "200"}
    response.raise_for_status = Mock()
    mock_get.return_value = response

    chat_service.get_history(session_id="sess-1", created_by="user-1")

    _, kwargs = mock_get.call_args
    assert kwargs["params"] == {"created_by": "user-1"}


@patch("elysia_community_api.chat.requests.get")
def test_get_history_parses_messages(mock_get, chat_service):
    response = Mock()
    response.json.return_value = {
        "data": [{"role": "user", "content": "Hi", "timestamp": "2026-01-01"}],
        "message": "Success",
        "status": "200",
    }
    response.raise_for_status = Mock()
    mock_get.return_value = response

    result = chat_service.get_history(session_id="sess-1")

    assert len(result.data) == 1
    assert result.data[0].role == "user"
    assert result.data[0].content == "Hi"
    assert result.message == "Success"


# -- get_conversation_brand ------------------------------------------------


@patch("elysia_community_api.chat.requests.get")
def test_get_conversation_brand_url(mock_get, chat_service):
    response = Mock()
    response.json.return_value = {"data": [], "message": "ok", "status": "200"}
    response.raise_for_status = Mock()
    mock_get.return_value = response

    chat_service.get_conversation_brand(user_id="user-1", session_id="sess-1")

    args, _ = mock_get.call_args
    assert args[0] == f"{BASE}/v1/ai/chat/users/user-1/conversations/sess-1/brand"


# -- stream_inference ------------------------------------------------------


@patch("elysia_community_api.chat.requests.post")
def test_stream_inference_sends_only_appid_and_query(mock_post, chat_service):
    response = Mock()
    response.text = SSE_BODY
    response.raise_for_status = Mock()
    mock_post.return_value = response

    chat_service.stream_inference(query="Hello")

    args, kwargs = mock_post.call_args
    assert args[0] == f"{BASE}/v1/ai/chat/stream/inference"
    assert kwargs["json"] == {"appId": "test-app", "query": "Hello"}


@patch("elysia_community_api.chat.requests.post")
def test_stream_inference_raises_on_error_event(mock_post, chat_service):
    response = Mock()
    response.text = ERROR_SSE_BODY
    response.raise_for_status = Mock()
    mock_post.return_value = response

    with pytest.raises(RuntimeError, match="error event"):
        chat_service.stream_inference(query="Hello")


@patch("elysia_community_api.chat.requests.post")
def test_complete_surfaces_the_error_message_from_an_error_frame(mock_post, chat_service):
    """
    An error frame is the actual reason a request failed. Reporting only
    "final_response not found" hides it.
    """
    response = Mock()
    response.text = ERROR_SSE_BODY
    response.raise_for_status = Mock()
    mock_post.return_value = response

    with pytest.raises(RuntimeError, match="internal error"):
        chat_service.complete(query="Hello")


# -- content.get_widget_config --------------------------------------------


@patch("elysia_community_api.content.requests.post")
def test_get_widget_config_wraps_metadata(mock_post):
    response = Mock()
    response.json.return_value = {"theme": "light"}
    response.raise_for_status = Mock()
    mock_post.return_value = response

    auth = Mock()
    auth.get_auth_header.return_value = {"Authorization": "Bearer token"}
    service = ContentService(auth=auth, base_url=BASE, app_id="test-app")

    result = service.get_widget_config({"context": {"page": "home"}})

    args, kwargs = mock_post.call_args
    assert args[0] == f"{BASE}/v1/ai/content/widget/config/test-app"
    assert kwargs["json"] == {"metadata": {"context": {"page": "home"}}}
    assert result == {"theme": "light"}
