#!/usr/bin/env python3
"""
Test with Production Endpoint (with SSL workaround for corporate environment)
"""
import requests
import os
import urllib3
from dotenv import load_dotenv

# Disable SSL warnings for testing (not recommended for production)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Load credentials
script_dir = os.path.dirname(os.path.abspath(__file__))
credentials_path = os.path.join(script_dir, 'credentials.env')
load_dotenv(credentials_path)

HOST_NAME = os.getenv('ELYSIA_HOSTNAME', 'https://api.stage.ai.informa.com')
COGNITO_DOMAIN = os.getenv('ELYSIA_COGNITO_DOMAIN', 'https://idp.ai.informa.com')
APP_ID = os.getenv('ELYSIA_APP_ID')
APP_CLIENT_ID = os.getenv('ELYSIA_CLIENT_ID')
APP_CLIENT_SECRET = os.getenv('ELYSIA_CLIENT_SECRET')

print("=" * 60)
print("TEST: Production Endpoint with SSL workaround")
print("=" * 60)

print(f"\nHOST_NAME: {HOST_NAME}")
print(f"COGNITO_DOMAIN: {COGNITO_DOMAIN}")
print(f"APP_ID: {APP_ID}")
print(f"CLIENT_ID: {APP_CLIENT_ID}")

# Try authentication with SSL verification disabled
def get_auth_token():
    url = f"{COGNITO_DOMAIN}/oauth2/token"
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    params = {"grant_type": "client_credentials"}

    print(f"\nTrying authentication...")
    print(f"URL: {url}")

    response = requests.post(
        url,
        headers=headers,
        params=params,
        auth=(APP_CLIENT_ID, APP_CLIENT_SECRET),
        verify=False  # Disable SSL verification for testing
    )

    response.raise_for_status()
    return response.json().get("access_token")

try:
    token = get_auth_token()
    print(f"\n✅ SUCCESS! Token obtained:")
    print(f"   {token[:50]}...")

    # Try chat completion
    print("\n" + "-" * 60)
    print("Now testing chat completion...")
    print("-" * 60)

    chat_url = f"{HOST_NAME}/v1/ai/chat/stream/completion"
    chat_headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {
        "appId": APP_ID,
        "query": "Hello, what is your name?",
        "model": "azure",
        "name_of_model": "gpt-4o",
        "response_language": "English (UK)"
    }

    print(f"Sending request to: {chat_url}")
    chat_response = requests.post(
        chat_url,
        headers=chat_headers,
        json=payload,
        verify=False  # Disable SSL for testing
    )

    if chat_response.status_code == 200:
        # Parse SSE
        lines = chat_response.text.strip().split('\n')
        for i, line in enumerate(lines):
            if 'event: final_response' in line:
                if i + 1 < len(lines):
                    data_line = lines[i + 1]
                    if data_line.startswith('data: '):
                        import json
                        data = json.loads(data_line[6:])
                        print(f"\n✅ CHAT RESPONSE:")
                        print(f"   {data.get('answer')}")
                        break
    else:
        print(f"\n⚠️  Chat error: {chat_response.status_code}")
        print(f"   Response: {chat_response.text[:200]}")

except Exception as e:
    print(f"\n❌ FAILED: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("NOTE: SSL verification was disabled for this test.")
print("For production use, ensure certificates are properly configured.")
print("=" * 60)
