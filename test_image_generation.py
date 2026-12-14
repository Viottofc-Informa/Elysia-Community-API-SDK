#!/usr/bin/env python3
# HISTORICAL (2026-09-04, SDK v0.1.0). The model names used below no longer
# exist; see IMAGE_GENERATION_REPORT.md. Kept for the probe method and findings.
"""
Elysia Image Generation Test Suite

Tests multiple approaches to request and receive images via the Elysia API:
  1. Chat completion — ask model to generate an image (GPT-5 + DALL-E)
  2. Chat completion — ask model to return base64 image data
  3. Chat completion — ask model to create a URL for an image
  4. Probe different output_type values (markdown, html, json)
  5. Test with different models known to support multimodal/image output
"""
import os
import sys
import json
import urllib3
from pathlib import Path

# Disable SSL warnings for corporate environment
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Monkey-patch requests to disable SSL verification
import requests
original_request = requests.request

def patched_request(method, url, **kwargs):
    kwargs.setdefault('verify', False)
    return original_request(method, url, **kwargs)

requests.request = patched_request
requests.get = lambda url, **kwargs: patched_request('GET', url, **kwargs)
requests.post = lambda url, **kwargs: patched_request('POST', url, **kwargs)
requests.put = lambda url, **kwargs: patched_request('PUT', url, **kwargs)

# Load credentials
script_dir = Path(__file__).parent.absolute()
credentials_path = script_dir / 'credentials.env'

if not credentials_path.exists():
    print(f"❌ credentials.env not found at {credentials_path}")
    sys.exit(1)

from dotenv import load_dotenv
load_dotenv(credentials_path)

from elysia_community_api import ElysiaClient, SupportedLanguage, SupportedModel, ModelProvider

# ─── SSE Raw capture ───────────────────────────────────────────
def raw_chat_complete_sse(client, query, model=SupportedModel.GPT_5, output_type="markdown"):
    """
    Send a raw chat completion request and capture the FULL SSE stream.
    Returns dict with: answer, raw_events, session_id, full_response_text
    """
    import requests as req

    url = f"{client.base_url}/v1/ai/chat/stream/completion"

    headers = {
        **client.get_auth_header(),
        "Content-Type": "application/json"
    }

    payload = {
        "appId": client.app_id,
        "query": query,
        "model": "azure",
        "name_of_model": model.value,
        "response_language": "English (US)",
        "tokens": 41974,
        "collection_name": "content_vectorstore",
        "output_type": output_type
    }

    response = req.post(url, headers=headers, json=payload)
    response.raise_for_status()

    raw_text = response.text

    # Parse SSE events
    events = []
    answer = None
    session_id = None

    lines = raw_text.strip().split('\n')
    current_event = None

    for line in lines:
        if line.startswith('event: '):
            current_event = line[7:].strip()
        elif line.startswith('data: ') and current_event:
            try:
                data = json.loads(line[6:])
                events.append({
                    'event': current_event,
                    'data': data
                })
                if current_event == 'final_response':
                    answer = data.get('answer', '')
                    session_id = data.get('session_id')
            except json.JSONDecodeError:
                events.append({
                    'event': current_event,
                    'raw': line[6:]
                })

    return {
        'answer': answer,
        'session_id': session_id,
        'events': events,
        'raw_text': raw_text,
        'event_count': len(events)
    }


# ─── Test Cases ─────────────────────────────────────────────────

