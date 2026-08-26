import pytest
from unittest.mock import Mock, patch
from elysia_community_api.utilities import UtilitiesService


def test_utilities_service_initialization():
    auth = Mock()
    service = UtilitiesService(
        auth=auth,
        base_url="https://api.stage.ai.informa.com"
    )
    assert service.base_url == "https://api.stage.ai.informa.com"


@patch('elysia_community_api.utilities.requests.post')
def test_encrypt_filter_success(mock_post):
    mock_response = Mock()
    mock_response.json.return_value = {
        "encrypted_filter": "encrypted-string-here=="
    }
    mock_response.raise_for_status = Mock()
    mock_post.return_value = mock_response

    auth = Mock()
    auth.get_auth_header.return_value = {"Authorization": "Bearer token"}

    service = UtilitiesService(auth=auth, base_url="https://api.stage.ai.informa.com")

    filter_data = {
        "title": "document.pdf",
        "category": "documents",
        "author": "john.doe"
    }

    result = service.encrypt_filter(filter_data)

    assert result == "encrypted-string-here=="


@patch('elysia_community_api.utilities.requests.post')
def test_encrypt_filter_with_metadata(mock_post):
    mock_response = Mock()
    mock_response.json.return_value = {
        "encrypted_filter": "encrypted-metadata=="
    }
    mock_response.raise_for_status = Mock()
    mock_post.return_value = mock_response

    auth = Mock()
    auth.get_auth_header.return_value = {"Authorization": "Bearer token"}

    service = UtilitiesService(auth=auth, base_url="https://api.stage.ai.informa.com")

    filter_data = {
        "tags": ["important", "urgent"],
        "regions": ["US", "EU"]
    }

    result = service.encrypt_filter(filter_data)

    assert result == "encrypted-metadata=="

    # Verify payload was sent correctly
    call_args = mock_post.call_args
    payload = call_args[1]["json"]
    assert payload["tags"] == ["important", "urgent"]
