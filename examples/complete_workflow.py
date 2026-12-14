#!/usr/bin/env python3
"""
Example: Complete Workflow

Demonstrates a full workflow:
1. Upload document with metadata
2. Ingest for indexing
3. Query using encrypted metadata filter
4. Chat completion with context
"""
from pathlib import Path
from elysia_community_api import (
    ElysiaClient,
    SupportedLanguage,
    SupportedModel,
    ModelProvider
)


def main():
    print("=" * 60)
    print("ELYSIA COMMUNITY API - COMPLETE WORKFLOW DEMO")
    print("=" * 60)

    # Initialize client
    print("\n[1/5] Initializing Elysia Client...")
    client = ElysiaClient()
    print("   ✓ Client initialized")

    # Configuration
    document_path = Path("./report.pdf")
    content_id = "financial-report-q4-2025"
    collection = "financial-reports"

    # Step 1: Upload document
    print(f"\n[2/5] Uploading document: {content_id}")
    if document_path.exists():
        upload_info = client.content.get_signed_url(
            content_id=content_id,
            title="Q4 2025 Financial Report",
            collection_name=collection
        )
        client.content.upload_file(
            signed_url=upload_info.signed_url,
            file_path=str(document_path)
        )
        print("   ✓ Document uploaded to S3")

        # Step 2: Ingest
        print(f"\n[3/5] Starting document ingestion...")
        client.content.ingest(
            file_name=upload_info.s3_key,
            collection_name=collection
        )
        print("   ✓ Ingestion initiated")
    else:
        print("   ⚠ Sample file not found, skipping upload")

    # Step 3: Encrypt filter for metadata
    print(f"\n[4/5] Encrypting metadata filter...")
    filter_data = {
        "category": "Financial Report",
        "regions": ["US", "EU"],
        "year": 2025
    }
    encrypted_filter = client.utilities.encrypt_filter(filter_data)
    print(f"   ✓ Filter encrypted")

    # Step 4: Chat with context using encrypted filter
    print(f"\n[5/5] Querying with encrypted filter...")
    query = "What were the key financial highlights in Q4?"
    print(f"   Query: {query}")

    response = client.chat.complete(
        query=query,
        collection_name=collection,
        response_language=SupportedLanguage.ENGLISH_US,
        name_of_model=SupportedModel.CLAUDE_SONNET_5_EU,
        metadata={"context": encrypted_filter}
    )

    print(f"\n   Response:")
    print(f"   {response.answer}")

    print("\n" + "=" * 60)
    print("WORKFLOW COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
