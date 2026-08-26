#!/usr/bin/env python3
"""
Test using the EXACT method from completion_guide.py
"""
import requests
import os
from dotenv import load_dotenv

# Load credentials (relative to script location)
script_dir = os.path.dirname(os.path.abspath(__file__))
credentials_path = os.path.join(script_dir, 'credentials.env')
load_dotenv(credentials_path)

# Use exact same variables as completion_guide.py
HOST_NAME = os.getenv('ELYSIA_HOSTNAME', 'https://api.stage.ai.informa.com')
COGNITO_POOL_DOMAIN = os.getenv('ELYSIA_COGNITO_DOMAIN', 'https://idp.dev.ai.informa.com')
APP_ID = os.getenv('ELYSIA_APP_ID')
APP_CLIENT_ID = os.getenv('ELYSIA_CLIENT_ID')
APP_CLIENT_SECRET = os.getenv('ELYSIA_CLIENT_SECRET')

print("=" * 60)
print("TEST: Using completion_guide.py EXACT method")
print("=" * 60)

print(f"\nHOST_NAME: {HOST_NAME}")
print(f"COGNITO_POOL_DOMAIN: {COGNITO_POOL_DOMAIN}")
print(f"APP_ID: {APP_ID}")
print(f"APP_CLIENT_ID: {APP_CLIENT_ID}")
print(f"APP_CLIENT_SECRET: {APP_CLIENT_SECRET[:25]}...")

print("\n" + "-" * 60)
print("Step 1: Get Auth Token (exact code from completion_guide.py)")
print("-" * 60)

# EXACT code from completion_guide.py
def get_auth_token():
    """
    Retrieves an authentication token from AWS Cognito.
    """
    # Step 1: Build the authentication URL
    url = f"{COGNITO_POOL_DOMAIN}/oauth2/token"

    # Step 2: Set required headers
    headers = {"Content-Type": "application/x-www-form-urlencoded"}

    # Step 3: Specify we want client credentials authentication
    params = {"grant_type": "client_credentials"}

    # Step 4: Make the authentication request
    response = requests.post(
        url,
        headers=headers,
        params=params,
        auth=(APP_CLIENT_ID, APP_CLIENT_SECRET)
    )

    # Step 5: Check if the request was successful
    response.raise_for_status()

    # Step 6: Extract the access token from the response
    token = response.json().get("access_token")

    # Step 7: Verify we received a token
    if not token:
        raise RuntimeError(
            f"Authentication failed: No access token in response. "
            f"Response data: {response.json()}"
        )

    return token

# Try to get token
try:
    token = get_auth_token()
    print(f"\n✓ TOKEN OBTAINED: {token[:50]}...")
except Exception as e:
    print(f"\n✗ FAILED: {e}")

print("\n" + "-" * 60)
print("Step 2: Try Chat Completion (if token obtained)")
print("-" * 60)

# Try chat if we have a token
try:
    if 'token' in dir():
        print("Attempting chat completion...")

        url = f"{HOST_NAME}/v1/ai/chat/stream/completion"
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        payload = {
            "appId": APP_ID,
            "query": "Hello",
            "model": "azure",
            "name_of_model": "gpt-4o",
            "response_language": "English (UK)"
        }

        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()

        # Parse SSE response
        lines = response.text.strip().split('\n')
        for i, line in enumerate(lines):
            if 'event: final_response' in line:
                if i + 1 < len(lines):
                    data_line = lines[i + 1]
                    if data_line.startswith('data: '):
                        import json
                        json_content = data_line[6:]
                        data = json.loads(json_content)
                        print(f"\n✓ CHAT RESPONSE: {data.get('answer')}")
                        break
except Exception as e:
    print(f"\n✗ Chat failed: {e}")

print("\n" + "=" * 60)
