#!/usr/bin/env python3
"""
Example: Upload and Ingest Documents

Demonstrates the full workflow: get signed URL, upload to S3, and ingest.
"""
import time
from pathlib import Path
from elysia_community_api import ElysiaClient


def main():
    print("Initializing Elysia Client...")
    client = ElysiaClient()

    # Configuration
    file_path = Path("./sample-document.pdf")
    content_id = "doc-sample-001"
    title = "Sample Document"
    collection = "my-documents"
    user_email = "user@example.com"  # For ingestion notification

    if not file_path.exists():
        print(f"Error: File not found: {file_path}")
        print("Please create a sample file or update the path")
        return

    # Step 1: Get signed URL for upload
    print(f"\n1. Getting signed URL for: {content_id}")
    upload_info = client.content.get_signed_url(
        content_id=content_id,
        title=title,
        collection_name=collection
    )
    print(f"   Signed URL obtained")
    print(f"   S3 Key: {upload_info.s3_key}")

    # Step 2: Upload file to S3
    print(f"\n2. Uploading file to S3...")
    success = client.content.upload_file(
        signed_url=upload_info.signed_url,
        file_path=str(file_path)
    )
    print(f"   Upload successful: {success}")

    # Step 3: Start ingestion
    print(f"\n3. Starting document ingestion...")
    success = client.content.ingest(
        file_name=upload_info.s3_key,
        collection_name=collection,
        user_email=user_email
    )
    print(f"   Ingestion initiated: {success}")
    print(f"   Notification will be sent to: {user_email}")

    # Step 4: List files in collection
    print(f"\n4. Files in collection '{collection}':")
    files = client.content.list_files(collection_name=collection)
    for file in files:
        print(f"   - {file}")


if __name__ == "__main__":
    main()
