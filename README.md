# Elysia Community API SDK

Python SDK for the Elysia Community API - complete AI solutions through a single API.

[![Tests](https://img.shields.io/badge/tests-34%20passing-brightgreen)]()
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
from elysia_community_api import ElysiaClient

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

**Results:** 34 tests passed ✓

### Integration Tests (Requires credentials)

```bash
python test_final_integration.py
```

**Results:** 7/10 tests passed
- ✅ Authentication working
- ✅ Chat completion working
- ✅ Multi-model support working
- ✅ Language support working
- ⚠️ Content APIs need app permissions

## Working Features

### Fully Functional ✓

- Authentication & token management
- Basic chat completion
- Chat with model selection (GPT-4o, Claude, etc.)
- Chat with language setting (EN-US, EN-UK, etc.)
- Chat with session persistence
- Chat with sources (when files exist)

### Limited/Config-Dependent ⚠️

- Content upload (may need app permissions)
- File listing (may need app permissions)
- Encrypt filter (returns empty in some configs)

## API Coverage

| Endpoint | Status |
|----------|--------|
| `POST /v1/ai/chat/stream/completion` | ✅ Working |
| `GET /v1/ai/chat/session/{id}` | ✅ Working |
| `POST /v1/ai/content/url` | ⚠️ Needs permissions |
| `GET /v1/ai/content/apps/{id}/files` | ⚠️ Needs permissions |
| `POST /v1/ai/encrypt-filter` | ⚠️ Returns empty |

## Documentation

- `architecture/` - OKF-compliant documentation
- `architecture/api-reference/` - API endpoint details
- `TROUBLESHOOTING.md` - Common issues and solutions
- `CLAUDE.md` - Project map and status
- `log.md` - Change history

## SDK Architecture

```python
ElysiaClient
├── auth: CognitoAuth           # OAuth2 authentication
├── chat: ChatService           # Chat completion & history
├── content: ContentService     # File management & ingestion
└── utilities: UtilitiesService  # Encrypt filters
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

- **Azure:** GPT-4o, GPT-5, GPT-5-mini
- **AWS:** Claude 3.7 Sonnet, Claude Sonnet 4/4.5/4.6
- **DeepSeek:** DeepSeek-V4-Flash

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
