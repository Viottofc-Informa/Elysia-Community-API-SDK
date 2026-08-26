# Elysia Community API SDK Documentation

## Navigation

- [Concept](concept.md) — What this SDK is and why it exists
- [Design](design.md) — Architecture decisions and trade-offs
- [Spec](spec.md) — Data contracts, schemas, and API shapes

## API Reference

- [Authentication](api-reference/auth.md) — OAuth2 client credentials flow
- [Chat](api-reference/chat.md) — Chat completion and history endpoints
- [Content](api-reference/content.md) — File upload, listing, deletion, and ingestion
- [Utilities](api-reference/utilities.md) — Encryption and helper utilities

## Quick Start

```python
from elysia_community_api import ElysiaClient

client = ElysiaClient()
response = client.chat.complete(query="Hello, world!")
print(response.answer)
```

See `examples/` directory for complete usage patterns.
