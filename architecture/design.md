---
type: Architecture
title: Elysia Community API SDK Design
description: Architecture decisions and design patterns used in the SDK
resource: elysia-community-api/architecture/design.md
tags:
  - elysia
  - sdk
  - architecture
  - design
generated: { by: "human:viottof", at: '2026-08-26T12:00:00Z' }
status: stable
---

## Architecture Overview

The SDK follows a **service-oriented architecture** with a central client that exposes specialized services.

```
ElysiaClient
├── ChatService            # chat completion, history, inference
├── ContentService         # upload, files, ingestion, widget config
├── UtilitiesService       # encrypt filter
├── AdminBrandsService     # brands, inference config, node prompts
├── AdminWidgetService     # widget features, branding, auth config
└── CognitoAuth (shared)
```

## Design Decisions

### 1. Service Decomposition

**Decision:** Split functionality into separate service classes — ChatService,
ContentService, UtilitiesService, AdminBrandsService, AdminWidgetService.

**Rationale:**
- Clear separation of concerns
- Each service can be tested independently
- Easy to extend with new endpoints

Admin is split into two classes rather than one: 31 operations in a single file
would run past 600 lines, and brands (inference config, prompts) and widget
(features, branding, auth) are separate concerns with separate lifecycles.

**Alternatives Rejected:**
- Single monolithic client class (too large, violates SRP)
- Pure functional approach (harder to manage stateful auth)
- One `AdminService` for all 31 admin operations (file too large, two unrelated
  concerns in one class)

### 1a. HTTP Layer

**Decision:** A shared `_http.request_json()` helper for the admin services.
The four older services keep their inline `requests` calls.

**Rationale:**
- The helper centralises the auth header, `raise_for_status()`, and — new —
  a request timeout. The older services pass no timeout at all, so a stalled
  call can hang forever.
- Refactoring the four working, tested services onto the helper would touch code
  unrelated to this change for no behavioural gain.

**Trade-off accepted:** two request styles coexist. New code uses the helper;
the older services are left as they are.

### 2. Authentication Handling

**Decision:** CognitoAuth manages OAuth2 flow and token caching transparently.

**Rationale:**
- Users don't need to manually handle tokens
- Automatic token reuse until explicit clear
- Follows OAuth2 client credentials best practices

**Token Lifecycle:**
- Token obtained on first API call
- Cached in memory for session duration
- Can be cleared with `client.auth.clear_token()`

### 3. Environment Configuration

**Decision:** Use environment variables via python-dotenv, with optional constructor overrides.

**Rationale:**
- 12-Factor App compliance
- Easy deployment across environments
- Credentials never in code

**Required Variables:**
```bash
ELYSIA_HOSTNAME
ELYSIA_COGNITO_DOMAIN
ELYSIA_APP_ID
ELYSIA_CLIENT_ID
ELYSIA_CLIENT_SECRET
```

### 4. Type Safety

**Decision:** Comprehensive type hints using dataclasses for all models.

**Rationale:**
- IDE autocomplete and documentation
- Runtime validation with dataclasses
- Self-documenting code

### 5. Error Handling

**Decision:** Let HTTP errors propagate as `requests.HTTPError`, wrap parsing errors as `RuntimeError`.

**Rationale:**
- HTTP errors contain useful response details
- Custom error classes add complexity without benefit
- Users familiar with requests library

## Dependencies

| Package | Purpose | Version |
|---------|---------|---------|
| requests | HTTP client | >=2.32.0 |
| python-dotenv | Environment loading | >=1.0.0 |
| pytest | Testing | dev |
| pytest-mock | Test mocking helpers | dev |
| responses | HTTP response stubbing | dev |

## Testing Strategy

- Unit tests with mocked HTTP responses
- Fixtures for sample API responses
- Unit tests need no network and no credentials
- `tests/test_integration.py` is the exception: it needs `credentials.env` and
  calls production. It is skipped when that file is absent.

### 6. Image Generation — Design Decision

**Decision:** Do NOT add an ImageService to the SDK. Use the existing ChatService
with SVG extraction utilities instead.

**Rationale:**
- Elysia has NO image API endpoints — all 15+ probed URL patterns return 404
- The Image Generator App is UI-only (Elysia App Store), not accessible via API
- Chat models (GPT-5.4, Claude Sonnet 5) generate inline SVG code that can be
  extracted with simple regex — this IS the programmatic image capability
- Adding a separate service for SVG parsing would be over-engineering a non-existent API

**SVG Workflow:**
```
ChatService.complete("Generate X as SVG") → ChatResponse.answer → regex extract → .svg file
```

**Bitmap (PNG/JPG):** Not feasible programmatically. The only path is the Elysia
Image Generator web UI (GPT Image 1.5 model). If Elysia later exposes a
`/v1/ai/image-generator/*` endpoint, this decision should be revisited.

**Reference:** [IMAGE_GENERATION_REPORT.md](../IMAGE_GENERATION_REPORT.md) (2026-09-04)

## Related

- [Concept](concept.md)
- [Spec](spec.md)
