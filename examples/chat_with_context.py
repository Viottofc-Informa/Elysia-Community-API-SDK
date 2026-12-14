#!/usr/bin/env python3
"""
Example: Chat with Document Context

Demonstrates chat completion with RAG context from uploaded documents.
"""
from elysia_community_api import ElysiaClient, SupportedLanguage, SupportedModel


def main():
    print("Initializing Elysia Client...")
    client = ElysiaClient()

    # Chat with specific document sources
    query = "Summarize the key points from the document about climate change"
    print(f"\nQuery: {query}")

    response = client.chat.complete(
        query=query,
        sources=["climate_report_2025.pdf"],
        collection_name="environmental-reports",
        name_of_model=SupportedModel.CLAUDE_SONNET_5_EU,
        response_language=SupportedLanguage.ENGLISH_UK
    )

    print(f"\nResponse: {response.answer}")

    # Get chat history if session exists
    if response.session_id:
        print(f"\n--- Chat History ---")
        history = client.chat.get_history(response.session_id)
        for msg in history.data:
            print(f"{msg.role}: {msg.content[:100]}...")


if __name__ == "__main__":
    main()
