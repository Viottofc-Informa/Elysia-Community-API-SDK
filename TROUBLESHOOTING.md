# Troubleshooting Guide

Common issues and solutions for the Elysia Community API SDK.

## Authentication Issues

### Error: `invalid_client` (400)

**Cause:** Client ID or Client Secret is incorrect.

**Solution:**
1. Verify credentials in `credentials.env`
2. Check for extra spaces or line breaks
3. Ensure using correct environment:
   - Production: `idp.ai.informa.com`
   - Staging: `idp.dev.ai.informa.com`

### Error: SSL Certificate Verification Failed

**Cause:** Corporate SSL certificates not configured.

**Workaround (development only):**
```python
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
import requests
# Patch requests to disable verification
requests.request = lambda method, url, **kwargs: requests.request(method, url, verify=False, **kwargs)
```

**Proper Solution:**
Configure corporate CA certificates:
```python
import os
os.environ['SSL_CERT_FILE'] = '/path/to/corporate-ca.pem'
os.environ['REQUESTS_CA_BUNDLE'] = '/path/to/corporate-ca.pem'
```

## Chat Issues

### Error: `Invalid appId` (400)

**Cause:** App ID doesn't match the environment.

**Solution:** Each environment (prod/staging) has different App IDs. Ensure:
- Production App ID with `api.ai.informa.com`
- Staging App ID with `api.stage.ai.informa.com`

### No Session ID Returned

**Cause:** Session creation is optional in some API configurations.

**Workaround:** Continue chat without session_id - context may still be maintained internally.

## Content Issues

### Error: 422 - Unprocessable Entity

**Cause 1:** Invalid content_id format
**Solution:** Use alphanumeric IDs with dashes/underscores only.

**Cause 2:** Content ID already exists
**Solution:** Generate unique IDs with timestamps or UUIDs.

**Cause 3:** Missing permissions
**Solution:** Contact Elysia team to verify app has content upload permissions.

### Error: 400 - Bad Request

**Cause:** Invalid collection name or missing required parameters.

**Solution:**
```python
# Ensure collection_name matches your app configuration
upload_info = client.content.get_signed_url(
    content_id="unique-doc-id",
    title="My Document",
    collection_name="content_vectorstore"  # Verify this collection exists
)
```

### Error: File Not Found (local)

**Cause:** Path to local file is incorrect.

**Solution:** Use absolute paths or verify relative path:
```python
from pathlib import Path
file_path = Path("./document.pdf").resolve()
print(f"Full path: {file_path}")
assert file_path.exists(), f"File not found: {file_path}"
```

## Utilities Issues

### Encrypt Filter Returns Empty

**Cause:** May be expected behavior or endpoint configuration.

**Verification:** Check if filter is being used correctly:
```python
encrypted = client.utilities.encrypt_filter({"category": "test"})
if not encrypted:
    print("⚠️  Encrypt filter returned empty - may be disabled")
```

## SSL/TLS Issues in Corporate Environment

### Quick Test Script

```python
import requests
import urllib3
from dotenv import load_dotenv
load_dotenv('credentials.env')

# Disable warnings
urllib3.disable_warnings()

# Test connection
import os
response = requests.get(
    os.getenv('ELYSIA_HOSTNAME'),
    verify=False  # Temporary for testing
)
print(f"Status: {response.status_code}")
```

### Permanent Solution for Windows

1. Export corporate CA certificate from browser
2. Save to `C:\Users\<user>\.certs\corporate-ca.pem`
3. Set environment:
```powershell
$env:SSL_CERT_FILE="C:\Users\$env:USERNAME\.certs\corporate-ca.pem"
$env:REQUESTS_CA_BUNDLE="C:\Users\$env:USERNAME\.certs\corporate-ca.pem"
```

### Contact Information

For persistent issues:
- Elysia Team: elysia-feedback@informa.com
- Include: App ID, error message, timestamp, environment (prod/staging)
