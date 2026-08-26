import pytest
from unittest.mock import Mock, patch
from elysia_community_api.content import ContentService


def test_content_service_initialization():
    auth = Mock()
    service = ContentService(
        auth=auth,
        base_url="https://api.stage.ai.informa.com",
        app_id="test-app"
    )
    assert service.app_id == "test-app"


@patch('elysia_community_api.content.requests.post')
def test_get_signed_url_success(mock_post):
    mock_response = Mock()
    mock_response.json.return_value = {
        "signed_url": "https://s3.amazonaws.com/signed-url-here",
        "s3_key": "uploads/test-app/document.pdf"
    }
    mock_response.raise_for_status = Mock()
    mock_post.return_value = mock_response

    auth = Mock()
    auth.get_auth_header.return_value = {"Authorization": "Bearer token"}

    service = ContentService(auth=auth, base_url="https://api.stage.ai.informa.com", app_id="test-app")

    result = service.get_signed_url(
        content_id="doc-123",
        title="Test Document",
        collection_name="my-collection"
    )

    assert result.signed_url == "https://s3.amazonaws.com/signed-url-here"
    assert result.s3_key == "uploads/test-app/document.pdf"


@patch('elysia_community_api.content.Path.exists')
@patch('elysia_community_api.content.open')
@patch('elysia_community_api.content.requests.put')
def test_upload_file_success(mock_put, mock_open, mock_exists):
    mock_exists.return_value = True
    mock_file = Mock()
    mock_file.read.return_value = b'file content'
    mock_open.return_value.__enter__ = Mock(return_value=mock_file)
    mock_open.return_value.__exit__ = Mock(return_value=False)

    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.raise_for_status = Mock()
    mock_put.return_value = mock_response

    auth = Mock()
    service = ContentService(auth=auth, base_url="https://api.stage.ai.informa.com", app_id="test-app")

    result = service.upload_file(
        signed_url="https://s3.amazonaws.com/upload-here",
        file_path="tests/fixtures/sample.pdf"
    )

    assert result is True


@patch('elysia_community_api.content.requests.get')
def test_list_files_success(mock_get):
    mock_response = Mock()
    mock_response.json.return_value = ["doc1.pdf", "doc2.pdf"]
    mock_response.raise_for_status = Mock()
    mock_get.return_value = mock_response

    auth = Mock()
    auth.get_auth_header.return_value = {"Authorization": "Bearer token"}

    service = ContentService(auth=auth, base_url="https://api.stage.ai.informa.com", app_id="test-app")

    files = service.list_files(prefix="documents/", collection_name="my-collection")

    assert files == ["doc1.pdf", "doc2.pdf"]


@patch('elysia_community_api.content.requests.post')
def test_delete_files_success(mock_post):
    mock_response = Mock()
    mock_response.json.return_value = {"message": "Files deleted"}
    mock_response.raise_for_status = Mock()
    mock_post.return_value = mock_response

    auth = Mock()
    auth.get_auth_header.return_value = {"Authorization": "Bearer token"}

    service = ContentService(auth=auth, base_url="https://api.stage.ai.informa.com", app_id="test-app")

    result = service.delete_files(
        file_paths=["doc1.pdf", "doc2.pdf"],
        collection_name="my-collection"
    )

    assert result is True


@patch('elysia_community_api.content.requests.post')
def test_ingest_success(mock_post):
    mock_response = Mock()
    mock_response.json.return_value = {"status": "processing"}
    mock_response.raise_for_status = Mock()
    mock_post.return_value = mock_response

    auth = Mock()
    auth.get_auth_header.return_value = {"Authorization": "Bearer token"}

    service = ContentService(auth=auth, base_url="https://api.stage.ai.informa.com", app_id="test-app")

    result = service.ingest(
        file_name="document.pdf",
        collection_name="my-collection"
    )

    assert result is True
