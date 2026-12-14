# Elysia Community API SDK Documentation

## Navigation

- [Concept](concept.md) — What this SDK is and why it exists
- [Design](design.md) — Architecture decisions and trade-offs
- [Spec](spec.md) — Data contracts, schemas, and API shapes

## API Reference

- [Authentication](api-reference/auth.md) — OAuth2 client credentials flow
- [Chat](api-reference/chat.md) — Chat completion and history endpoints
- [Stream Inference](api-reference/inference.md) — Undocumented endpoint; currently broken
- [Content](api-reference/content.md) — File upload, listing, deletion, and ingestion
- [Utilities](api-reference/utilities.md) — Encryption and helper utilities
- [Admin Brands](api-reference/admin_brands.md) — Brand, inference config and prompt administration
- [Admin Widget](api-reference/admin_widget.md) — Widget features, branding and auth config

## Image Generation

- [Image Generation Report](../IMAGE_GENERATION_REPORT.md) — SVG vs Bitmap capabilities (2026-09-04)

## Client surface

`ElysiaClient` exposes these services and helpers:

| Member | Purpose |
|--------|---------|
| `client.chat` | Chat completion, history, conversation brand, stream inference |
| `client.content` | Signed URLs, file list/delete, ingestion, widget config |
| `client.utilities` | Encrypt metadata filters |
| `client.admin_brands` | Brand registration, inference config, node prompts |
| `client.admin_widget` | Widget features, branding, auth config |
| `client.auth` | The `CognitoAuth` instance backing all of the above |
| `client.get_token()` | Current access token, refreshing if expired |
| `client.get_auth_header()` | `{"Authorization": "Bearer …"}` |

`elysia_community_api.auth.load_auth_from_env()` builds a `CognitoAuth` from
`ELYSIA_COGNITO_DOMAIN`, `ELYSIA_CLIENT_ID` and `ELYSIA_CLIENT_SECRET` without
constructing a client. It is not re-exported from the package root.

## Quick Start

```python
from elysia_community_api import ElysiaClient

client = ElysiaClient()
response = client.chat.complete(query="Hello, world!")
print(response.answer)
```

See `examples/` directory for complete usage patterns.
