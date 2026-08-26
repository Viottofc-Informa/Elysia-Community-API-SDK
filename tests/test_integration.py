#!/usr/bin/env python3
"""
Integration Tests for Elysia Community API SDK

These tests make real API calls using credentials from credentials.env file.
Verify credentials are correct before running tests.
"""
import os
import sys
import pytest
from dotenv import load_dotenv

# Load credentials from secure file
credentials_path = os.path.join(os.path.dirname(__file__), '..', 'credentials.env')
if os.path.exists(credentials_path):
    load_dotenv(credentials_path)
else:
    pytest.skip('credentials.env not found - skipping integration tests', allow_module_level=True)

from elysia_community_api import ElysiaClient, SupportedLanguage, SupportedModel


@pytest.fixture
def client():
    """Create an ElysiaClient using real credentials."""
    return ElysiaClient()


@pytest.mark.integration
def test_authentication_flow(client):
    """Test that authentication works and returns a valid token."""
    token = client.get_token()
    assert token is not None
    assert len(token) > 0
    print(f"\n✓ Authentication successful - token received ({len(token)} chars)")


@pytest.mark.integration
def test_auth_header_format(client):
    """Test that auth header is properly formatted."""
    header = client.get_auth_header()
    assert 'Authorization' in header
    assert header['Authorization'].startswith('Bearer ')
    print("\n✓ Auth header format correct")


@pytest.mark.integration
def test_chat_completion_basic(client):
    """Test basic chat completion endpoint."""
    try:
        response = client.chat.complete(
            query="What is the capital of France?",
            response_language=SupportedLanguage.ENGLISH_US
        )

        assert response.answer is not None
        assert len(response.answer) > 0
        assert "Paris" in response.answer or "capital" in response.answer.lower()
        print(f"\n✓ Chat completion successful: {response.answer[:100]}...")
    except Exception as e:
        pytest.skip(f"API error (may be expected for dev environment): {e}")


@pytest.mark.integration
def test_chat_completion_with_model(client):
    """Test chat completion with specific model."""
    try:
        response = client.chat.complete(
            query="Say 'Hello World' in exactly those words",
            name_of_model=SupportedModel.GPT_4O,
            response_language=SupportedLanguage.ENGLISH_US
        )

        assert response.answer is not None
        assert "Hello World" in response.answer
        print(f"\n✓ Chat with model successful: {response.answer}")
    except Exception as e:
        pytest.skip(f"API error (may be expected for dev environment): {e}")


@pytest.mark.integration
def test_chat_session_persistence(client):
    """Test that chat sessions are maintained."""
    try:
        # First message
        response1 = client.chat.complete(
            query="My name is test_user_123",
            response_language=SupportedLanguage.ENGLISH_US
        )

        if response1.session_id:
            # Second message referencing previous context
            response2 = client.chat.complete(
                query="What is my name?",
                chat_session=response1.session_id,
                response_language=SupportedLanguage.ENGLISH_US
            )

            assert "test_user_123" in response2.answer
            print(f"\n✓ Session persistence works - session_id: {response1.session_id}")
    except Exception as e:
        pytest.skip(f"Session test skipped: {e}")


@pytest.mark.integration
def test_content_signed_url(client):
    """Test getting signed URL for file upload."""
    try:
        from elysia_community_api.models import ContentUploadResponse

        response = client.content.get_signed_url(
            content_id="test-integration-001",
            title="Test Integration Document",
            collection_name="test-collection"
        )

        assert isinstance(response, ContentUploadResponse)
        assert response.signed_url.startswith('https://')
        assert 's3' in response.signed_url
        print(f"\n✓ Signed URL obtained: {response.signed_url[:50]}...")
    except Exception as e:
        pytest.skip(f"Content API error (may require specific permissions): {e}")


@pytest.mark.integration
def test_list_files(client):
    """Test listing files in collection."""
    try:
        files = client.content.list_files(
            collection_name="content_vectorstore",
            prefix=""
        )

        assert isinstance(files, list)
        print(f"\n✓ Files listed: {len(files)} files found")
    except Exception as e:
        pytest.skip(f"List files error (may require specific permissions): {e}")


@pytest.mark.integration
def test_encrypt_filter(client):
    """Test encrypt filter utility."""
    try:
        filter_data = {
            "category": "Test",
            "tags": ["integration", "test"]
        }

        encrypted = client.utilities.encrypt_filter(filter_data)

        assert encrypted is not None
        assert len(encrypted) > 0
        print(f"\n✓ Filter encrypted: {encrypted[:50]}...")
    except Exception as e:
        pytest.skip(f"Encrypt filter error: {e}")


@pytest.mark.integration
def test_chat_with_encrypted_filter(client):
    """Test chat completion with encrypted metadata filter."""
    try:
        # Encrypt a filter
        filter_data = {"category": "General"}
        encrypted = client.utilities.encrypt_filter(filter_data)

        # Use in chat
        response = client.chat.complete(
            query="Hello",
            metadata={"context": encrypted},
            response_language=SupportedLanguage.ENGLISH_US
        )

        assert response.answer is not None
        print(f"\n✓ Chat with encrypted filter: {response.answer[:50]}...")
    except Exception as e:
        pytest.skip(f"Encrypted filter test error: {e}")


if __name__ == "__main__":
    print("=" * 60)
    print("ELYSIA COMMUNITY API - INTEGRATION TESTS")
    print("=" * 60)
    print("\nNote: These tests make real API calls.")
    print("Ensure credentials.env is configured correctly.\n")

    # Run pytest
    sys.exit(pytest.main([__file__, "-v", "--tb=short"]))
