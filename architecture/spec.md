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
timestamp: '2026-08-26T12:00:00Z'
---

## API Endpoints

### Authentication

**Cognito Token Endpoint:**
- Non-Prod: `POST https://idp.dev.ai.informa.com/oauth2/token`
- Prod: `POST https://idp.ai.informa.com/oauth2/token`

**Headers:**
- `Content-Type: application/x-www-form-urlencoded`

**Parameters:**
- `grant_type=client_credentials`
- `scope=iris.apis/ai`

**Auth:** HTTP Basic Auth with `client_id:client_secret`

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
  "model": "azure",
  "name_of_model": "gpt-4o",
  "response_language": "English (US)",
  "tokens": 41974,
  "chat_session": "uuid",
  "sources": ["file1.pdf"],
  "output_type": "markdown",
  "metadata": {"context": "encrypted_filter"}
}
```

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

### Content APIs

See `api-reference/content.md` for complete schema documentation.

## Data Models

### Enums

**SupportedLanguage (Enum):**
- English (UK), English (US), Portuguese, German, French, Spanish, Turkish, Dutch, Simplified Chinese, Japanese, Arabic

**ModelProvider (Enum):**
- azure, aws

**SupportedModel (Enum):**
- gpt-4o, gpt-5, gpt-5-mini
- Claude variants (3.7, Sonnet 4, Sonnet 4.5, Sonnet 4.6)
- DeepSeek-V4-Flash

### Dataclasses

**ChatRequest:**
- app_id: str
- query: str
- response_language: SupportedLanguage
- tokens: int (default: 41974, > 64)
- model: ModelProvider
- name_of_model: SupportedModel
- chat_session: Optional[str] (UUID)
- collection_name: str
- sources: Optional[List[str]]
- output_type: str ("markdown" or "html")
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

## Related

- [Concept](concept.md)
- [Design](design.md)
