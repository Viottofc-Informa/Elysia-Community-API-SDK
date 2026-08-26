#!/usr/bin/env python3
"""
Example: Basic Chat Completion

Demonstrates simple chat completion with the Elysia API.
"""
from elysia_community_api import ElysiaClient, SupportedLanguage


def main():
    # Initialize client from environment variables
    print("Initializing Elysia Client...")
    client = ElysiaClient()

    # Simple chat completion
    query = "What is the capital of France?"
    print(f"\nQuery: {query}")

    response = client.chat.complete(
        query=query,
        response_language=SupportedLanguage.ENGLISH_US
    )

    print(f"\nResponse: {response.answer}")

    if response.session_id:
        print(f"Session ID: {response.session_id}")


if __name__ == "__main__":
    main()
