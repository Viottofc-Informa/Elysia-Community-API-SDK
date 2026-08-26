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
