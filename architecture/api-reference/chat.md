# Chat API

Chat completion and history endpoints.

## ChatService.complete()

Send a chat query and receive AI-generated response.

```python
response = client.chat.complete(
    query="Hello, how are you?",
    model=ModelProvider.AWS,
    name_of_model=SupportedModel.CLAUDE_SONNET_5_EU,
    response_language=SupportedLanguage.ENGLISH_US
)

print(response.answer)
```

With no arguments beyond `query`, the defaults match the official spec v2.0.0
(`eu.anthropic.claude-sonnet-5` on `aws`).

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| query | str | (required) | User prompt/question |
| model | ModelProvider | AWS | Model provider (azure/aws) |
| name_of_model | SupportedModel | CLAUDE_SONNET_5_EU | AI model to use |
| response_language | SupportedLanguage | ENGLISH_US | Output language |
| tokens | int | 40960 | Max tokens (>64) |
| chat_session | Optional[str] | None | Session UUID for context |
| collection_name | str | content_vectorstore | RAG collection |
| sources | Optional[List[str]] | None | Document sources |
| output_type | OutputType | MARKDOWN | Output format (markdown/html) |
| metadata | Optional[Dict] | None | Encrypted filter context |

### Returns

`ChatResponse` with:
- `answer`: str - AI-generated response
- `session_id`: Optional[str] - Session UUID

### Streaming

The API uses Server-Sent Events (SSE). The SDK parses the stream automatically and returns the final response.

**Example with RAG context:**

```python
response = client.chat.complete(
    query="Summarize the Q4 report",
    sources=["q4_report.pdf"],
    collection_name="financial-docs"
)
```

## ChatService.get_history()

Retrieve chat history for a session.

```python
history = client.chat.get_history(session_id="uuid-here")

for message in history.data:
    print(f"{message.role}: {message.content}")
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| session_id | str | Session UUID |
| created_by | Optional[str] | Owner filter accepted by the API |

### Returns

`ChatHistoryResponse` with:
- `data`: List[ChatHistoryMessage] - Conversation messages
- `message`: str - Status message
- `status`: str - HTTP status

## ChatService.get_conversation_brand()

Retrieve a conversation's brand context.

```python
result = client.chat.get_conversation_brand(
    user_id="user-uuid", session_id="uuid-here"
)
```

Returns the same `ChatHistoryResponse` shape as `get_history()`.

## ChatService.stream_inference()

Undocumented endpoint — the spec declares no request body. Requires only
`appId` and `query`. Currently returns an internal error for every payload; see
[Stream Inference](inference.md).

## Endpoint Reference

**Completion:** `POST /v1/ai/chat/stream/completion`

**History:** `GET /v1/ai/chat/session/{session_id}`

**Conversation brand:** `GET /v1/ai/chat/users/{user_id}/conversations/{session_id}/brand`

**Stream inference:** `POST /v1/ai/chat/stream/inference`
