---
type: Data Contract
title: Elysia Community API SDK Specification
description: Data schemas, API shapes, and interface contracts
resource: elysia-community-api/architecture/spec.md
tags:
  - elysia
  - api
  - specification
  - schema
generated: { by: "human:viottof", at: '2026-08-26T12:00:00Z' }
status: stable
---

## API Endpoints

### Authentication

**Cognito Token Endpoint:**
- Non-Prod: `POST https://idp.dev.ai.informa.com/oauth2/token`
- Prod: `POST https://idp.ai.informa.com/oauth2/token`

**Headers:**

- `Content-Type: application/x-www-form-urlencoded` — **required.** Omitting it
  returns `415`.

**Query parameters** (in the URL, not a form body):

- `grant_type=client_credentials`
- `scope=iris.apis/ai`

**Auth:** HTTP Basic Auth with `client_id:client_secret`

The SDK sends the parameters via `params=`, i.e. the query string, with the
Content-Type header set ([auth.py:68-84](../src/elysia_community_api/auth.py#L68-L84)).
Verified against production. The OAuth2 spec puts them in the body instead;
Cognito accepts either placement, but not a missing Content-Type header.

**Environments are not interchangeable.** A credential registered in production
is rejected by non-prod with `400 {"error":"invalid_client"}`. Dev and stage
need their own client_id/client_secret — see
[TROUBLESHOOTING.md](../TROUBLESHOOTING.md).

### Chat APIs

**Completion:**
```
POST /v1/ai/chat/stream/completion
Content-Type: application/json
Authorization: Bearer {token}
```

**Request:**
```json
{
  "appId": "string",
  "query": "string",
  "collection_name": "content_vectorstore",
  "model": "aws",
  "name_of_model": "eu.anthropic.claude-sonnet-5",
  "response_language": "English (US)",
  "tokens": 40960,
  "chat_session": "uuid",
  "sources": ["file1.pdf"],
  "output_type": "markdown",
  "metadata": {"context": "encrypted_filter"}
}
```

Only `appId` and `query` are required. Defaults above come from
`__CompletionRequest` in the official spec v2.0.0.

**Response (SSE):**
```
event: token
data: {"content": "partial"}

event: final_response
data: {"answer": "complete response", "sources": []}
```

**History:**
```
GET /v1/ai/chat/session/{session_id}
Authorization: Bearer {token}
```

Optional query parameter: `created_by`.

**Response:**
```json
{
  "data": [
    {"role": "user", "content": "Hello"},
    {"role": "assistant", "content": "Hi!"}
  ],
  "message": "Success",
  "status": "200"
}
```

**Conversation brand:**
```
GET /v1/ai/chat/users/{user_id}/conversations/{session_id}/brand
Authorization: Bearer {token}
```

Returns the same `__ChatHistoryResponse` shape as History.

**Stream inference:**
```
POST /v1/ai/chat/stream/inference
Authorization: Bearer {token}
```

The spec declares no request body for this operation. Probing production
(2026-12-14) shows only two fields are required, both top-level:

```json
{"appId": "string", "query": "string"}
```

Model settings (`model`, `name_of_model`, `tokens`, …) are ignored. See
[api-reference/inference.md](api-reference/inference.md) for the known issue.

### Content APIs

See `api-reference/content.md` for complete schema documentation.

### Image Generation

**Status:** The Elysia Community API does NOT expose a dedicated image generation
endpoint. Probe results (2026-09-04):

| Endpoint Pattern | Result |
|-----------------|--------|
| `/v1/ai/image/*` | 404 (all variants) |
| `/v1/ai/image-generator/*` | 404 (all variants) |
| `/v1/ai/generator/image` | 404 |
| `/v1/apps/image-generator/*` | 404 |

**SVG workaround:** The Chat Completion API (`gpt-5.4` or a Claude model)
generates inline SVG code when prompted with "as SVG". The SVG text is embedded
in `ChatResponse.answer`. Extraction pattern:

```python
import re
svgs = re.findall(r'<svg[\s\S]*?</svg>', response.answer, re.IGNORECASE)
```

**Elysia Image Generator App** (separate from this API) provides PNG/JPG bitmap
generation via GPT Image 1.5, but is accessible only through the Elysia web UI
(App Store → Apps by Informa → Image Generator → Launch App). Full report:
[IMAGE_GENERATION_REPORT.md](../IMAGE_GENERATION_REPORT.md)

## Data Models

### Enums

**SupportedLanguage (Enum):**
- English (UK), English (US), Portuguese, German, French, Spanish, Turkish, Dutch, Simplified Chinese, Japanese, Arabic

**ModelProvider (Enum):**
- azure, aws

**SupportedModel (Enum):**
- gpt-4o, gpt-5.4, gpt-5.4-mini
- us.anthropic.claude-sonnet-4-6, eu.anthropic.claude-sonnet-4-6
- us.anthropic.claude-sonnet-5, eu.anthropic.claude-sonnet-5
- DeepSeek-V4-Pro

Only these 8 are accepted. `gpt-4o` is listed in the API's own enum but rejected
at runtime with `422 value_error, model name is not a valid value` — it is
effectively unusable. Verified against production 2026-12-14.

**OutputType (Enum):** markdown, html

### Dataclasses

**ChatRequest:**
- app_id: str
- query: str
- response_language: SupportedLanguage (default: English (US))
- tokens: int (default: 40960, > 64)
- model: ModelProvider (default: aws)
- name_of_model: SupportedModel (default: eu.anthropic.claude-sonnet-5)
- chat_session: Optional[str] (UUID)
- collection_name: str (default: content_vectorstore)
- sources: Optional[List[str]]
- output_type: OutputType (default: markdown)
- metadata: Optional[Dict[str, Any]]

**ChatResponse:**
- answer: str
- session_id: Optional[str]

**ContentUploadRequest:**
- app_id: str
- id: str (unique within collection)
- title: str
- collection_name: Optional[str]

**ContentUploadResponse:**
- signed_url: str
- s3_key: str

## Endpoint Coverage

The official spec (`https://api.ai.informa.com/v1/ai/doc_openapi.json`, v2.0.0)
declares 41 operations across 22 paths. The SDK covers all of them:

| Area | Operations | SDK service |
|------|-----------|-------------|
| Chat | 4 | `chat` |
| Content | 4 | `content` |
| Ingestion | 1 | `content` |
| Utilities | 1 | `utilities` |
| Admin: brands, inference config, prompts | 14 | `admin_brands` |
| Admin: widget features, branding, auth config | 17 | `admin_widget` |

The route map lives in `tools/check_spec_drift.py` (`SDK_ROUTES`).
`tests/test_contract.py` asserts every spec operation appears in it.

### Runtime validation status (2026-12-14)

Route coverage was verified against production without mutating anything —
destructive routes were probed with an empty body, which always fails validation.

| Area | Routes reachable | Handlers working |
|------|-----------------|------------------|
| Chat | ✅ | ✅ |
| Content | ✅ | ⚠️ `list_files` 400 — app has no S3 config |
| Ingestion, Utilities | ✅ | ⚠️ encrypt-filter returns empty |
| Admin (§31 routes) | ✅ all | ❌ **all return 500** |

The admin writes validate correctly (422 lists exactly the required fields the
spec declares), so the SDK's request shapes are proven. The handlers then fail —
see [Admin Brands § Deployment status](api-reference/admin_brands.md#deployment-status).

### Keeping in sync

`tests/fixtures/elysia_openapi.json` is a committed copy of the official spec.
`tests/test_contract.py` compares the SDK's enums and defaults against it
offline, so a model added or removed upstream fails the suite.

To refresh and see what drifted:

```bash
uv run python tools/check_spec_drift.py            # report drift
uv run python tools/check_spec_drift.py --update   # refresh the fixture
uv run pytest tests/test_contract.py
```

## Related

- [Concept](concept.md)
- [Design](design.md)
