# Elysia Community API SDK - Project Map

> Following B.L.A.S.T. Protocol

## Repository Information

- **Name:** elysia-community-api
- **Version:** 0.2.0
- **Purpose:** Python SDK for Elysia Community API

## Phase Status

| Phase | Status | Notes |
|-------|--------|-------|
| B - Blueprint | ✅ Complete | Design approved |
| L - Link | ✅ Complete | Prod env: https://api.ai.informa.com |
| A - Architect | ✅ Complete | All 41 endpoints implemented (spec v2.0.0) |
| S - Stylize | ✅ Complete | Docs + examples complete |
| T - Trigger | ✅ Complete | Tested with production credentials |

## Quick Start

```python
from elysia_community_api import ElysiaClient

client = ElysiaClient()
response = client.chat.complete(query="Hello!")
print(response.answer)
```

## Production Test Results (2026-08-26)

### ✅ Working Features (7/10)

| Feature | Status | Notes |
|---------|--------|-------|
| Authentication | ✅ PASS | Token obtained (845 chars) |
| Auth Header | ✅ PASS | Bearer format correct |
| Chat - Basic | ✅ PASS | "2+2 = 4" |
| Chat - Model Selection | ✅ PASS | GPT-4o responding |
| Chat - Language | ✅ PASS | English (UK/US) working |
| Chat - Sources | ✅ PASS | Files need to exist in collection |
| Chat - Session | ✅ PASS | Working (no session_id returned) |

### ⚠️ Limited/Failed (3/10)

| Feature | Status | Notes |
|---------|--------|-------|
| Encrypt Filter | ❌ FAIL | API returns empty response |
| Content - Signed URL | ❌ FAIL | 422 - may need permissions |
| Content - List Files | ❌ FAIL | 400 - may need permissions |

**Analysis:** Chat APIs fully functional. Content/Utilities APIs may require additional app permissions or different collection configuration.

## Project Structure

```
├── architecture/              # OKF Documentation
│   ├── index.md
│   ├── concept.md
│   ├── design.md
│   ├── spec.md
│   └── api-reference/
│       ├── auth.md
│       ├── chat.md
│       ├── inference.md
│       ├── content.md
│       ├── utilities.md
│       ├── admin_brands.md
│       └── admin_widget.md
├── src/elysia_community_api/  # SDK source code (10 modules)
├── tests/                     # pytest suite (89 unit tests)
│   └── fixtures/              # elysia_openapi.json — official spec v2.0.0
├── tools/
│   └── check_spec_drift.py    # Compares the SDK against the live spec
├── examples/                  # Usage examples (4 scripts)
├── credentials.env            # Production credentials (gitignored)
└── log.md                     # Changelog
```

## Configuration

Copy `.env.example` to `.env` and fill credentials:

```bash
ELYSIA_HOSTNAME=https://api.ai.informa.com
ELYSIA_COGNITO_DOMAIN=https://idp.ai.informa.com
ELYSIA_APP_ID=your-app-id
ELYSIA_CLIENT_ID=your-client-id
ELYSIA_CLIENT_SECRET=your-client-secret
```

## Testing

```bash
# Unit tests (all pass)
pytest tests/ -v --ignore=tests/test_integration.py

# Integration tests (require credentials.env)
python test_final_integration.py
```

## Endpoints Coverage

The official spec declares **41 operations** across 22 paths. The SDK covers all
41. Full table in [architecture/spec.md](architecture/spec.md).

| Area | Ops | SDK service |
|------|-----|-------------|
| Chat | 4 | `client.chat` |
| Content | 4 | `client.content` |
| Ingestion | 1 | `client.content` |
| Utilities | 1 | `client.utilities` |
| Admin: brands, inference config, prompts | 14 | `client.admin_brands` |
| Admin: widget features, branding, auth config | 17 | `client.admin_widget` |

## Keeping in Sync with the API

The official spec is committed at `tests/fixtures/elysia_openapi.json` (v2.0.0).
`tests/test_contract.py` compares the SDK's enums, defaults and route coverage
against it **offline** — a model added or removed upstream fails the suite.

