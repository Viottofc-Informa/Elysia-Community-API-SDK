# Authentication API

The Elysia Community API uses **AWS Cognito OAuth2 Client Credentials** flow.

## Quick Reference

```python
from elysia_community_api import CognitoAuth

auth = CognitoAuth(
    cognito_domain="https://idp.dev.ai.informa.com",
    client_id="your-client-id",
    client_secret="your-client-secret"
)

token = auth.get_token()
headers = auth.get_auth_header()
```

## Authentication Flow

### 1. Token Endpoint

**Non-Prod:** `https://idp.dev.ai.informa.com/oauth2/token`
**Production:** `https://idp.ai.informa.com/oauth2/token`

### 2. Request Parameters

Sent as **query parameters** in the URL, not as a form body.

| Field | Value |
|-------|-------|
| grant_type | client_credentials |
| scope | iris.apis/ai |

The header `Content-Type: application/x-www-form-urlencoded` is **required**.
Omitting it returns `415` — regardless of whether the parameters are in the
query string or the body.

### 3. Authentication

HTTP Basic Auth with `client_id` as username and `client_secret` as password.

### 4. Response

```json
{
  "access_token": "eyJ...",
  "token_type": "Bearer",
  "expires_in": 3600
}
```

## SDK Methods

### CognitoAuth.get_token()

Returns cached token or requests new one from Cognito.

**Returns:** `str` - Access token

**Raises:**
- `RuntimeError` - If no token in response
- `requests.HTTPError` - If request fails

### CognitoAuth.get_auth_header()

Returns Authorization header dict with Bearer token.

**Returns:** `Dict[str, str]` - `{"Authorization": "Bearer {token}"}`

### CognitoAuth.clear_token()

Clears cached token to force re-authentication.

**Usage:** Call when token expires or becomes invalid.

## Environment Variables

```bash
ELYSIA_COGNITO_DOMAIN=https://idp.dev.ai.informa.com
ELYSIA_CLIENT_ID=your-client-id
ELYSIA_CLIENT_SECRET=your-client-secret
```
