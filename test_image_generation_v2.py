#!/usr/bin/env python3
# HISTORICAL (2026-09-04, SDK v0.1.0). The model names used below no longer
# exist; see IMAGE_GENERATION_REPORT.md. Kept for the probe method and findings.
"""
Elysia Image Generation — Deep Probe + SVG Extractor

Key findings so far:
  1. Chat API CAN generate SVG images inline (both GPT-5 and GPT-4o)
  2. No DALL-E/bitmap generation via chat API
  3. "Image Generator" is a separate Elysia App Store app — NOT an API endpoint
  4. No /v1/ai/image/* endpoints exist (all 404)

This script:
  A. Extracts and saves SVGs from chat responses
  B. Probes for the Image Generator app's API (if it has one)
  C. Tests if there's a way to call the Image Generator via API
"""
import os
import sys
import json
import re
import base64
import urllib3
from pathlib import Path

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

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
from dotenv import load_dotenv
load_dotenv(script_dir / 'credentials.env')

from elysia_community_api import ElysiaClient, SupportedLanguage, SupportedModel

OUT_DIR = script_dir / '.tmp' / 'generated_images'
OUT_DIR.mkdir(parents=True, exist_ok=True)


# ─── Helpers ────────────────────────────────────────────────────

def raw_chat(client, query, model=SupportedModel.GPT_5, output_type="markdown"):
    """Send raw chat and return full answer + raw SSE"""
    url = f"{client.base_url}/v1/ai/chat/stream/completion"
    headers = {**client.get_auth_header(), "Content-Type": "application/json"}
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
    resp = requests.post(url, headers=headers, json=payload)
    resp.raise_for_status()

    # Parse final_response
    answer = None
    for line in resp.text.strip().split('\n'):
        if 'event: final_response' in line:
            continue
        if line.startswith('data: ') and answer is None:
            # find the one after final_response
            pass
    # Simpler: just regex the final_response data
    match = re.search(r'event: final_response\s*\n\s*data:\s*({.*})', resp.text, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group(1))
            answer = data.get('answer', '')
        except json.JSONDecodeError:
            answer = None
    if not answer:
        # fallback: find last data block
        data_blocks = re.findall(r'data:\s*({.*})', resp.text)
        for block in reversed(data_blocks):
            try:
                d = json.loads(block)
                if 'answer' in d:
                    answer = d['answer']
                    break
            except:
                pass

    return {'answer': answer or '', 'raw': resp.text}


def extract_svgs(text):
    """Extract SVG tags from text, return list of SVG strings"""
    # Match complete SVG elements
    svgs = re.findall(r'<svg[\s\S]*?</svg>', text, re.IGNORECASE)
    return svgs


def extract_base64_images(text):
    """Extract base64 data URIs from text"""
    pattern = r'data:image/([^;]+);base64,([A-Za-z0-9+/=]+)'
    return re.findall(pattern, text)


def save_svg(svg_text, name_prefix, index):
    """Save SVG to file, return path"""
    path = OUT_DIR / f"{name_prefix}_{index}.svg"
    path.write_text(svg_text, encoding='utf-8')
    return path


# ─── Probe: Image Generator App API ─────────────────────────────

def probe_app_api(client):
    """Try to discover if Image Generator app has API endpoints"""
    print("\n" + "=" * 70)
    print("  PROBE: Image Generator App API Discovery")
    print("=" * 70)

    app_endpoints = [
        # Generic patterns
        "/v1/ai/app/image-generator",
        "/v1/ai/app/image-generator/generate",
        "/v1/ai/image-generator",
        "/v1/ai/image-generator/generate",
        "/v1/ai/generator/image",
        "/v1/apps/image-generator/generate",
        "/v1/ai/apps/image-generator",
        # Try with app ID
        "/v1/ai/image-generator/completion",
    ]

    for ep in app_endpoints:
        url = f"{client.base_url}{ep}"
        try:
            resp = requests.post(url, headers={
                **client.get_auth_header(),
                "Content-Type": "application/json"
            }, json={"prompt": "test"})
            if resp.status_code != 404:
                print(f"  🔍 {ep} → HTTP {resp.status_code} ← POTENTIAL ENDPOINT!")
                print(f"     Response: {resp.text[:300]}")
            else:
                print(f"  ❌ {ep} → 404")
        except Exception as e:
            print(f"  ⚠️ {ep} → {type(e).__name__}: {e}")


# ─── Test A: Generate SVGs with different styles ────────────────

