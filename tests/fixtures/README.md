# Test fixtures

## `elysia_openapi.json`

The official Elysia OpenAPI spec, downloaded from
`https://api.ai.informa.com/v1/ai/doc_openapi.json` (the spec behind
<https://api.ai.informa.com/v1/ai/docs>).

- OpenAPI `3.1.0`, `info.version = v2.0.0`
- Downloaded: 2026-12-14
- Contains no credentials; the only email in it is the public
  `elysia-feedback@informa.com` contact address.

It is committed so `tests/test_contract.py` can compare the SDK against the
official contract offline, with no network access.

**Refresh it** with:

```bash
uv run python tools/check_spec_drift.py --update
```

Then run `pytest tests/test_contract.py` — it will tell you exactly which enums
or defaults drifted.
