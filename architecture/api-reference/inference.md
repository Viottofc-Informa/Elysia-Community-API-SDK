---
type: Reference
title: Stream Inference API
description: The undocumented /v1/ai/chat/stream/inference endpoint, its recovered request contract, and its current failure.
resource: src/elysia_community_api/chat.py
tags:
  - elysia
  - api
  - chat
  - inference
  - broken
generated:
  by: "claude-code/v2.1"
  at: '2026-12-14T11:52:46-03:00'
status: draft
stale_after: '2027-03-14'
---

## Overview

The `/v1/ai/chat/stream/inference` endpoint, accessed via
`client.chat.stream_inference()`.

## Status: documented request, broken response

The official spec lists this operation but declares **no request body and no
parameters** — the shape below was recovered by probing production on
2026-12-14.

The endpoint currently returns HTTP 200 with an SSE error frame for every
payload, including a minimal valid one. It is not usable.

## Recovered request contract

Only two fields are required, both top-level:

```json
{
  "appId": "0346dfbd-84a9-4ce7-bc4e-1dac478c82e7",
  "query": "string"
}
```

Probe results:

| Payload | Result |
|---------|--------|
| `{}` | 422 — both `appId` and `query` reported missing |
| `{"query": "ping"}` | 422 — `appId` missing |
| `{"appId": ..., "query": "ping"}` | 200, but `event: error` |
| `+ "inference": true` | 200, but `event: error` |
| `+ "invoke_type": "default"` | 200, but `event: error` |
| Full completion payload (`model`, `name_of_model`, `tokens`, …) | 200, but `event: error` |

Model settings are **not** accepted on this endpoint. The validation errors
point at top-level keys (`loc: ["appId"]`), not at a nested body object as the
completion endpoint does.

## Observed failure

Every 200 response carries this frame and nothing else:

```
event: error
data: {"message": "Sorry Elysia encountered an internal error. Please resubmit
your prompt. If error persists please raise Service Now ticket ... with the details"}
```

`stream_inference()` raises `RuntimeError` when it sees an `event: error` frame,
rather than silently returning an empty answer.

## Usage

```python
from elysia_community_api import ElysiaClient

client = ElysiaClient()

# Raises RuntimeError while the endpoint is broken
client.chat.stream_inference(query="Hello")
```

## Open question for the Elysia team

The spec documents the operation without a schema and the endpoint returns an
internal error for valid input. Worth raising with `elysia-feedback@informa.com`:

1. What is the intended request shape and what does it do differently from
   `/v1/ai/chat/stream/completion`?
2. Is the internal error a deployment fault or a missing configuration?

## Related

- [Chat](chat.md) — the working completion endpoint
- [Spec](../spec.md)
