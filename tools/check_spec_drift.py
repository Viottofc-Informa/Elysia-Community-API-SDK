#!/usr/bin/env python3
"""
Check the committed OpenAPI fixture against the live Elysia spec.

Run monthly, or whenever the SDK starts behaving oddly:

    uv run python tools/check_spec_drift.py            # report drift
    uv run python tools/check_spec_drift.py --update   # refresh the fixture

After `--update`, run `pytest tests/test_contract.py` — it lists exactly which
enums, defaults or routes need resyncing.

Auth: reads credentials.env (gitignored). The spec endpoint is behind the same
basic auth as the docs site.
"""
import argparse
import json
import os
import sys
from pathlib import Path
from urllib.parse import urljoin

import requests

ROOT = Path(__file__).parent.parent
FIXTURE = ROOT / "tests" / "fixtures" / "elysia_openapi.json"

SPEC_PATH = "/v1/ai/doc_openapi.json"

# ---------------------------------------------------------------------------
# Route map: (spec path, HTTP method) -> SDK service.method
#
# This is the single source of truth for "what does the SDK cover". Both this
# script and tests/test_contract.py read it, so they cannot disagree.
# ---------------------------------------------------------------------------
SDK_ROUTES: dict[tuple[str, str], str] = {
    # Chat
    ("/v1/ai/chat/stream/completion", "POST"): "chat.complete",
    ("/v1/ai/chat/session/{session_id}", "GET"): "chat.get_history",
    (
        "/v1/ai/chat/users/{user_id}/conversations/{session_id}/brand",
        "GET",
    ): "chat.get_conversation_brand",
    ("/v1/ai/chat/stream/inference", "POST"): "chat.stream_inference",
    # Content
    ("/v1/ai/content/url", "POST"): "content.get_signed_url",
    ("/v1/ai/content/apps/{app_id}/files", "GET"): "content.list_files",
    (
        "/v1/ai/content/apps/{app_id}/delete/files",
        "POST",
    ): "content.delete_files",
    (
        "/v1/ai/content/widget/config/{app_id}",
        "POST",
    ): "content.get_widget_config",
    # Ingestion
    (
        "/v1/ai-ingestion/process-documents",
        "POST",
    ): "content.ingest",
    # Utilities
    ("/v1/ai/encrypt-filter", "POST"): "utilities.encrypt_filter",
    # Admin: brands
    ("/v1/ai/admin/brands", "POST"): "admin_brands.register_brand",
    ("/v1/ai/admin/brands", "GET"): "admin_brands.list_brands",
    ("/v1/ai/admin/brands/{app_id}", "GET"): "admin_brands.get_brand",
    ("/v1/ai/admin/brands/{app_id}", "PUT"): "admin_brands.update_brand",
    (
        "/v1/ai/admin/brands/{app_id}",
        "DELETE",
    ): "admin_brands.deactivate_brand",
    (
        "/v1/ai/admin/brands/{app_id}/inference-config",
        "POST",
    ): "admin_brands.create_inference_config",
    (
        "/v1/ai/admin/brands/{app_id}/inference-config",
        "GET",
    ): "admin_brands.get_inference_config",
    (
        "/v1/ai/admin/brands/{app_id}/inference-config",
        "PUT",
    ): "admin_brands.update_inference_config",
    (
        "/v1/ai/admin/brands/{app_id}/inference-config",
        "DELETE",
    ): "admin_brands.delete_inference_config",
    (
        "/v1/ai/admin/brands/{app_id}/prompts",
        "GET",
    ): "admin_brands.list_prompts",
    (
        "/v1/ai/admin/brands/{app_id}/prompts/{node_name}",
        "POST",
    ): "admin_brands.create_prompt",
    (
        "/v1/ai/admin/brands/{app_id}/prompts/{node_name}",
        "GET",
    ): "admin_brands.get_prompt",
    (
        "/v1/ai/admin/brands/{app_id}/prompts/{node_name}",
        "PUT",
    ): "admin_brands.update_prompt",
    (
        "/v1/ai/admin/brands/{app_id}/prompts/{node_name}",
        "DELETE",
    ): "admin_brands.delete_prompt",
    # Admin: per-brand widget
    (
        "/v1/ai/admin/brands/{app_id}/widget/features",
        "GET",
    ): "admin_widget.list_brand_features",
    (
        "/v1/ai/admin/brands/{app_id}/widget/features/{feature_id}",
        "POST",
    ): "admin_widget.enable_brand_feature",
    (
        "/v1/ai/admin/brands/{app_id}/widget/features/{feature_id}",
        "DELETE",
    ): "admin_widget.disable_brand_feature",
    (
        "/v1/ai/admin/brands/{app_id}/widget/branding",
        "POST",
    ): "admin_widget.create_branding",
    (
        "/v1/ai/admin/brands/{app_id}/widget/branding",
        "GET",
    ): "admin_widget.get_branding",
    (
        "/v1/ai/admin/brands/{app_id}/widget/branding",
        "PUT",
    ): "admin_widget.update_branding",
    (
        "/v1/ai/admin/brands/{app_id}/widget/branding",
        "DELETE",
    ): "admin_widget.delete_branding",
    (
        "/v1/ai/admin/brands/{app_id}/widget/auth-config",
        "POST",
    ): "admin_widget.create_auth_config",
    (
        "/v1/ai/admin/brands/{app_id}/widget/auth-config",
        "GET",
    ): "admin_widget.list_auth_configs",
    (
        "/v1/ai/admin/brands/{app_id}/widget/auth-config/{id}",
        "GET",
    ): "admin_widget.get_auth_config",
    (
        "/v1/ai/admin/brands/{app_id}/widget/auth-config/{id}",
        "PUT",
    ): "admin_widget.update_auth_config",
    (
        "/v1/ai/admin/brands/{app_id}/widget/auth-config/{id}",
        "DELETE",
    ): "admin_widget.delete_auth_config",
    # Admin: global widget features
    ("/v1/ai/admin/widget/features", "GET"): "admin_widget.list_features",
    ("/v1/ai/admin/widget/features", "POST"): "admin_widget.create_feature",
    (
        "/v1/ai/admin/widget/features/{feature_id}",
        "GET",
    ): "admin_widget.get_feature",
    (
        "/v1/ai/admin/widget/features/{feature_id}",
        "PUT",
    ): "admin_widget.update_feature",
    (
        "/v1/ai/admin/widget/features/{feature_id}",
        "DELETE",
    ): "admin_widget.delete_feature",
}

