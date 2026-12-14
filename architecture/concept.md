---
type: Architecture
title: Elysia Community API SDK Concept
description: The purpose and scope of the Python SDK for Elysia Community API
resource: elysia-community-api/architecture/concept.md
tags:
  - elysia
  - api
  - sdk
  - python
generated: { by: "human:viottof", at: '2026-08-26T12:00:00Z' }
status: stable
---

## Overview

This SDK provides a Pythonic interface to the Elysia Community API, enabling developers to integrate AI capabilities (chat completion, document management, RAG) into their applications with minimal configuration.

## Purpose

The Elysia Community API offers complete AI solutions through a single API:
- Chat completions with multiple model support (GPT-5.4, Claude Sonnet 4.6/5, DeepSeek-V4-Pro)
- Document upload and ingestion for RAG (Retrieval Augmented Generation)
- Context-aware queries based on uploaded knowledge bases

This SDK abstracts the complexity of:
- AWS Cognito OAuth2 authentication
- Server-Sent Events (SSE) parsing
- S3 signed URL workflows
- Metadata encryption

## Target Users

- Python developers building AI-powered applications
- Teams within Informa creating internal tools
- External developers integrating with Informa's AI platform

## Scope

### In Scope
- Authentication via AWS Cognito
- Chat completion (streaming and non-streaming)
- Chat history retrieval
- File upload to S3
- File listing and deletion
- Document ingestion for RAG
- Metadata filter encryption

### Out of Scope
- Webhook handling
- Real-time streaming WebSocket connections
- Custom model training
- User management

## Related

- [Design](design.md)
- [Spec](spec.md)
