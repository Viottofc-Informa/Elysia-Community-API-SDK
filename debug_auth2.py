#!/usr/bin/env python3
"""
Debug script matching completion_guide.py exactly.
"""
import requests
import json

# Use exact same approach as completion_guide.py
HOST_NAME = "https://api.stage.ai.informa.com"
COGNITO_POOL_DOMAIN = "https://idp.dev.ai.informa.com"

# Load from env
import os
from dotenv import load_dotenv
load_dotenv('credentials.env')

APP_ID = os.getenv('ELYSIA_APP_ID')
APP_CLIENT_ID = os.getenv('ELYSIA_CLIENT_ID')
APP_CLIENT_SECRET = os.getenv('ELYSIA_CLIENT_SECRET')

print("=" * 60)
print("AUTHENTICATION DEBUG - MATCHING completion_guide.py")
print("=" * 60)
print(f"\nAPP_ID: {APP_ID}")
print(f"CLIENT_ID: {APP_CLIENT_ID}")
print(f"CLIENT_SECRET: {APP_CLIENT_SECRET[:20]}...")

# Build the authentication URL
url = f"{COGNITO_POOL_DOMAIN}/oauth2/token"

# Set required headers
headers = {"Content-Type": "application/x-www-form-urlencoded"}

# Specify client credentials
params = {"grant_type": "client_credentials"}

print(f"\nURL: {url}")
print(f"Headers: {headers}")
print(f"Params: {params}")

# Make the authentication request
try:
    response = requests.post(
        url,
        headers=headers,
        params=params,
        auth=(APP_CLIENT_ID, APP_CLIENT_SECRET)
    )

    print(f"\nStatus: {response.status_code}")
    print(f"Response: {response.text}")

    if response.status_code == 200:
        token = response.json().get("access_token")
        print(f"\n✓ Success! Token: {token[:50]}...")
    else:
        print("\n✗ Failed")

except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()