# Schemas whose enum must match an SDK enum.
ENUM_PAIRS = {
    "NameOfModel": "SupportedModel",
    "ModelProviders": "ModelProvider",
    "__Languages": "SupportedLanguage",
    "OutputType": "OutputType",
}


def load_credentials() -> tuple[str, tuple[str, str]]:
    from dotenv import load_dotenv

    creds = ROOT / "credentials.env"
    if not creds.exists():
        sys.exit(f"credentials.env not found at {creds}")
    load_dotenv(creds)

    host = os.getenv("ELYSIA_HOSTNAME", "").rstrip("/")
    user, password = os.getenv("ELYSIA_DOC_USER"), os.getenv("ELYSIA_DOC_PASSWORD")
    if not host or not user or not password:
        sys.exit(
            "Need ELYSIA_HOSTNAME plus ELYSIA_DOC_USER / ELYSIA_DOC_PASSWORD in credentials.env"
        )
    return host, (user, password)


def fetch_live_spec(host: str, basic_auth: tuple[str, str]) -> dict:
    url = urljoin(host + "/", SPEC_PATH.lstrip("/"))
    # Corporate TLS interception: prefer an explicit CA bundle, then the standard
    # corporate CA path, then the system default.
    verify: str | bool = True
    for candidate in (
        os.getenv("ELYSIA_CA_BUNDLE"),
        str(Path.home() / "ai-gateway-corporate-ca.pem"),
    ):
        if candidate and Path(candidate).exists():
            verify = candidate
            break
    response = requests.get(url, auth=basic_auth, timeout=60, verify=verify)
    response.raise_for_status()
    return response.json()


def operation_keys(spec: dict) -> set[tuple[str, str]]:
    return {
        (path, method.upper())
        for path, ops in spec["paths"].items()
        for method in ops
    }


def report(live: dict, committed: dict) -> list[str]:
    """Return human-readable drift lines; empty means in sync."""
    lines: list[str] = []

    live_ver, old_ver = live["info"].get("version"), committed["info"].get("version")
    if live_ver != old_ver:
        lines.append(f"version: {old_ver} -> {live_ver}")

    live_ops, old_ops = operation_keys(live), operation_keys(committed)
    for path, method in sorted(live_ops - old_ops):
        lines.append(f"added operation:   {method} {path}")
    for path, method in sorted(old_ops - live_ops):
        lines.append(f"removed operation: {method} {path}")

    live_schemas = live["components"]["schemas"]
    old_schemas = committed["components"]["schemas"]
    for live_name, sdk_name in ENUM_PAIRS.items():
        old_enum = set(old_schemas.get(live_name, {}).get("enum", []))
        new_enum = set(live_schemas.get(live_name, {}).get("enum", []))
        if old_enum != new_enum:
            for value in sorted(new_enum - old_enum):
                lines.append(f"{sdk_name}: added   {value!r}")
            for value in sorted(old_enum - new_enum):
                lines.append(f"{sdk_name}: removed {value!r}")

    # Defaults of the completion request.
    live_props = live_schemas.get("__CompletionRequest", {}).get("properties", {})
    old_props = old_schemas.get("__CompletionRequest", {}).get("properties", {})
    for prop in sorted(set(live_props) | set(old_props)):
        before = old_props.get(prop, {}).get("default")
        after = live_props.get(prop, {}).get("default")
        if before != after:
            lines.append(f"default {prop}: {before!r} -> {after!r}")

    uncovered = live_ops - set(SDK_ROUTES)
    for path, method in sorted(uncovered):
        lines.append(f"NOT COVERED by SDK: {method} {path}")

    return lines


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--update", action="store_true", help="overwrite the fixture with the live spec"
    )
    args = parser.parse_args()

    with FIXTURE.open(encoding="utf-8") as fh:
        committed = json.load(fh)

    host, auth = load_credentials()
    print(f"Fetching {host}{SPEC_PATH} ...")
    live = fetch_live_spec(host, auth)

    if args.update:
        FIXTURE.write_text(json.dumps(live, indent=2), encoding="utf-8")
        print(f"Updated {FIXTURE.relative_to(ROOT)}")
        print("Now run: pytest tests/test_contract.py")
        return 0

    drift = report(live, committed)
    if not drift:
        print(f"In sync with spec {live['info'].get('version')}.")
        return 0

    print(f"\nDrift detected ({len(drift)} item(s)):\n")
    for line in drift:
        print(f"  {line}")
    print("\nRe-run with --update, then: pytest tests/test_contract.py")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
