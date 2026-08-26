import pytest
from unittest.mock import Mock, patch, MagicMock
from elysia_community_api.auth import CognitoAuth


def test_cognito_auth_initialization():
    auth = CognitoAuth(
        cognito_domain="https://idp.dev.ai.informa.com",
        client_id="test-client-id",
        client_secret="test-secret"
    )
    assert auth.cognito_domain == "https://idp.dev.ai.informa.com"
    assert auth.client_id == "test-client-id"
    assert auth._token is None


@patch('elysia_community_api.auth.requests.post')
def test_get_token_success(mock_post):
    mock_response = Mock()
    mock_response.json.return_value = {"access_token": "test-token-123"}
    mock_response.raise_for_status = Mock()
    mock_post.return_value = mock_response

    auth = CognitoAuth(
        cognito_domain="https://idp.dev.ai.informa.com",
        client_id="test-client-id",
        client_secret="test-secret"
    )

    token = auth.get_token()

    assert token == "test-token-123"
    assert auth._token == "test-token-123"
    mock_post.assert_called_once()


@patch('elysia_community_api.auth.requests.post')
def test_get_token_no_token_in_response(mock_post):
    mock_response = Mock()
    mock_response.json.return_value = {"error": "invalid_client"}
    mock_response.raise_for_status = Mock()
    mock_post.return_value = mock_response

    auth = CognitoAuth(
        cognito_domain="https://idp.dev.ai.informa.com",
        client_id="test-client-id",
        client_secret="test-secret"
    )

    with pytest.raises(RuntimeError, match="No access token"):
        auth.get_token()


@patch('elysia_community_api.auth.requests.post')
def test_get_auth_header(mock_post):
    mock_response = Mock()
    mock_response.json.return_value = {"access_token": "test-token-123"}
    mock_response.raise_for_status = Mock()
    mock_post.return_value = mock_response

    auth = CognitoAuth(
        cognito_domain="https://idp.dev.ai.informa.com",
        client_id="test-client-id",
        client_secret="test-secret"
    )

    header = auth.get_auth_header()

    assert header == {"Authorization": "Bearer test-token-123"}


def test_clear_token():
    auth = CognitoAuth(
        cognito_domain="https://idp.dev.ai.informa.com",
        client_id="test-client-id",
        client_secret="test-secret"
    )
    auth._token = "cached-token"

    auth.clear_token()

    assert auth._token is None


@patch.dict('os.environ', {
    'ELYSIA_COGNITO_DOMAIN': 'https://idp.test.com',
    'ELYSIA_CLIENT_ID': 'env-client-id',
    'ELYSIA_CLIENT_SECRET': 'env-secret'
}, clear=True)
def test_load_auth_from_env():
    from elysia_community_api.auth import load_auth_from_env

    auth = load_auth_from_env()

    assert auth.cognito_domain == "https://idp.test.com"
    assert auth.client_id == "env-client-id"
    assert auth.client_secret == "env-secret"


def test_load_auth_from_env_missing_vars():
    from elysia_community_api.auth import load_auth_from_env

    with pytest.raises(ValueError, match="Missing required"):
        load_auth_from_env()
