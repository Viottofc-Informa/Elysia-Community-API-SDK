#!/usr/bin/env python3
"""
Verify if credentials work in both environments
"""
import requests
import os
import urllib3
from dotenv import load_dotenv

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Load credentials
script_dir = os.path.dirname(os.path.abspath(__file__))
credentials_path = os.path.join(script_dir, 'credentials.env')
load_dotenv(credentials_path)

APP_ID = os.getenv('ELYSIA_APP_ID')
APP_CLIENT_ID = os.getenv('ELYSIA_CLIENT_ID')
APP_CLIENT_SECRET = os.getenv('ELYSIA_CLIENT_SECRET')

print("=" * 60)
print("CREDENTIALS ENVIRONMENT VERIFICATION")
print("=" * 60)
print(f"\nAPP_ID: {APP_ID}")
print(f"CLIENT_ID: {APP_CLIENT_ID}")

# Test configurations
configs = [
    {
        "name": "PRODUCTION",
        "cognito": "https://idp.ai.informa.com",
        "api": "https://api.ai.informa.com"
    },
    {
        "name": "STAGING",
        "cognito": "https://idp.dev.ai.informa.com",
        "api": "https://api.stage.ai.informa.com"
    }
]

for config in configs:
    print("\n" + "-" * 60)
    print(f"TESTING: {config['name']}")
    print("-" * 60)

    # Try authentication
    try:
        auth_url = f"{config['cognito']}/oauth2/token"
        auth_response = requests.post(
            auth_url,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            params={"grant_type": "client_credentials"},
            auth=(APP_CLIENT_ID, APP_CLIENT_SECRET),
            verify=False
        )

        if auth_response.status_code == 200:
            token = auth_response.json().get("access_token")
            print(f"✅ Authentication: SUCCESS (token obtained)")

            # Try chat
            chat_url = f"{config['api']}/v1/ai/chat/stream/completion"
            chat_response = requests.post(
                chat_url,
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                },
                json={
                    "appId": APP_ID,
                    "query": "Hello",
                    "model": "azure",
                    "name_of_model": "gpt-4o",
                    "response_language": "English (UK)"
                },
                verify=False
            )

            if chat_response.status_code == 200:
                # Parse response
                lines = chat_response.text.strip().split('\n')
                for i, line in enumerate(lines):
                    if 'event: final_response' in line and i + 1 < len(lines):
                        data_line = lines[i + 1]
                        if data_line.startswith('data: '):
                            import json
                            data = json.loads(data_line[6:])
                            answer = data.get('answer', '')[:100]
                            print(f"✅ Chat: SUCCESS")
                            print(f"   Response: {answer}...")
                            break
            else:
                print(f"⚠️  Chat: FAILED ({chat_response.status_code})")
                print(f"   Error: {chat_response.text[:100]}")
        else:
            print(f"❌ Authentication: FAILED ({auth_response.status_code})")
            print(f"   Error: {auth_response.text[:100]}")

    except Exception as e:
        print(f"❌ Error: {e}")

print("\n" + "=" * 60)
