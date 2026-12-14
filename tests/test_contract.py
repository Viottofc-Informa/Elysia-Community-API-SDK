"""
Contract tests: the SDK must match the official Elysia OpenAPI spec.

These run offline against `tests/fixtures/elysia_openapi.json`. A failure here
means the published API changed and the SDK needs resyncing — not that the test
is wrong.

Refresh the fixture and see what drifted:
    uv run python tools/check_spec_drift.py --update
"""
import inspect
import json
from pathlib import Path

import pytest

from check_spec_drift import SDK_ROUTES
from elysia_community_api.chat import ChatService
from elysia_community_api.models import (
    ModelProvider,
    OutputType,
    SupportedLanguage,
    SupportedModel,
)

FIXTURE = Path(__file__).parent / "fixtures" / "elysia_openapi.json"


@pytest.fixture(scope="module")
def spec():
    with FIXTURE.open(encoding="utf-8") as fh:
        return json.load(fh)


@pytest.fixture(scope="module")
def schemas(spec):
    return spec["components"]["schemas"]


def test_fixture_is_present_and_parses(spec):
    assert spec["openapi"].startswith("3."), "unexpected OpenAPI version"
    assert spec["paths"], "spec has no paths"


def test_supported_model_matches_spec(schemas):
    assert {m.value for m in SupportedModel} == set(schemas["NameOfModel"]["enum"])


def test_model_provider_matches_spec(schemas):
    assert {m.value for m in ModelProvider} == set(schemas["ModelProviders"]["enum"])


def test_supported_language_matches_spec(schemas):
    assert {m.value for m in SupportedLanguage} == set(schemas["__Languages"]["enum"])


def test_output_type_matches_spec(schemas):
    assert {m.value for m in OutputType} == set(schemas["OutputType"]["enum"])


def test_completion_request_required_fields(schemas):
    assert schemas["__CompletionRequest"]["required"] == ["appId", "query"]


def test_completion_defaults_match_sdk(schemas):
    """SDK defaults for chat.complete() must equal the spec's declared defaults."""
    props = schemas["__CompletionRequest"]["properties"]
    sig = inspect.signature(ChatService.complete)

    # spec property name -> SDK parameter name
    mapping = {
        "response_language": "response_language",
        "tokens": "tokens",
        "model": "model",
        "name_of_model": "name_of_model",
        "collection_name": "collection_name",
        "output_type": "output_type",
    }
    for prop, param in mapping.items():
        expected = props[prop]["default"]
        actual = sig.parameters[param].default
        actual_value = actual.value if hasattr(actual, "value") else actual
        assert actual_value == expected, (
            f"{param} default is {actual_value!r}, spec says {expected!r}"
        )


def _spec_operations() -> set:
    with FIXTURE.open(encoding="utf-8") as fh:
        spec = json.load(fh)
    return {
        (path, method.upper())
        for path, ops in spec["paths"].items()
        for method in ops
    }


def _sdk_routes() -> set:
    return set(SDK_ROUTES)


def test_every_spec_operation_is_covered():
    """Nothing the API offers is missing from the SDK."""
    missing = _spec_operations() - _sdk_routes()
    assert not missing, f"spec operations with no SDK coverage: {sorted(missing)}"


def test_no_route_claims_an_operation_the_spec_lacks():
    """
    And nothing the SDK claims exists without the spec backing it.

    Without this direction, a route invented by mistake — a typo in a path, a
    method that was renamed upstream — would sit in SDK_ROUTES forever and the
    suite would still pass.
    """
    extra = _sdk_routes() - _spec_operations()
    assert not extra, f"SDK_ROUTES lists operations absent from the spec: {sorted(extra)}"