def print_section(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_event_summary(result, label="Response"):
    """Print key info from a chat result"""
    print(f"\n  [{label}] Events received: {result['event_count']}")
    print(f"  Session ID: {result['session_id']}")

    # Show event types
    event_types = {}
    for e in result['events']:
        t = e['event']
        event_types[t] = event_types.get(t, 0) + 1
    print(f"  Event types: {event_types}")

    if result['answer']:
        # Check if answer contains image-related content
        ans = result['answer']
        print(f"  Answer length: {len(ans)} chars")
        print(f"  Answer preview: {ans[:500]}...")

        # Detect image indicators
        indicators = {
            'markdown_image': '![' in ans,
            'html_img': '<img' in ans.lower(),
            'base64_data': 'data:image' in ans.lower(),
            'url_http': 'http' in ans.lower() and ('.png' in ans.lower() or '.jpg' in ans.lower() or '.jpeg' in ans.lower()),
            'svg_tag': '<svg' in ans.lower(),
            'markdown_url': '](http' in ans,
        }
        found = [k for k, v in indicators.items() if v]
        if found:
            print(f"  🎨 IMAGE INDICATORS FOUND: {', '.join(found)}")
            # Extract image URLs/markdown
            if indicators['markdown_image']:
                import re
                images = re.findall(r'!\[.*?\]\((.*?)\)', ans)
                if images:
                    print(f"  📷 Image URLs in markdown: {images}")
            if indicators['html_img']:
                import re
                srcs = re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', ans, re.IGNORECASE)
                if srcs:
                    print(f"  📷 Image URLs in HTML: {srcs}")
            if indicators['base64_data']:
                import re
                b64s = re.findall(r'data:image/[^;]+;base64,[A-Za-z0-9+/=]{20,}', ans)
                if b64s:
                    print(f"  📷 Base64 images found: {len(b64s)}")
                    # Save first base64 image
                    for i, b64 in enumerate(b64s[:3]):
                        try:
                            parts = b64.split(';base64,')
                            mime = parts[0].replace('data:', '')
                            ext = mime.split('/')[-1]
                            import base64
                            img_data = base64.b64decode(parts[1])
                            out_path = script_dir / '.tmp' / f'test_image_{i+1}.{ext}'
                            out_path.parent.mkdir(exist_ok=True)
                            out_path.write_bytes(img_data)
                            print(f"  💾 Saved: {out_path} ({len(img_data)} bytes)")
                        except Exception as e:
                            print(f"  ⚠️ Failed to decode base64 image: {e}")
        else:
            print(f"  ℹ️ No image indicators found in response")
    else:
        print(f"  ⚠️ No answer field in final_response")


# ─── Test 1: Simple image request ───────────────────────────────
def test_1_simple_image_request(client):
    """
    Ask model to generate an image. Some models (GPT-5 via Azure with DALL-E)
    may actually generate and return images.
    """
    print_section("TEST 1: Simple Image Request — 'Generate a cat icon'")

    models_to_try = [
        (SupportedModel.GPT_5, "GPT-5 (Azure)"),
        (SupportedModel.GPT_4O, "GPT-4o (Azure)"),
    ]

    for model, label in models_to_try:
        print(f"\n  --- Trying model: {label} ---")
        try:
            result = raw_chat_complete_sse(
                client,
                query="Generate a simple cat icon as an SVG image. Return ONLY the SVG code, no markdown or explanation.",
                model=model,
                output_type="markdown"
            )
            print_event_summary(result, label)
        except Exception as e:
            print(f"  ❌ Failed with {label}: {e}")


# ─── Test 2: Image via markdown/img tag ─────────────────────────
def test_2_image_url_request(client):
    """
    Ask model to return an image as a URL. Some models may generate
    and return DALL-E URLs or placeholder image URLs.
    """
    print_section("TEST 2: Request Image URL — 'Draw a sunset in markdown'")

    result = raw_chat_complete_sse(
        client,
        query="Create an image of a sunset over the ocean and return it as a markdown image link. Use DALL-E if available.",
        model=SupportedModel.GPT_5,
        output_type="markdown"
    )
    print_event_summary(result, "GPT-5")


# ─── Test 3: HTML output type ───────────────────────────────────
def test_3_html_output(client):
    """
    Try HTML output_type — may include img tags.
    """
    print_section("TEST 3: HTML Output Type — 'Show me a diagram'")

    result = raw_chat_complete_sse(
        client,
        query="Create a simple diagram showing a flowchart with 3 steps: Input, Process, Output. Return it as HTML with inline SVG.",
        model=SupportedModel.GPT_5,
        output_type="html"
    )
    print_event_summary(result, "GPT-5 (HTML)")


# ─── Test 4: Direct image generation prompt ─────────────────────
def test_4_direct_image_generation(client):
    """
    Use the prompt pattern that triggers DALL-E image generation.
    """
    print_section("TEST 4: Direct Image Generation — 'Generate picture of...'")

    prompts = [
        "Generate a picture of a blue robot holding a flower.",
    ]

    for prompt in prompts:
        print(f"\n  Prompt: '{prompt}'")
        try:
            result = raw_chat_complete_sse(
                client,
                query=prompt,
                model=SupportedModel.GPT_5,
                output_type="markdown"
            )
            print_event_summary(result)
        except Exception as e:
            print(f"  ❌ Failed: {e}")


# ─── Test 5: Probe image-specific endpoints ─────────────────────
def test_5_probe_image_endpoints(client):
    """
    Try to discover image-specific API endpoints.
    """
    print_section("TEST 5: Probe Image API Endpoints")

    image_endpoints = [
        "/v1/ai/image/generate",
        "/v1/ai/images/generate",
        "/v1/ai/image",
        "/v1/ai/images",
        "/v1/ai/chat/image",
        "/v1/ai/generate-image",
        "/v1/image",
    ]

    for endpoint in image_endpoints:
        url = f"{client.base_url}{endpoint}"
        try:
            # Try POST
            headers = {
                **client.get_auth_header(),
                "Content-Type": "application/json"
            }
            resp = requests.post(
                url,
                headers=headers,
                json={"prompt": "test"}
            )
            status = resp.status_code

            if status != 404:
                print(f"  🔍 {endpoint} → HTTP {status} (NOT 404!)")
                try:
                    print(f"     Response: {resp.text[:200]}")
                except:
                    pass
            else:
                print(f"  ❌ {endpoint} → 404 Not Found")
        except Exception as e:
            print(f"  ⚠️ {endpoint} → Error: {type(e).__name__}")


# ─── Test 6: Check all supported_models for image capabilities ──
def test_6_model_image_probe(client):
    """
    Ask each model its image generation capabilities.
    """
    print_section("TEST 6: Model Self-Report — 'Can you generate images?'")

    # Only test Azure models (they're more likely to have DALL-E)
    azure_models = [
        SupportedModel.GPT_5,
        SupportedModel.GPT_4O,
        SupportedModel.GPT_5_MINI,
    ]

    for model in azure_models:
        label = model.value
        print(f"\n  --- Asking {label} about image capabilities ---")
        try:
            result = raw_chat_complete_sse(
                client,
                query="Do you have the ability to generate or create images? Answer with YES or NO followed by a brief explanation.",
                model=model,
                output_type="markdown"
            )
            if result['answer']:
                print(f"  Response: {result['answer'][:300]}")
            else:
                print(f"  ⚠️ No answer received")
        except Exception as e:
            print(f"  ❌ Failed: {e}")


# ─── Main ───────────────────────────────────────────────────────
def main():
    print("=" * 70)
    print("  ELYSIA IMAGE GENERATION TEST SUITE")
    print("  Testing if Elysia API supports image generation via prompts")
    print("=" * 70)

    # Init client
    try:
        client = ElysiaClient()
        print(f"\n✅ Client initialized — App: {client.app_id}")
        print(f"   Base URL: {client.base_url}")
        token = client.get_token()
        print(f"   Auth: OK (token length: {len(token)})\n")
    except Exception as e:
        print(f"❌ Client init failed: {e}")
        sys.exit(1)

    all_tests = [
        ("Simple Image Request", test_1_simple_image_request),
        ("Image URL Request", test_2_image_url_request),
        ("HTML Output with Images", test_3_html_output),
        ("Direct Image Generation", test_4_direct_image_generation),
        ("Probe Image Endpoints", test_5_probe_image_endpoints),
        ("Model Image Capability Self-Report", test_6_model_image_probe),
    ]

    for name, func in all_tests:
        try:
            func(client)
        except Exception as e:
            print(f"\n  ❌ TEST '{name}' CRASHED: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()

    # Create .tmp dir if it doesn't exist
    (script_dir / '.tmp').mkdir(exist_ok=True)

    print("\n" + "=" * 70)
    print("  TEST SUITE COMPLETE")
    print("  Check .tmp/ for any saved images")
    print("=" * 70)


if __name__ == "__main__":
    main()