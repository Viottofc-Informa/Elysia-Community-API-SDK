# Elysia Community API SDK

Python SDK for the Elysia Community API - complete AI solutions through a single API.

[![Tests](https://img.shields.io/badge/tests-89%20passing-brightgreen)]()
[![Contract](https://img.shields.io/badge/contract-spec%20v2.0.0-blue)]()
[![Integration](https://img.shields.io/badge/integration-7%2F10%20passing-yellow)]()
[![Environment](https://img.shields.io/badge/environment-production-blue)]()

## Features

- **Authentication**: AWS Cognito OAuth2 client credentials flow
- **Chat Completion**: Streaming chat completions with multiple model support
- **Content Management**: Upload, list, delete, and ingest documents
- **Session Management**: Persistent chat sessions with history
- **Utilities**: Encrypt filters for metadata context

## Quick Start

```python
from elysia_community_api import ElysiaClient, SupportedLanguage

# Initialize client (loads from .env)
client = ElysiaClient()

# Chat completion
response = client.chat.complete(
    query="What is the capital of France?",
    response_language=SupportedLanguage.ENGLISH_US
)
print(response.answer)  # "Paris is the capital of France..."
```

## Installation

```bash
pip install -e .
```

## Configuration

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Required variables:
```bash
ELYSIA_HOSTNAME=https://api.ai.informa.com
ELYSIA_COGNITO_DOMAIN=https://idp.ai.informa.com
ELYSIA_APP_ID=your-app-id
ELYSIA_CLIENT_ID=your-client-id
ELYSIA_CLIENT_SECRET=your-client-secret
```

**Production Credentials:** Store real credentials in `credentials.env` (already in `.gitignore`)

## Examples

See `examples/` directory:

```bash
# Basic chat
python examples/basic_chat.py

# Chat with document context
python examples/chat_with_context.py

# Upload and ingest workflow  
python examples/upload_and_ingest.py

# Complete workflow demo
python examples/complete_workflow.py
```

## Testing

### Unit Tests (All Pass)

```bash
pytest tests/ -v --ignore=tests/test_integration.py
```

**Results:** 89 tests passed ✓

### Integration Tests (Requires credentials)

```bash
python test_final_integration.py
```

**Results:** 7/10 tests passed
- ✅ Authentication working
- ✅ Chat completion working
- ✅ Multi-model support working
- ✅ Language support working
- ⚠️ Content `list_files` returns 400 — the app has no S3 configuration
- ❌ All `/v1/ai/admin/*` routes return 500

## Working Features

### Fully Functional ✓

- Authentication & token management
- Basic chat completion
- Chat with model selection (GPT-5.4, Claude Sonnet 5, DeepSeek-V4-Pro)
- Chat with language setting (EN-US, EN-UK, etc.)
- Chat with session persistence
- Chat with sources (when files exist)
- Content upload, deletion and ingestion
- Encrypt filter

### Blocked ⚠️

- **File listing** — 400 *"Missing S3 configuration in app metadata"*. The app has
  no S3 config set. Not a permissions problem, and not an SDK one: the fix is
  app configuration.
- **Encrypt filter** — returns an empty response.
- **Every `/v1/ai/admin/*` route** — 500 for this app, regardless of input.
  Routes, auth and field names are confirmed correct; the handlers fail. See
  [architecture/api-reference/admin_brands.md](architecture/api-reference/admin_brands.md).

## API Coverage

The SDK covers all **41 operations** in the official spec v2.0.0.

| Area | Ops | Service |
|------|-----|---------|
| Chat | 4 | `client.chat` |
| Content | 4 | `client.content` |
| Ingestion | 1 | `client.content` |
| Utilities | 1 | `client.utilities` |
| Admin: brands, inference config, prompts | 14 | `client.admin_brands` |
| Admin: widget features, branding, auth config | 17 | `client.admin_widget` |

Full endpoint tables in [architecture/spec.md](architecture/spec.md).

## Documentation

- `architecture/` - OKF-compliant documentation
- `architecture/api-reference/` - API endpoint details
- `TROUBLESHOOTING.md` - Common issues and solutions
- `CLAUDE.md` - Project map and status
- `log.md` - Change history

## SDK Architecture

```python
ElysiaClient
├── auth: CognitoAuth              # OAuth2 authentication
├── chat: ChatService              # Chat completion & history (4 ops)
├── content: ContentService        # File management, ingestion, widget config (5 ops)
├── utilities: UtilitiesService    # Encrypt filters (1 op)
├── admin_brands: AdminBrandsService  # Brands, inference config, prompts (14 ops)
└── admin_widget: AdminWidgetService  # Widget features, branding, auth config (17 ops)
```

## Environment Notes

- **Production:** https://api.ai.informa.com ✅
- **Staging:** https://api.stage.ai.informa.com (credentials may differ)

## Troubleshooting

See `TROUBLESHOOTING.md` for:
- SSL certificate issues
- Authentication errors
- Content API permissions
- Common error codes

## Models Supported

All models are accepted on either provider (`azure` or `aws`); the choice makes
no difference to which names are valid.

- `gpt-4o` — listed in the API enum but **rejected at runtime** (422). Do not use.
- `gpt-5.4`, `gpt-5.4-mini`
- `us.anthropic.claude-sonnet-4-6`, `eu.anthropic.claude-sonnet-4-6`
- `us.anthropic.claude-sonnet-5`, `eu.anthropic.claude-sonnet-5`
- `DeepSeek-V4-Pro`

Verified against the official OpenAPI spec v2.0.0 and production, 2026-12-14.
The spec is committed at `tests/fixtures/elysia_openapi.json` and enforced by
`tests/test_contract.py` — see [architecture/spec.md](architecture/spec.md).

## Development

```bash
# Install with dev dependencies
pip install -e ".[dev]"

# Run all tests
pytest

# Run with coverage
pytest --cov
```

## License

Internal use only - Informa plc

## Support

- **Documentation:** See `architecture/` folder
- **Issues:** Check `TROUBLESHOOTING.md` first
- **Contact:** elysia-feedback@informa.com

---

**Status:** Production-ready for chat functionality. Content features may require additional app permissions.
