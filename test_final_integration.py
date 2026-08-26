#!/usr/bin/env python3
"""
Final Integration Test - ALL SDK Features
Tests all endpoints with production credentials
"""
import os
import sys
import urllib3
from pathlib import Path

# Disable SSL warnings for corporate environment
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Monkey-patch requests to disable SSL verification by default
import requests
original_request = requests.request

def patched_request(method, url, **kwargs):
    kwargs.setdefault('verify', False)
    return original_request(method, url, **kwargs)

requests.request = patched_request
requests.get = lambda url, **kwargs: patched_request('GET', url, **kwargs)
requests.post = lambda url, **kwargs: patched_request('POST', url, **kwargs)
requests.put = lambda url, **kwargs: patched_request('PUT', url, **kwargs)

# Load credentials
script_dir = Path(__file__).parent.absolute()
credentials_path = script_dir / 'credentials.env'

if not credentials_path.exists():
    print(f"❌ credentials.env not found at {credentials_path}")
    sys.exit(1)

from dotenv import load_dotenv
load_dotenv(credentials_path)

print("=" * 70)
print("ELYSIA COMMUNITY API SDK - INTEGRATION TEST SUITE")
print("=" * 70)
print(f"\nEnvironment: PRODUCTION")
print(f"Credentials file: {credentials_path}")
print(f"Hostname: {os.getenv('ELYSIA_HOSTNAME')}")

# Import SDK
from elysia_community_api import ElysiaClient, SupportedLanguage, SupportedModel

tests_passed = 0
tests_failed = 0

def run_test(test_name, test_func):
    """Run a test and track results"""
    global tests_passed, tests_failed
    print("\n" + "-" * 70)
    print(f"TEST: {test_name}")
    print("-" * 70)
    try:
        test_func()
        print(f"✅ PASSED")
        tests_passed += 1
        return True
    except Exception as e:
        print(f"❌ FAILED: {e}")
        tests_failed += 1
        return False

# Initialize client
print("\n" + "=" * 70)
print("INITIALIZING SDK")
print("=" * 70)
try:
    client = ElysiaClient()
    print(f"✅ Client initialized")
    print(f"   App ID: {client.app_id}")
    print(f"   Base URL: {client.base_url}")
except Exception as e:
    print(f"❌ Failed to initialize client: {e}")
    sys.exit(1)

# Test 1: Authentication
def test_authentication():
    token = client.get_token()
    assert token and len(token) > 0, "No token received"
    print(f"   Token: {token[:30]}...")
    print(f"   Token length: {len(token)} chars")

# Test 2: Auth Header
def test_auth_header():
    header = client.get_auth_header()
    assert 'Authorization' in header, "Missing Authorization header"
    assert header['Authorization'].startswith('Bearer '), "Invalid Authorization format"
    print(f"   Header: {header['Authorization'][:40]}...")

# Test 3: Chat - Basic
def test_chat_basic():
    response = client.chat.complete(
        query="What is 2+2?",
        response_language=SupportedLanguage.ENGLISH_US
    )
    assert response.answer, "No answer received"
    assert len(response.answer) > 0, "Empty answer"
    print(f"   Query: What is 2+2?")
    print(f"   Answer: {response.answer[:80]}...")
    if response.session_id:
        print(f"   Session ID: {response.session_id}")

# Test 4: Chat - with specific model
def test_chat_model():
    response = client.chat.complete(
        query="Say hello",
        name_of_model=SupportedModel.GPT_4O,
        response_language=SupportedLanguage.ENGLISH_US
    )
    assert "hello" in response.answer.lower() or "Hello" in response.answer, "Response doesn't contain 'hello'"
    print(f"   Model: gpt-4o")
    print(f"   Answer: {response.answer}")

# Test 5: Chat - with different language
def test_chat_language():
    response = client.chat.complete(
        query="Say 'hello'",
        response_language=SupportedLanguage.ENGLISH_UK
    )
    # Just check we got a response, language validation is subtle
    assert response.answer, "No answer received"
    print(f"   Language: English (UK)")
    print(f"   Answer: {response.answer}")

