---
type: Reference
title: Admin Widget API
description: Widget feature, branding and auth configuration administration across 17 operations, accessed via client.admin_widget.
resource: src/elysia_community_api/admin_widget.py
tags:
  - elysia
  - api
  - admin
  - widget
generated:
  by: "claude-code/v2.1"
  at: '2026-12-14T11:52:46-03:00'
status: stable
stale_after: '2027-06-14'
---

## Overview

Widget features, branding and auth configuration — 17 operations under
`/v1/ai/admin/brands/{app_id}/widget/*` and `/v1/ai/admin/widget/features`,
accessed via `client.admin_widget`.

> **Warning:** these endpoints change live widget configuration in production.
> `update_*` and `delete_*` mutate or deactivate real resources.
>
> **Validated against production on 2026-12-14 — but every route returns 500.**
> See [Deployment status](#deployment-status).

## Deployment status

All 17 routes were validated against production without mutating anything:
writes were probed with an **empty body**, which always returns 422, and the 500
on the reads matches the failure across all of `/v1/ai/admin/*`. Full analysis in
[Admin Brands § Deployment status](admin_brands.md#deployment-status).

Confirmed required fields, straight from the runtime's own validation errors:

| Route | Required |
|-------|----------|
| `enable_brand_feature` | `created_by` |
| `disable_brand_feature` | `deleted_by` |
| `create_branding` | `branding_name`, `created_by` |
| `update_branding` | `updated_by` |
| `delete_branding` | `deleted_by` |
| `create_auth_config` | `type`, `brand_auth_cookie`, `widget_auth_cookie`, `api_url`, `created_by` |
| `update_auth_config` | `updated_by` |
| `delete_auth_config` | `deleted_by` |
| `create_feature` | `feature_key`, `feature_name`, `created_by` |
| `update_feature` | `updated_by` |
| `delete_feature` | `deleted_by` |

These match the spec exactly, so the SDK's request shapes are correct.

The runtime also revealed that `{id}` in the auth-config route and
`{feature_id}` in the global-feature routes must be **valid UUIDs** — a
non-UUID path segment returns:

```json
{"type": "uuid_parsing", "loc": ["path", "id"],
 "msg": "Input should be a valid UUID, invalid character: found `p` at 1"}
```

The SDK sends path segments verbatim, so callers must pass real UUIDs, not
slugs or names.

## Per-brand features

```python
client.admin_widget.list_brand_features(app_id="0346dfbd-...")

client.admin_widget.enable_brand_feature(
    app_id="0346dfbd-...", feature_id="7c9e6679-7425-40de-944b-e07fc1f90ae7", created_by="admin@example.com"
)

client.admin_widget.disable_brand_feature(
    app_id="0346dfbd-...", feature_id="7c9e6679-7425-40de-944b-e07fc1f90ae7", deleted_by="admin@example.com"
)
```

## Branding

```python
client.admin_widget.create_branding(
    app_id="0346dfbd-...",
    branding_name="Default look",
    created_by="admin@example.com",
    header_title="Ask Elysia",
    widget_width="400px",
)

client.admin_widget.get_branding(app_id="0346dfbd-...")

client.admin_widget.update_branding(
    app_id="0346dfbd-...",
    updated_by="admin@example.com",
    welcome_message="How can I help?",
)

client.admin_widget.delete_branding(app_id="0346dfbd-...", deleted_by="admin@example.com")
```

`branding_name` and `created_by` are required on create. Optional fields for
create and update: `header_title`, `welcome_message`, `input_placeholder`,
`disclaimer`, `logo_url`, `body_background_image_url`, `header_gradient_start`,
`header_gradient_end`, `body_gradient_start`, `body_gradient_end`,
`widget_border_color`, `widget_width`, `widget_height`, `history_drawer_width`.

## Auth config

```python
client.admin_widget.create_auth_config(
    app_id="0346dfbd-...",
    type_="cookie",
    brand_auth_cookie="brand_token",
    widget_auth_cookie="widget_token",
    api_url="https://example.com/auth",
    created_by="admin@example.com",
    http_method="POST",
)

client.admin_widget.list_auth_configs(app_id="0346dfbd-...")
client.admin_widget.get_auth_config(app_id="0346dfbd-...", config_id="3f2504e0-4f89-11d3-9a0c-0305e82c3301")

client.admin_widget.update_auth_config(
    app_id="0346dfbd-...",
    config_id="3f2504e0-4f89-11d3-9a0c-0305e82c3301",
    updated_by="admin@example.com",
    api_url="https://example.com/auth-v2",
)

client.admin_widget.delete_auth_config(
    app_id="0346dfbd-...", config_id="3f2504e0-4f89-11d3-9a0c-0305e82c3301", deleted_by="admin@example.com"
)
```

The API field is `type`, which is a Python keyword, so the SDK parameter is
named `type_` and mapped to `type` in the request body.

## Global feature catalogue

```python
client.admin_widget.list_features(limit=10, offset=0, include_deleted=False)

client.admin_widget.create_feature(
    feature_key="file_upload",
    feature_name="File Upload",
    created_by="admin@example.com",
    description="Let users attach documents",
)

client.admin_widget.get_feature(feature_id="7c9e6679-7425-40de-944b-e07fc1f90ae7")

client.admin_widget.update_feature(
    feature_id="7c9e6679-7425-40de-944b-e07fc1f90ae7", updated_by="admin@example.com", feature_name="Uploads"
)

client.admin_widget.delete_feature(feature_id="7c9e6679-7425-40de-944b-e07fc1f90ae7", deleted_by="admin@example.com")
```

`list_features` returns a different shape from `list_brand_features`: it is
paginated (`limit`, `offset`, `include_deleted`) because it spans all brands.

## Endpoints

| Method | Path | SDK method |
|--------|------|-----------|
| GET | `/v1/ai/admin/brands/{app_id}/widget/features` | `list_brand_features` |
| POST | `/v1/ai/admin/brands/{app_id}/widget/features/{feature_id}` | `enable_brand_feature` |
| DELETE | `/v1/ai/admin/brands/{app_id}/widget/features/{feature_id}` | `disable_brand_feature` |
| POST | `/v1/ai/admin/brands/{app_id}/widget/branding` | `create_branding` |
| GET | `/v1/ai/admin/brands/{app_id}/widget/branding` | `get_branding` |
| PUT | `/v1/ai/admin/brands/{app_id}/widget/branding` | `update_branding` |
| DELETE | `/v1/ai/admin/brands/{app_id}/widget/branding` | `delete_branding` |
| POST | `/v1/ai/admin/brands/{app_id}/widget/auth-config` | `create_auth_config` |
| GET | `/v1/ai/admin/brands/{app_id}/widget/auth-config` | `list_auth_configs` |
| GET | `/v1/ai/admin/brands/{app_id}/widget/auth-config/{id}` | `get_auth_config` |
| PUT | `/v1/ai/admin/brands/{app_id}/widget/auth-config/{id}` | `update_auth_config` |
| DELETE | `/v1/ai/admin/brands/{app_id}/widget/auth-config/{id}` | `delete_auth_config` |
| GET | `/v1/ai/admin/widget/features` | `list_features` |
| POST | `/v1/ai/admin/widget/features` | `create_feature` |
| GET | `/v1/ai/admin/widget/features/{feature_id}` | `get_feature` |
| PUT | `/v1/ai/admin/widget/features/{feature_id}` | `update_feature` |
| DELETE | `/v1/ai/admin/widget/features/{feature_id}` | `delete_feature` |

## Related

- [Admin Brands](admin_brands.md)
- [Spec](../spec.md)
