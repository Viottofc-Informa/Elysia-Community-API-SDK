# Elysia Community API SDK - Change Log

Following OKF convention.

## 2026-08-26

**SDK v0.1.0 - Production Tested**

### Implemented

- **Authentication Module** (`auth.py`)
  - AWS Cognito OAuth2 client credentials flow
  - Token caching and management
  - Automatic token refresh on expiry

- **Chat Service** (`chat.py`)
  - Streaming chat completion with SSE parsing
  - Chat history retrieval
  - Multi-model support (GPT-4o, Claude, DeepSeek)
  - Multi-language support (11 languages)
  - Context-aware with sources and collections

- **Content Service** (`content.py`)
  - Signed URL generation for S3 uploads
  - File upload to S3
  - File listing with prefix filtering
  - File deletion
  - Document ingestion for RAG

- **Utilities Service** (`utilities.py`)
  - Metadata filter encryption

- **Models** (`models.py`)
  - 11 SupportedLanguage enum values
  - 2 ModelProvider enums (azure, aws)
  - 13 SupportedModel enums
  - 6 dataclasses for API contracts

- **Client** (`client.py`)
  - Unified ElysiaClient interface
  - Automatic service initialization
  - Environment configuration support

### Tested with Production Credentials

**Environment:** https://api.ai.informa.com  
**Cognito:** https://idp.ai.informa.com

**Results:**
- ✅ 7/10 integration tests passed
- ✅ All chat functionality working
- ⚠️ Content/Utilities endpoints need app permissions

**Working:**
1. Authentication - Token 845 chars obtained
2. Basic chat completion - "2+2 = 4"
3. Model selection - GPT-4o responding
4. Language support - English (UK/US)
5. Chat with sources - Working (files must exist)
6. Session persistence - Working

**Needs Investigation:**
- Encrypt filter returns empty (may be expected)
- Content signed URL returns 422
- List files returns 400

### Known Limitations

- SSL verification disabled for corporate environment (needs proper cert config)
- Content endpoints may require specific app permissions
- Session IDs not always returned (API behavior)

### Next Steps

- Configure corporate SSL certificates
- Investigate content API permissions with Elysia team
- Add retry logic for transient failures
- Create production deployment guide

## 2026-09-04

**Image Generation Capabilities — Tested and Documented**

- ✅ **SVG generation via Chat API**: GPT-5 and GPT-4o generate valid, high-quality
  SVGs inline (logos, icons, charts, diagrams, badges). Extracted with regex,
  saved as `.svg` files. Works programmatically with the existing SDK.
- ❌ **Bitmap (PNG/JPG) generation via API**: NOT available. The Elysia Image
  Generator app uses "GPT Image 1.5" but is UI-only (App Store → Launch App).
  All 15+ probed API endpoints return 404. Models confirm no programmatic access.
- 📄 Report: `IMAGE_GENERATION_REPORT.md` with full findings, SVG examples,
  prompt patterns, and code snippets for SVG extraction.
- 🔧 Scripts: `test_image_generation.py` (v1 probe), `test_image_generation_v2.py`
  (v2 deep probe + SVG saver)

## 2026-12-14

**Model catalogue re-verified against production API — `SupportedModel` enum is stale**

- Probed `POST /v1/ai/chat/stream/completion` in production with an invalid
  `name_of_model`; the 422 response enumerates the current valid enum.
- API now accepts exactly 8 models: `gpt-4o`, `gpt-5.4`, `gpt-5.4-mini`,
  `us.anthropic.claude-sonnet-4-6`, `eu.anthropic.claude-sonnet-4-6`,
  `us.anthropic.claude-sonnet-5`, `eu.anthropic.claude-sonnet-5`,
  `DeepSeek-V4-Pro`. Provider enum unchanged (`azure` | `aws`).
- `gpt-4o` is listed in the enum but rejected at runtime by a model-level
  validator (422 `value_error`) — it is effectively unusable.
- Removed since 2026-08-26: `gpt-5`, `gpt-5-mini`, all Claude 3.7 / Sonnet 4 /
  Sonnet 4.5 IDs, `DeepSeek-V4-Flash`. Added: `gpt-5.4`, `gpt-5.4-mini`,
  `DeepSeek-V4-Pro`.
- Provider (`azure` vs `aws`) makes no difference to which models are accepted;
  both routed to the same backends and produced equivalent answers.
- Scripts: `.tmp/probe_enum_list.py` (authoritative enum dump),
  `.tmp/probe_output.py` (per-model output capture). Raw results in
  `.tmp/model_output.json`.
- Fix needed: `src/elysia_community_api/models.py` `SupportedModel` still lists
  the old set and must be resynced.

**SDK v0.2.0 — Resynced to the official spec v2.0.0**

Source of truth: <https://api.ai.informa.com/v1/ai/docs> (ReDoc) → the spec at
`/v1/ai/doc_openapi.json`, OpenAPI 3.1.0, `info.version = v2.0.0`.

