import pytest
from unittest.mock import Mock, patch, MagicMock
from elysia_community_api.client import ElysiaClient


@patch('elysia_community_api.client.load_dotenv')
def test_client_initialization_with_env(mock_load_dotenv, monkeypatch):
    monkeypatch.setenv("ELYSIA_HOSTNAME", "https://api.stage.ai.informa.com")
    monkeypatch.setenv("ELYSIA_COGNITO_DOMAIN", "https://idp.dev.ai.informa.com")
    monkeypatch.setenv("ELYSIA_APP_ID", "my-app")
    monkeypatch.setenv("ELYSIA_CLIENT_ID", "client-id")
    monkeypatch.setenv("ELYSIA_CLIENT_SECRET", "client-secret")

    client = ElysiaClient()

    assert client.app_id == "my-app"
    assert client.base_url == "https://api.stage.ai.informa.com"


def test_client_initialization_with_params():
    client = ElysiaClient(
        hostname="https://custom.api.com",
        app_id="custom-app",
        client_id="custom-id",
        client_secret="custom-secret",
        cognito_domain="https://idp.custom.com",
        load_env=False
    )

    assert client.app_id == "custom-app"
    assert client.base_url == "https://custom.api.com"


def test_client_services_accessible():
    client = ElysiaClient(
        hostname="https://api.stage.ai.informa.com",
        app_id="test-app",
        client_id="test-id",
        client_secret="test-secret",
        cognito_domain="https://idp.dev.ai.informa.com",
        load_env=False
    )

    # Verify services are accessible
    assert client.chat is not None
    assert client.content is not None
    assert client.utilities is not None


def test_client_auth_property():
    client = ElysiaClient(
        hostname="https://api.stage.ai.informa.com",
        app_id="test-app",
        client_id="test-id",
        client_secret="test-secret",
        cognito_domain="https://idp.dev.ai.informa.com",
        load_env=False
    )

    auth = client.auth
    assert auth is not None


@patch('elysia_community_api.client.CognitoAuth.get_token')
def test_client_token_access(mock_get_token):
    mock_get_token.return_value = "test-token-123"

    client = ElysiaClient(
        hostname="https://api.stage.ai.informa.com",
        app_id="test-app",
        client_id="test-id",
        client_secret="test-secret",
        cognito_domain="https://idp.dev.ai.informa.com",
        load_env=False
    )

    token = client.get_token()
    assert token == "test-token-123"


def test_client_missing_hostname():
    with pytest.raises(ValueError, match="ELYSIA_HOSTNAME"):
        ElysiaClient(
            hostname="",
            app_id="test-app",
            client_id="test-id",
            client_secret="test-secret",
            load_env=False
        )


def test_client_missing_app_id():
    with pytest.raises(ValueError, match="ELYSIA_APP_ID"):
        ElysiaClient(
            hostname="https://api.stage.ai.informa.com",
            app_id="",
            client_id="test-id",
            client_secret="test-secret",
            load_env=False
        )


def test_client_missing_auth_config():
    with pytest.raises(ValueError, match="authentication configuration"):
        ElysiaClient(
            hostname="https://api.stage.ai.informa.com",
            app_id="test-app",
            client_id="",
            client_secret="",
            cognito_domain="",
            load_env=False
        )
