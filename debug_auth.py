#!/usr/bin/env python3
"""
Debug script for authentication testing.
"""
import os
import requests
from dotenv import load_dotenv

# Load credentials
load_dotenv('credentials.env')

client_id = os.getenv('ELYSIA_CLIENT_ID')
client_secret = os.getenv('ELYSIA_CLIENT_SECRET')
cognito_domain = os.getenv('ELYSIA_COGNITO_DOMAIN')

print("=" * 60)
print("AUTHENTICATION DEBUG")
print("=" * 60)
print(f"\nCognito Domain: {cognito_domain}")
print(f"Client ID: {client_id[:10]}... (length: {len(client_id)})")
print(f"Client Secret: {client_secret[:10]}... (length: {len(client_secret)})")

url = f"{cognito_domain}/oauth2/token"

headers = {
    "Content-Type": "application/x-www-form-urlencoded"
}

params = {
    "grant_type": "client_credentials",
    "scope": "iris.apis/ai"
}

print(f"\nRequest URL: {url}")
print(f"Headers: {headers}")
print(f"Params: {params}")
print(f"\nAuthenticating...")

try:
    response = requests.post(
        url,
        headers=headers,
        params=params,
        auth=(client_id, client_secret)
    )

    print(f"\nResponse Status: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")

    if response.status_code == 200:
        data = response.json()
        print(f"\n✓ Authentication successful!")
        print(f"Token: {data.get('access_token', 'N/A')[:50]}...")
    else:
        print(f"\n✗ Authentication failed:")
        print(f"Response: {response.text}")

except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()
