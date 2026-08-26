#!/usr/bin/env python3
"""
Manual Test Script for Elysia Community API SDK

Run this script to manually test the SDK with your credentials.
"""
import os
import sys
from dotenv import load_dotenv

# Load credentials from secure file (relative to script location)
script_dir = os.path.dirname(os.path.abspath(__file__))
credentials_path = os.path.join(script_dir, 'credentials.env')

if os.path.exists(credentials_path):
    load_dotenv(credentials_path)
    print(f"✓ Loaded credentials from {credentials_path}")
else:
    print(f"✗ credentials.env not found at {credentials_path}!")
    print("  Create credentials.env in the same folder as this script")
    sys.exit(1)

from elysia_community_api import ElysiaClient, SupportedLanguage, SupportedModel

def test_1_authentication():
    """Test authentication with Cognito"""
    print("\n" + "="*60)
    print("TEST 1: Authentication")
    print("="*60)

    try:
        client = ElysiaClient()
        token = client.get_token()
        print(f"✓ Authentication successful!")
        print(f"  Token: {token[:50]}...")
        return client
    except Exception as e:
        print(f"✗ Authentication failed:")
        print(f"  Error: {e}")
        return None

def test_2_chat_basic(client):
    """Test basic chat completion"""
    print("\n" + "="*60)
    print("TEST 2: Basic Chat Completion")
    print("="*60)

    query = input("Enter your question (or press Enter for default): ").strip()
    if not query:
        query = "What is the capital of France?"

    print(f"\nQuery: {query}")
    print("Sending request...")

    try:
        response = client.chat.complete(
            query=query,
            response_language=SupportedLanguage.ENGLISH_US
        )
        print(f"\n✓ Response received!")
        print(f"  Answer: {response.answer}")
        if response.session_id:
            print(f"  Session ID: {response.session_id}")
    except Exception as e:
        print(f"✗ Failed: {e}")

def test_3_chat_with_model(client):
    """Test chat with specific model"""
    print("\n" + "="*60)
    print("TEST 3: Chat with Model Selection")
    print("="*60)

    print("\nAvailable models:")
    print("  1. GPT-4o (Azure)")
    print("  2. GPT-5 (Azure)")
    print("  3. Claude Sonnet 4 (AWS)")

    choice = input("\nSelect model (1-3, or Enter for GPT-4o): ").strip() or "1"

    models = {
        "1": SupportedModel.GPT_4O,
        "2": SupportedModel.GPT_5,
        "3": SupportedModel.CLAUDE_SONNET_4_US
    }

    model = models.get(choice, SupportedModel.GPT_4O)

    query = input("\nEnter your question: ").strip() or "What is machine learning?"

    print(f"\nUsing model: {model.value}")
    print(f"Query: {query}")
    print("Sending request...")

    try:
        response = client.chat.complete(
            query=query,
            name_of_model=model,
            response_language=SupportedLanguage.ENGLISH_US
        )
        print(f"\n✓ Response received!")
        print(f"  Answer: {response.answer}")
    except Exception as e:
        print(f"✗ Failed: {e}")

def test_4_encrypt_filter(client):
    """Test encrypt filter utility"""
    print("\n" + "="*60)
    print("TEST 4: Encrypt Filter")
    print("="*60)

    filter_data = {
        "category": "Test",
        "tags": ["integration", "manual_test"]
    }

    print(f"\nFilter data: {filter_data}")
    print("Encrypting...")

    try:
        encrypted = client.utilities.encrypt_filter(filter_data)
        print(f"✓ Encrypted successfully!")
        print(f"  Result: {encrypted[:50]}...")
    except Exception as e:
        print(f"✗ Failed: {e}")

def test_5_signed_url(client):
    """Test getting signed URL for upload"""
    print("\n" + "="*60)
    print("TEST 5: Signed URL for Upload")
    print("="*60)

    content_id = input("Enter content ID (or Enter for 'manual-test-001'): ").strip() or "manual-test-001"
    title = input("Enter document title (or Enter for 'Manual Test Document'): ").strip() or "Manual Test Document"

    print(f"\nRequesting signed URL...")
    print(f"  Content ID: {content_id}")
    print(f"  Title: {title}")

    try:
        upload_info = client.content.get_signed_url(
            content_id=content_id,
            title=title,
            collection_name="content_vectorstore"
        )
        print(f"\n✓ Signed URL obtained!")
        print(f"  URL: {upload_info.signed_url[:50]}...")
        print(f"  S3 Key: {upload_info.s3_key}")
    except Exception as e:
        print(f"✗ Failed: {e}")

def test_6_list_files(client):
    """Test listing files"""
    print("\n" + "="*60)
    print("TEST 6: List Files")
    print("="*60)

    print("\nFetching file list...")

    try:
        files = client.content.list_files(
            collection_name="content_vectorstore",
            prefix=""
        )
        print(f"✓ Files retrieved!")
        print(f"  Total files: {len(files)}")
        if files:
            print("\n  First 5 files:")
            for f in files[:5]:
                print(f"    - {f}")
    except Exception as e:
        print(f"✗ Failed: {e}")

def main_menu():
    """Display main menu"""
    print("\n" + "="*60)
    print("ELYSIA COMMUNITY API - MANUAL TEST SUITE")
    print("="*60)

    # Initialize client first
    client = test_1_authentication()

    if not client:
        print("\n❌ Cannot proceed without authentication")
        return

    while True:
        print("\n" + "-"*60)
        print("Available Tests:")
        print("  1. Basic Chat Completion")
        print("  2. Chat with Model Selection")
        print("  3. Encrypt Filter")
        print("  4. Get Signed URL")
        print("  5. List Files")
        print("  0. Exit")
        print("-"*60)

        choice = input("\nSelect a test (0-5): ").strip()

        tests = {
            "1": test_2_chat_basic,
            "2": test_3_chat_with_model,
            "3": test_4_encrypt_filter,
            "4": test_5_signed_url,
            "5": test_6_list_files,
        }

        if choice == "0":
            print("\nGoodbye!")
            break
        elif choice in tests:
            tests[choice](client)
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n\nExiting...")
        sys.exit(0)