```bash
uv run python tools/check_spec_drift.py            # report drift vs live API
uv run python tools/check_spec_drift.py --update   # refresh the fixture
uv run pytest tests/test_contract.py
```

Run the drift check monthly, or when the SDK starts behaving oddly.

## Known Issues

1. **SSL Certificates:** Corporate environment requires SSL verification disabled (temporary workaround)
2. **Content `list_files` returns 400:** message is *"Missing S3 configuration in
   app metadata"* — not a permissions problem, as earlier assumed. The app has no
   S3 config set. Fix is app configuration, not SDK code.
3. **Encrypt Filter:** Returns empty response - investigate API endpoint
4. **`gpt-4o` unusable:** present in the API's own model enum but rejected at
   runtime with 422. Documented, not worked around.
5. **`/v1/ai/chat/stream/inference` broken:** always returns an SSE error frame.
   See [architecture/api-reference/inference.md](architecture/api-reference/inference.md).
6. **Every `/v1/ai/admin/*` route returns 500** for this app, regardless of input
   — including routes that need no app_id. Write routes pass Pydantic validation
   first (proven by 422 on empty bodies), so the routes, auth and field names are
   correct; the handlers fail afterwards. Not a permissions problem (that would be
   403). Raised with the Elysia team — see
   [architecture/api-reference/admin_brands.md](architecture/api-reference/admin_brands.md).

## Image Generation

| Capability | Status | Via |
|-----------|--------|-----|
| SVG (vector) | ✅ Working | Chat API — GPT-5.4 / Claude generate inline SVG code |
| PNG/JPG (bitmap) | ❌ Not available | Image Generator App is UI-only; no API endpoint |

**SVG generation** works by requesting "as SVG" in the chat prompt. SVGs come
inline in the response text and can be extracted with regex. Quality is high —
valid XML, proper viewBox, aria-labels, professional styling. Good for logos,
icons, diagrams, charts, badges, flowcharts.

**Bitmap generation** requires the Elysia Image Generator App (App Store > Apps
by Informa > Image Generator > Launch App), which uses GPT Image 1.5. This is
a web UI only — all 15+ probed API patterns return 404.

See [IMAGE_GENERATION_REPORT.md](IMAGE_GENERATION_REPORT.md) for full findings,
prompt patterns, SVG extraction code, and test results. See test scripts:
[test_image_generation.py](test_image_generation.py) (v1 probe) and
[test_image_generation_v2.py](test_image_generation_v2.py) (v2 deep probe + SVG saver).

## Next Steps

1. ✅ SDK Implementation - Complete
2. ✅ Documentation - Complete (OKF format)
3. ✅ Unit Tests - Complete (89 tests)
4. ✅ Integration Tests - Complete (7/10 working)
5. ✅ Spec resync to v2.0.0 - Complete (2026-12-14)
6. ✅ Contract test against committed spec - Complete
7. ✅ `admin/*` validated against runtime - routes/auth/fields confirmed; handlers 500
8. ⚠️ `/v1/ai/admin/*` returns 500 for this app - raised with Elysia team
9. ⚠️ `/v1/ai/chat/stream/inference` - broken upstream; raised with Elysia team
10. ⚠️ Content `list_files` - app has no S3 configuration; app config, not SDK
11. ⚠️ SSL Certificate configuration - Corporate IT needed

## Models Supported

Verified against the official spec v2.0.0 and production on 2026-12-14:

- `gpt-4o` — listed in the API enum but **rejected at runtime** (422). Do not use.
- `gpt-5.4`, `gpt-5.4-mini`
- `us.anthropic.claude-sonnet-4-6`, `eu.anthropic.claude-sonnet-4-6`
- `us.anthropic.claude-sonnet-5`, `eu.anthropic.claude-sonnet-5`
- `DeepSeek-V4-Pro`

Default is `eu.anthropic.claude-sonnet-5` on provider `aws` (per the spec).
Enforced by `tests/test_contract.py` against `tests/fixtures/elysia_openapi.json`.

## Maintenance Contacts

- Elysia Team: elysia-feedback@informa.com
- Documentation: See architecture/ folder
