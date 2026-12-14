# Content API

Document upload, management, and ingestion for RAG.

## ContentService.get_signed_url()

Get S3 signed URL for direct file upload.

```python
upload_info = client.content.get_signed_url(
    content_id="unique-doc-id",
    title="Document Title",
    collection_name="my-collection"
)

print(upload_info.signed_url)
print(upload_info.s3_key)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| content_id | str | Unique ID within collection |
| title | str | Display title |
| collection_name | Optional[str] | Target collection |

### Returns

`ContentUploadResponse` with:
- `signed_url`: str - Pre-signed S3 URL
- `s3_key`: str - S3 object key

## ContentService.upload_file()

Upload file to S3 using signed URL.

```python
client.content.upload_file(
    signed_url=upload_info.signed_url,
    file_path="./document.pdf"
)
```

## ContentService.list_files()

List files in S3 bucket.

```python
files = client.content.list_files(
    prefix="documents/",
    collection_name="my-collection"
)

for file in files:
    print(file)
```

## ContentService.delete_files()

Delete files from S3.

```python
client.content.delete_files(
    file_paths=["doc1.pdf", "doc2.pdf"],
    collection_name="my-collection"
)
```

## ContentService.ingest()

Start document ingestion for RAG indexing.

```python
client.content.ingest(
    file_name="uploaded-document.pdf",
    collection_name="my-collection",
    user_email="admin@example.com"  # Optional
)
```

The ingestion process:
1. Fetches file from S3
2. Chunks document
3. Creates embeddings
4. Stores in vector database
5. Sends email notification on completion

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| file_name | str | S3 key of file to process |
| collection_name | Optional[str] | Target collection |
| user_email | Optional[str] | Notification email |

## ContentService.get_widget_config()

Fetch the widget configuration for this app.

```python
config = client.content.get_widget_config(
    metadata={"context": {"page": "home"}}
)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| metadata | Dict[str, Any] | Widget initialisation metadata |

`metadata` **must** contain a `context` key — the API's `WidgetInitMetadata`
requires it. The SDK wraps your dict as `{"metadata": ...}`, so pass the inner
value only.

## Endpoint Reference

- Signed URL: `POST /v1/ai/content/url`
- List Files: `GET /v1/ai/content/apps/{app_id}/files`
- Delete Files: `POST /v1/ai/content/apps/{app_id}/delete/files`
- Widget Config: `POST /v1/ai/content/widget/config/{app_id}`
- Ingest: `POST /v1/ai-ingestion/process-documents`
