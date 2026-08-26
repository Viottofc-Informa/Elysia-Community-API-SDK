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
timestamp: '2026-08-26T12:00:00Z'
---

## Architecture Overview

The SDK follows a **service-oriented architecture** with a central client that exposes specialized services.

```
ElysiaClient
├── ChatService
├── ContentService
├── UtilitiesService
└── CognitoAuth (shared)
```

## Design Decisions

### 1. Service Decomposition

**Decision:** Split functionality into separate service classes (ChatService, ContentService, UtilitiesService).

**Rationale:**
- Clear separation of concerns
- Each service can be tested independently
- Easy to extend with new endpoints

**Alternatives Rejected:**
- Single monolithic client class (too large, violates SRP)
- Pure functional approach (harder to manage stateful auth)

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

## Testing Strategy

- Unit tests with mocked HTTP responses
- Fixtures for sample API responses
- No external dependencies in test suite

## Related

- [Concept](concept.md)
- [Spec](spec.md)