### Fixed

- **Broken default.** `chat.complete()` defaulted to `name_of_model=gpt-4o`,
  which the API rejects at runtime — calling it with only a `query` returned 422.
  Default is now `eu.anthropic.claude-sonnet-5`, matching the spec. Verified
  against production: `complete(query="17*23=?")` → `391`.
- `SupportedModel` resynced to the spec's 8 values; `GPT_5`, `GPT_5_MINI`,
  all Claude 3.7 / Sonnet 4 / Sonnet 4.5 IDs and `DEEPSEEK_V4_FLASH` removed.
- Defaults aligned to the spec: `model` `azure` → `aws`, `tokens` `41974` →
  `40960`, `output_type` `str` → `OutputType` enum.
- Added `OutputType` (markdown/html). (`InvokeType` was also added here and then
  removed in the same day's review pass — it backs no call path; see below.)

### Added — full endpoint coverage (7 → 41 operations)

- `chat.get_conversation_brand()` and optional `created_by` on `get_history()`.
- `content.get_widget_config()`.
- `chat.stream_inference()` — undocumented endpoint; see below.
- `admin_brands.py` — `AdminBrandsService`, 14 operations (brands, inference
  config, node prompts).
- `admin_widget.py` — `AdminWidgetService`, 17 operations (per-brand features,
  branding, auth config, global feature catalogue).
- `_http.py` — shared `request_json()` helper with a timeout. New modules only;
  the pre-existing services were left untouched.

### Contract test — so this cannot silently drift again

- `tests/fixtures/elysia_openapi.json` — committed copy of the official spec.
- `tests/test_contract.py` — compares enums, defaults and route coverage against
  it **offline**. Verified to fail when the fixture is mutated.
- `tools/check_spec_drift.py` — fetches the live spec and reports drift;
  `--update` refreshes the fixture. Run monthly.

### Investigated — `/v1/ai/chat/stream/inference`

The spec lists this operation with no request body schema. Probing production
recovered the contract: only `appId` and `query` are required, top-level. Model
settings are ignored. However it responds 200 with an SSE `event: error` frame
("Elysia encountered an internal error") for every payload, including a minimal
valid one. The SDK implements the recovered contract and raises `RuntimeError`
on that error event. Documented in `architecture/api-reference/inference.md`;
worth raising with the Elysia team.

### Tests

89 unit tests pass (was 34). 41/41 spec operations covered by the route map.

### Untested against production

The 31 `admin/*` operations have unit tests with mocked requests only. They
mutate live brand and widget configuration, so they were deliberately not
exercised. The current `client_secret` may also lack the required scope (403).

**Validated against the runtime — all 41 routes.** Method: read-only GETs for
the read routes, and an **empty body** for the destructive ones. An empty body
can never satisfy a required field, so those calls always return 422 and mutate
nothing.

Results:

- ✅ **All 23 write routes** return 422 and list exactly the required fields the
  spec declares — route, auth, and every field name confirmed against the
  runtime. SDK request shapes are proven correct.
- ✅ UUID path params confirmed: `{id}` and `{feature_id}` must be real UUIDs.
- ❌ **All admin routes return 500** — reads and writes alike. The writes pass
  Pydantic validation first, so the handlers fail afterwards.

The 500 is structural, not a lookup or permission failure:

- A bogus app_id also returns 500 where a missing brand would be 404 (as it is
  on the chat routes).
- A malformed app_id returns 422, so UUID validation runs.
- `/v1/ai/admin/widget/features` needs no app_id and still returns 500.
- The same token works on non-admin routes. Not a 403, so not a scope rejection.

Raised with the Elysia team. Scripts: `.tmp/probe_admin_runtime.py`,
`.tmp/probe_admin_500.py`, `.tmp/validate_sdk_methods.py`; raw results in
`.tmp/admin_runtime_validation.json`.

### SDK methods driven against the runtime

All 23 non-destructive admin SDK methods were called against production with a
sentinel app_id (`00000000-…`) and a sentinel actor, so nothing real could be
touched. Result: **0 route misses** — every method reached its intended route.

- 3 returned 422, proving the validator ran (and that `template` has a
  min-length rule beyond being required).
- 20 returned the admin 500.

No 404 from any method, so every URL and HTTP method the SDK builds is correct.

### Also corrected

- **`content.list_files` 400** was previously recorded as "may need app
  permissions". The real message is *"Missing S3 configuration in app metadata"* —
  an app configuration gap, not a permissions or SDK problem.

### Documentation pass after a zero-context review

A fresh-context reviewer (EGM Goldfish protocol) compared this document set
against the code and found 16 issues: 1 blocker, 6 major, 9 minor. All were
verified against the repository before acting; all 16 were real.

- **Blocker:** the README Quick Start called `SupportedLanguage.ENGLISH_US`
  without importing it — the documented entry point raised `NameError`. Fixed;
  found by copying it, not by reading it.
- **Removed `InvokeType`.** The spec defines that enum but no operation in it
  references one, and no SDK call could send it. It was exported, tested and
  documented as if usable. Deleted rather than documented — a facade with no
  call path is worse than nothing.
- **Contract test was one-directional.** It asserted the spec ⊆ SDK routes but
  never the reverse, so an invented or mistyped route would pass forever. Added
  the reverse assertion; verified it fails on an injected bogus route.
- Also: `spec.md` told you to use `gpt-4o`/`gpt-5` for SVG generation 24 lines
  after declaring both unusable; `admin_widget.md` examples passed slugs
  (`feat-1`) where its own text requires UUIDs; auth params documented as a form
  body but sent in the query string; README listed 5 endpoints against 41;
  admin services absent from both architecture diagrams; test counts stated as
  both 34 and 89.

### Found while reviewing the change itself

- **`complete()` swallowed the API's error message.** When the stream carried
  `event: error` — the frame the API uses to explain a failure — the parser
  skipped it and raised only *"final_response event was not found"*, discarding
  the actual reason. `_parse_sse_response` now surfaces the error frame's
  message before falling back to the generic one. Regression test added.

### Standards review follow-up

A second reviewer checked the diff against the workspace's documented rules.
Nothing blocked merge; three findings were fixed.

- **`tools/check_spec_drift.py` had no test.** The workspace layout requires
  `tests/test_<tool>.py` and pytest for tool-layer logic. Added
  `tests/test_check_spec_drift.py` — 16 tests over the pure logic (`report()`,
  `operation_keys()`), no network. Verified they fail when the tool is mutated.
- **`tests/` reached into `tools/` via `sys.path.insert`.** Removed: `tools` is
  now on `pythonpath` in `pyproject.toml`, so the import is ordinary. The tool
  still runs standalone as a CLI.
- **Imports inside function bodies** in `test_contract.py` moved to the top.

Not changed: `print()` in `check_spec_drift.py`. It is a CLI whose report *is*
its stdout; `logging` would break the interface. The rule targets operational
code, and every `src/` module does use `logging`.

### Non-production is not reachable

Asked whether `/v1/ai/admin/*` fails only in production, so the question could
be narrowed. It could not be answered:

| Environment | Token |
|-------------|-------|
| `idp.dev.ai.informa.com` | `400 {"error":"invalid_client"}` |
| `idp.dev.ai.informa.com` (stage api) | `400 {"error":"invalid_client"}` |
| `idp.ai.informa.com` (control) | OK, 845 chars |

The production credential is not registered in non-prod, so dev and stage
cannot be tested without separate credentials. The 500 remains unattributed:
it may be production-only, or it may never have worked anywhere.

**Two facts about the auth call, found while probing:**

- `Content-Type: application/x-www-form-urlencoded` is **required**. Without it
  Cognito returns **415** — even with correct credentials and correct query
  parameters. Both probe attempts failed this way before the header was added.
- Environments reject each other's credentials outright. A prod `client_id`
  against dev gives `invalid_client`, not a scope or permission error.

Both are now recorded in `architecture/spec.md` and
`architecture/api-reference/auth.md`. An earlier draft of those edits had
dropped the Content-Type header; it is restored.

Script: `.tmp/probe_dev.py`.

### OKF v0.2 review

Ran `tools/okf_validator.py` and the workspace checklist against `architecture/`.

- Added full frontmatter to the three new reference docs
  (`admin_brands.md`, `admin_widget.md`, `inference.md`): required `type`,
  `generated.by`, `generated.at`, plus `title`, `description`, `resource`,
  `tags`, `status` and — because all three describe live API behaviour —
  `stale_after`. Each also gained an `## Overview` section.
- **Validator scope gap:** `okf_validator.py:300` globs `architecture/*.md`
  non-recursively, so `architecture/api-reference/` is never validated. All
  seven files there escape the check, including the three added above.
- **Validator warning is a false positive.** It reports *"'generated' deve ser
  dict { by, at }, nao string simples"* for `concept.md`, `design.md` and
  `spec.md`. Those files use the flow-style mapping from the checklist template
  verbatim, and PyYAML is not installed, so the validator falls back to its
  simple line parser which cannot read inline mappings. Reproduced on a
  synthetic doc built from the template. The documents are correct; the tool
  misreports when dependency-free.
- Left `design.md` as is: it opens with `## Architecture Overview`, which serves
  the Overview role. Adding a second `## Overview` heading to silence a warning
  would duplicate it.
- **Not changed, worth noting:** the four pre-existing `api-reference/` docs
  (`auth.md`, `chat.md`, `content.md`, `utilities.md`) have no frontmatter at
  all — they predate the convention within this folder.
