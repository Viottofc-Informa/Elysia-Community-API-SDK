#!/usr/bin/env python3
"""
Manual Test Script with Detailed Output
"""
import os
import sys
from dotenv import load_dotenv

# Load credentials
if os.path.exists('credentials.env'):
    load_dotenv('credentials.env')
    print("✓ Loaded credentials from credentials.env")
else:
    print("✗ credentials.env not found!")
    sys.exit(1)

# Show what credentials we have (masked)
print("\n" + "="*60)
print("CREDENTIALS CHECK")
print("="*60)
print(f"HOSTNAME: {os.getenv('ELYSIA_HOSTNAME')}")
print(f"COGNITO_DOMAIN: {os.getenv('ELYSIA_COGNITO_DOMAIN')}")
print(f"APP_ID: {os.getenv('ELYSIA_APP_ID')}")
print(f"CLIENT_ID: {os.getenv('ELYSIA_CLIENT_ID', '')[:15]}... (length: {len(os.getenv('ELYSIA_CLIENT_ID', ''))})")
print(f"CLIENT_SECRET: {os.getenv('ELYSIA_CLIENT_SECRET', '')[:20]}... (length: {len(os.getenv('ELYSIA_CLIENT_SECRET', ''))})")

input("\nPress Enter to test authentication...")

from elysia_community_api import ElysiaClient

print("\n" + "="*60)
print("AUTHENTICATION TEST")
print("="*60)

try:
    client = ElysiaClient()
    print("✓ Client initialized successfully")
    print(f"  App ID: {client.app_id}")
    print(f"  Base URL: {client.base_url}")

    print("\nRequesting token...")
    token = client.get_token()
    print(f"✓ Token obtained: {token[:30]}...")
    print(f"\n🎉 SUCCESS! Authentication working!")

    # If we got here, run a quick chat test
    print("\n" + "="*60)
    print("CHAT TEST")
    print("="*60)
    print("Sending: 'What is 2+2?'")

    response = client.chat.complete(query="What is 2+2?")
    print(f"✓ Response: {response.answer}")

except Exception as e:
    print(f"\n✗ ERROR: {type(e).__name__}")
    print(f"  Message: {e}")
    print("\n" + "="*60)
    print("TROUBLESHOOTING")
    print("="*60)
    print("""
The error 'invalid_client' means:
  1. The CLIENT_ID is incorrect, or
  2. The CLIENT_SECRET is incorrect, or
  3. The app is not configured in AWS Cognito

TO FIX:
  1. Verify the CLIENT_ID matches exactly (check for spaces)
  2. Verify the CLIENT_SECRET matches exactly
  3. Contact Elysia team to verify app configuration
  4. Check if scope 'iris.apis/ai' is configured for your app

WHAT TO TEST:
  - Try the Postman collection from the API docs
  - Compare with working credentials from other projects
  - Check AWS Cognito console for app client settings
""")

print("\n" + "="*60)
