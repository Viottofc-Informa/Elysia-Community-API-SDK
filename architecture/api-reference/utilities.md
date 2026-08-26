# Utilities API

Helper utilities for the Elysia API.

## UtilitiesService.encrypt_filter()

Encrypt metadata filter for secure RAG context filtering.

```python
filter_data = {
    "category": "Financial",
    "author": "john.doe",
    "tags": ["urgent", "quarterly"],
    "regions": ["US", "EU"]
}

encrypted = client.utilities.encrypt_filter(filter_data)

# Use in chat completion
response = client.chat.complete(
    query="Find financial reports",
    metadata={"context": encrypted}
)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| filter_data | Dict[str, Any] | Filter criteria to encrypt |

### Supported Filter Fields

- `title`: str
- `category`: str
- `author`: str
- `tags`: List[str]
- `regions`: List[str]
- `accessGroups`: List[str]
- Any custom metadata fields

### Returns

`str` - Encrypted filter string for use in metadata context

### Why Encryption?

Encrypted filters allow:
- Secure filtering without exposing filter criteria
- Client-specific encryption keys
- Metadata privacy in API requests

## Endpoint Reference

**Encrypt Filter:** `POST /v1/ai/encrypt-filter`
