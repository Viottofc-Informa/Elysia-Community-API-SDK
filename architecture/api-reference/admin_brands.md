---
type: Reference
title: Admin Brands API
description: Brand registration, inference configuration and node prompt administration, 14 operations under /v1/ai/admin/brands.
resource: src/elysia_community_api/admin_brands.py
tags:
  - elysia
  - api
  - admin
  - brands
generated:
  by: "claude-code/v2.1"
  at: '2026-12-14T11:52:46-03:00'
status: stable
stale_after: '2027-06-14'
---

## Overview

Brand registration, inference configuration and node prompts.
14 operations under `/v1/ai/admin/brands/*`, accessed via `client.admin_brands`.

> **Warning:** these endpoints change live brand configuration in production.
> `update_*` and `delete_*` mutate or deactivate real resources.
>
> **Validated against production on 2026-12-14 — but every route returns 500.**
> See [Deployment status](#deployment-status).

## Deployment status

All 14 routes were validated against production without mutating anything:
writes were probed with an **empty body**, which can never satisfy a required
field and therefore always returns 422.

| Check | Result |
|-------|--------|
| Route exists | ✅ all 14 |
| Auth accepted | ✅ validation runs, so auth passed |
| Field names match the spec | ✅ all confirmed exactly |
| Handler works | ❌ **every route returns 500** |

Confirmed required fields, straight from the runtime's own validation errors:

| Route | Required |
|-------|----------|
| `register_brand` | `brand_name`, `s3_raw_prefix`, `s3_processed_prefix`, `knowledge_base_id`, `kb_region`, `supported_formats`, `md_template`, `alert_from_email`, `alert_to_email`, `success_email_template`, `failure_email_template`, `created_by` |
| `update_brand` | `updated_by` |
| `deactivate_brand` | `deleted_by` |
| `create_inference_config` | `graph`, `created_by` |
| `update_inference_config` | `graph`, `updated_by` |
| `delete_inference_config` | `deleted_by` |
| `create_prompt` | `template`, `created_by` |
| `update_prompt` | `template`, `updated_by` |
| `delete_prompt` | `deleted_by` |

These match the spec exactly, so the SDK's request shapes are correct.

### The 500 is structural, not a lookup failure

Every admin GET returns:

```json
{"status": "error", "message": "There was an error retrieving brands", "data": {}}
```

Evidence that this is not about the app, the brand or permissions:

- A **bogus** app_id (`00000000-…`) also returns 500 — a missing brand would be
  a 404, as it is on the chat routes.
- A **malformed** app_id returns 422, so the UUID validation runs first.
- `/v1/ai/admin/widget/features` needs no app_id at all and still returns 500.
- The same token works fine on non-admin routes (`/v1/ai/chat/session/…` → 404,
  `/v1/ai/content/apps/…/files` → 400 with a real message).

So the failure is inside the admin handlers, after validation. It is not an HTTP
403, so it is not a scope/permission rejection either.

### For the Elysia team

1. Is `/v1/ai/admin/*` deployed and functional in production?
2. Does this app_id need to be registered as a brand before its admin routes work?
3. Are these routes reserved for an operator role the `client_credentials` token
   does not carry — and if so, should that be a 403 rather than a 500?

## Brand lifecycle

```python
# Register
client.admin_brands.register_brand(
    brand_name="My Brand",
    s3_raw_prefix="raw/",
    s3_processed_prefix="processed/",
    knowledge_base_id="kb-123",
    kb_region="eu-west-1",
    supported_formats=["pdf", "docx"],
    md_template="template body",
    alert_from_email="alerts@example.com",
    alert_to_email="owner@example.com",
    success_email_template="ok body",
    failure_email_template="failure body",
    created_by="admin@example.com",
)

# Read
client.admin_brands.list_brands(status="active", limit=20, offset=0)
client.admin_brands.get_brand(app_id="0346dfbd-...")

# Update — only the fields you pass are sent
client.admin_brands.update_brand(
    app_id="0346dfbd-...",
    updated_by="admin@example.com",
    brand_name="Renamed",
)

# Deactivate (DELETE with a body)
client.admin_brands.deactivate_brand(app_id="0346dfbd-...", deleted_by="admin@example.com")
```

`register_brand` accepts an optional `cognito_client_id`. It is omitted from the
request when not provided.

`update_brand` takes the mutable fields as keyword arguments: `brand_name`,
`s3_raw_prefix`, `s3_processed_prefix`, `knowledge_base_id`, `kb_region`,
`cognito_client_id`, `supported_formats`, `md_template`, `alert_from_email`,
`alert_to_email`, `success_email_template`, `failure_email_template`, `status`.
`updated_by` is always required by the API.

## Inference config

```python
client.admin_brands.create_inference_config(
    app_id="0346dfbd-...",
    graph={"nodes": [], "edges": []},
    created_by="admin@example.com",
    max_tokens=4096,
    temperature=0.2,
)

client.admin_brands.get_inference_config(app_id="0346dfbd-...")

client.admin_brands.update_inference_config(
    app_id="0346dfbd-...",
    graph={"nodes": [], "edges": []},
    updated_by="admin@example.com",
)

client.admin_brands.delete_inference_config(
    app_id="0346dfbd-...", deleted_by="admin@example.com"
)
```

`graph` and the actor field (`created_by` / `updated_by`) are required by the
API. Optional fields for create and update: `primary_model_name`,
`primary_model_provider`, `fallback_model_name`, `fallback_model_provider`,
`max_tokens`, `temperature`, `enable_guardrails`, `kb_number_of_results`,
`kb_rerank_model_name`, `kb_rerank_top_k`, `access_metadata_keys`,
`node_llm_overrides`.

## Node prompts

```python
client.admin_brands.list_prompts(app_id="0346dfbd-...")

client.admin_brands.create_prompt(
    app_id="0346dfbd-...",
    node_name="router",
    template="Classify the query: {query}",
    created_by="admin@example.com",
    variables={"query": "string"},
)

client.admin_brands.get_prompt(app_id="0346dfbd-...", node_name="router")

client.admin_brands.update_prompt(
    app_id="0346dfbd-...",
    node_name="router",
    template="Updated template",
    updated_by="admin@example.com",
)

client.admin_brands.delete_prompt(
    app_id="0346dfbd-...", node_name="router", deleted_by="admin@example.com"
)
```

## Endpoints

| Method | Path | SDK method |
|--------|------|-----------|
| POST | `/v1/ai/admin/brands` | `register_brand` |
| GET | `/v1/ai/admin/brands` | `list_brands` |
| GET | `/v1/ai/admin/brands/{app_id}` | `get_brand` |
| PUT | `/v1/ai/admin/brands/{app_id}` | `update_brand` |
| DELETE | `/v1/ai/admin/brands/{app_id}` | `deactivate_brand` |
| POST | `/v1/ai/admin/brands/{app_id}/inference-config` | `create_inference_config` |
| GET | `/v1/ai/admin/brands/{app_id}/inference-config` | `get_inference_config` |
| PUT | `/v1/ai/admin/brands/{app_id}/inference-config` | `update_inference_config` |
| DELETE | `/v1/ai/admin/brands/{app_id}/inference-config` | `delete_inference_config` |
| GET | `/v1/ai/admin/brands/{app_id}/prompts` | `list_prompts` |
| POST | `/v1/ai/admin/brands/{app_id}/prompts/{node_name}` | `create_prompt` |
| GET | `/v1/ai/admin/brands/{app_id}/prompts/{node_name}` | `get_prompt` |
| PUT | `/v1/ai/admin/brands/{app_id}/prompts/{node_name}` | `update_prompt` |
| DELETE | `/v1/ai/admin/brands/{app_id}/prompts/{node_name}` | `delete_prompt` |

## Related

- [Admin Widget](admin_widget.md)
- [Spec](../spec.md)