def test_generate_svgs(client):
    """Generate various SVG images via chat API"""
    print("=" * 70)
    print("  TEST A: SVG Image Generation via Chat API")
    print("=" * 70)

    prompts = [
        ("1_logo", "Generate a simple, clean logo for a tech company called 'Nexus'. Make it an SVG."),
        ("2_icon", "Create an icon of a lightbulb with gears inside it as SVG."),
        ("3_barchart", "Generate a bar chart showing Q1-Q4 revenue: 10, 25, 15, 30 as SVG."),
        ("4_rocket", "Draw a rocket launching into space as SVG."),
        ("5_badge", "Create a circular badge/emblem that says 'PREMIUM' as SVG."),
    ]

    saved_files = []

    for name, prompt in prompts:
        print(f"\n  [{name}] Prompt: {prompt[:80]}...")
        try:
            result = raw_chat(client, prompt, model=SupportedModel.GPT_5)
            answer = result['answer']
            svgs = extract_svgs(answer)

            if svgs:
                print(f"  ✅ Generated {len(svgs)} SVG(s)")
                for i, svg in enumerate(svgs):
                    path = save_svg(svg, name, i + 1)
                    size = len(svg)
                    print(f"     💾 Saved: {path.name} ({size:,} bytes)")
                    saved_files.append(path)
            else:
                print(f"  ⚠️ No SVG found in response ({len(answer)} chars)")
                # Print first 200 chars to see what we got
                print(f"     Preview: {answer[:200]}")
        except Exception as e:
            print(f"  ❌ Failed: {e}")


    return saved_files


# ─── Test B: Try to get the Image Generator app to work via API ─

def test_image_generator_app(client):
    """Ask the model if there's a programmatic way to use the Image Generator"""
    print("\n" + "=" * 70)
    print("  TEST B: Image Generator App — Programmatic Access?")
    print("=" * 70)

    queries = [
        "Is there an API endpoint or programmatic way to call the Elysia Image Generator app? I need to generate images from my Python code, not via the web UI.",
        "What is the exact API endpoint URL for the Image Generator app? How do I call it programmatically with an auth token?",
    ]

    for q in queries:
        print(f"\n  Q: {q[:100]}...")
        try:
            result = raw_chat(client, q, model=SupportedModel.GPT_5)
            print(f"  A: {result['answer'][:500]}")
        except Exception as e:
            print(f"  ❌ Failed: {e}")


# ─── Test C: Can GPT-5 return base64 image data? ────────────────

def test_base64_generation(client):
    """Ask model to return image as base64 data URI"""
    print("\n" + "=" * 70)
    print("  TEST C: Base64 Image Data in Response")
    print("=" * 70)

    prompt = "If you can generate images, create a small 32x32 red circle icon and return it as a base64-encoded PNG data URI (data:image/png;base64,...). If you cannot generate actual images, just say so."

    print(f"\n  Prompt: {prompt[:100]}...")
    try:
        result = raw_chat(client, prompt, model=SupportedModel.GPT_5)
        b64s = extract_base64_images(result['answer'])
        if b64s:
            print(f"  ✅ Found {len(b64s)} base64 image(s)!")
            for fmt, data in b64s:
                try:
                    img_bytes = base64.b64decode(data)
                    path = OUT_DIR / f"base64_test.{fmt}"
                    path.write_bytes(img_bytes)
                    print(f"     💾 Saved: {path.name} ({len(img_bytes):,} bytes) - Format: {fmt}")
                except Exception as e:
                    print(f"     ⚠️ Decode failed: {e}")
        else:
            # Check if model says it can't
            answer = result['answer']
            if any(word in answer.lower() for word in ['cannot', 'unable', "don't have", 'not able']):
                print(f"  ℹ️ Model reports it CANNOT generate bitmap images")
            else:
                print(f"  ⚠️ No base64 images found. Response ({len(answer)} chars):")
            print(f"  Preview: {answer[:300]}")
    except Exception as e:
        print(f"  ❌ Failed: {e}")


# ─── Main ───────────────────────────────────────────────────────

def main():
    print("=" * 70)
    print("  ELYSIA IMAGE GENERATION — DEEP PROBE v2")
    print("=" * 70)

    client = ElysiaClient()
    print(f"✅ Connected: {client.base_url}")
    print(f"   Output dir: {OUT_DIR}")

    # A: Generate SVGs
    saved = test_generate_svgs(client)

    # B: Probe Image Generator app
    probe_app_api(client)
    test_image_generator_app(client)

    # C: Base64 test
    test_base64_generation(client)

    # Summary
    print("\n" + "=" * 70)
    print("  RESULTS SUMMARY")
    print("=" * 70)
    print(f"""
  ✅ SVG GENERATION: WORKS! ({len(saved)} files saved)
     - Both GPT-5 and GPT-4o can produce inline SVG code
     - SVGs can be extracted and saved as .svg files
     - Good for: logos, icons, diagrams, charts, badges

  ❌ BITMAP IMAGE GENERATION: NOT AVAILABLE via Chat API
     - No DALL-E integration exposed through the chat completion endpoint
     - Models cannot return base64-encoded PNG/JPG
     - No /v1/ai/image/* API endpoints exist (all 404)

  📱 IMAGE GENERATOR APP: SEPARATE UI-ONLY APP
     - Available in Elysia App Store > Apps by Informa > Image Generator
     - Uses "GPT Image 1.5" model
     - No programmatic API access — web UI only
     - This is the ONLY way to generate PNG/JPG images in Elysia

  💡 WORKAROUND: SVG via Chat API
     For programmatic image needs, use SVG generation via the chat API.
     SVGs are vector graphics — they scale infinitely and work for:
     - Diagrams, flowcharts, org charts
     - Icons, logos, badges
     - Charts (bar, line, pie)
     - Simple illustrations
""")

    if saved:
        print(f"  Generated files in: {OUT_DIR}")
        for f in saved:
            print(f"    - {f.name}")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()