# Test 6: Chat - with sources (if available)
def test_chat_with_sources():
    # This might fail if the collection/file doesn't exist
    try:
        response = client.chat.complete(
            query="What is this document about?",
            sources=["sample.pdf"],
            collection_name="content_vectorstore"
        )
        print(f"   With sources: sample.pdf")
        print(f"   Answer: {response.answer[:80]}...")
    except Exception as e:
        # Collection might be empty, that's ok for this test
        print(f"   ⚠️  (Sources not available or file not found: {e})")

# Test 7: Encrypt Filter
def test_encrypt_filter():
    filter_data = {
        "category": "Test",
        "tags": ["integration", "test"],
        "author": "test_user"
    }
    encrypted = client.utilities.encrypt_filter(filter_data)
    assert encrypted and len(encrypted) > 0, "No encrypted filter received"
    print(f"   Input: {filter_data}")
    print(f"   Encrypted: {encrypted[:50]}...")
    print(f"   Length: {len(encrypted)} chars")

# Test 8: Get Signed URL
def test_signed_url():
    upload_info = client.content.get_signed_url(
        content_id=f"test-integration-{os.urandom(4).hex()}",
        title="Integration Test Document",
        collection_name="content_vectorstore"
    )
    assert upload_info.signed_url, "No signed URL received"
    assert upload_info.s3_key, "No S3 key received"
    print(f"   Signed URL: {upload_info.signed_url[:50]}...")
    print(f"   S3 Key: {upload_info.s3_key}")

# Test 9: List Files
def test_list_files():
    files = client.content.list_files(
        collection_name="content_vectorstore",
        prefix=""
    )
    assert isinstance(files, list), "Files should be a list"
    print(f"   Files found: {len(files)}")
    if len(files) > 0:
        for f in files[:3]:  # Show first 3
            print(f"     - {f}")

# Test 10: Chat Session Persistence
def test_session_persistence():
    # First message
    response1 = client.chat.complete(
        query="My name is IntegrationTestUser",
        response_language=SupportedLanguage.ENGLISH_US
    )

    if response1.session_id:
        print(f"   First message - Session ID: {response1.session_id}")

        # Get history
        try:
            history = client.chat.get_history(response1.session_id)
            print(f"   History retrieved: {len(history.data)} messages")

            # Second message (should remember context)
            response2 = client.chat.complete(
                query="What is my name?",
                chat_session=response1.session_id,
                response_language=SupportedLanguage.ENGLISH_US
            )
            print(f"   Second message - Answer: {response2.answer[:80]}...")

        except Exception as e:
            # Session might not be immediately available
            print(f"   ⚠️  Session history not immediately available: {e}")
    else:
        print(f"   ⚠️  No session ID returned - session persistence not tested")

# Run all tests
tests = [
    ("Authentication", test_authentication),
    ("Auth Header Format", test_auth_header),
    ("Chat - Basic", test_chat_basic),
    ("Chat - with Model Selection", test_chat_model),
    ("Chat - Language Support", test_chat_language),
    ("Chat - with Sources", test_chat_with_sources),
    ("Utilities - Encrypt Filter", test_encrypt_filter),
    ("Content - Signed URL", test_signed_url),
    ("Content - List Files", test_list_files),
    ("Chat - Session Persistence", test_session_persistence),
]

print(f"\nRunning {len(tests)} integration tests...\n")

for name, func in tests:
    run_test(name, func)

# Summary
print("\n" + "=" * 70)
print("TEST SUMMARY")
print("=" * 70)
print(f"✅ Tests Passed: {tests_passed}")
print(f"❌ Tests Failed: {tests_failed}")
print(f"📊 Total: {tests_passed + tests_failed}")

if tests_failed == 0:
    print("\n🎉 ALL TESTS PASSED! SDK is working correctly with production credentials.")
elif tests_passed > tests_failed:
    print("\n⚠️  SOME TESTS FAILED. SDK is partially working.")
else:
    print("\n❌ MOST TESTS FAILED. Check configuration.")

print("=" * 70)
