# Chat API

Chat completion and history endpoints.

## ChatService.complete()

Send a chat query and receive AI-generated response.

```python
response = client.chat.complete(
    query="Hello, how are you?",
    model=ModelProvider.AZURE,
    name_of_model=SupportedModel.GPT_4O,
    response_language=SupportedLanguage.ENGLISH_US
)

print(response.answer)
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| query | str | (required) | User prompt/question |
| model | ModelProvider | AZURE | Model provider (azure/aws) |
| name_of_model | SupportedModel | GPT_4O | AI model to use |
| response_language | SupportedLanguage | ENGLISH_US | Output language |
| tokens | int | 41974 | Max tokens (>64) |
| chat_session | Optional[str] | None | Session UUID for context |
| collection_name | str | content_vectorstore | RAG collection |
| sources | Optional[List[str]] | None | Document sources |
| output_type | str | markdown | Output format |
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

### Returns

`ChatHistoryResponse` with:
- `data`: List[ChatHistoryMessage] - Conversation messages
- `message`: str - Status message
- `status`: str - HTTP status

## Endpoint Reference

**Completion:** `POST /v1/ai/chat/stream/completion`

**History:** `GET /v1/ai/chat/session/{session_id}`
