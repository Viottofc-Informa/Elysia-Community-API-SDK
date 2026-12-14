"""
Tests for tools/check_spec_drift.py.

Only the pure logic is exercised — `report()` and `operation_keys()`. The
network calls are not: `load_credentials()` and `fetch_live_spec()` need
credentials and a live API, and a unit test must do neither.
"""
import copy
import json
from pathlib import Path

import pytest

from check_spec_drift import ENUM_PAIRS, SDK_ROUTES, operation_keys, report

FIXTURE = Path(__file__).parent / "fixtures" / "elysia_openapi.json"


@pytest.fixture(scope="module")
def spec():
    with FIXTURE.open(encoding="utf-8") as fh:
        return json.load(fh)


def test_operation_keys_flattens_paths_and_methods(spec):
    keys = operation_keys(spec)

    assert ("/v1/ai/chat/stream/completion", "POST") in keys
    assert ("/v1/ai/chat/session/{session_id}", "GET") in keys
    # methods are upper-cased
    assert all(method == method.upper() for _, method in keys)
    assert len(keys) == 41


def test_a_spec_against_itself_reports_no_drift(spec):
    assert report(spec, spec) == []


def test_reports_an_added_operation(spec):
    live = copy.deepcopy(spec)
    live["paths"]["/v1/ai/brand/new"] = {"post": {"summary": "New"}}

    drift = report(live, spec)

    assert "added operation:   POST /v1/ai/brand/new" in drift


def test_reports_a_removed_operation(spec):
    live = copy.deepcopy(spec)
    del live["paths"]["/v1/ai/encrypt-filter"]

    drift = report(live, spec)

    assert "removed operation: POST /v1/ai/encrypt-filter" in drift
    # the removed route is no longer offered by the API -> not "uncovered"
    assert not any("NOT COVERED" in line for line in drift)


def test_reports_an_uncovered_operation(spec):
    """An API operation the SDK does not map is the loudest finding."""
    live = copy.deepcopy(spec)
    live["paths"]["/v1/ai/brand/new"] = {"post": {}}

    drift = report(live, spec)

    assert "NOT COVERED by SDK: POST /v1/ai/brand/new" in drift


@pytest.mark.parametrize("schema_name,sdk_name", sorted(ENUM_PAIRS.items()))
def test_reports_an_enum_addition(spec, schema_name, sdk_name):
    live = copy.deepcopy(spec)
    live["components"]["schemas"][schema_name]["enum"].append("__sentinel__")

    drift = report(live, spec)

    assert f"{sdk_name}: added   '__sentinel__'" in drift


@pytest.mark.parametrize("schema_name,sdk_name", sorted(ENUM_PAIRS.items()))
def test_reports_an_enum_removal(spec, schema_name, sdk_name):
    live = copy.deepcopy(spec)
    removed = live["components"]["schemas"][schema_name]["enum"].pop()

    drift = report(live, spec)

    assert f"{sdk_name}: removed {removed!r}" in drift


def test_reports_a_changed_default(spec):
    live = copy.deepcopy(spec)
    live["components"]["schemas"]["__CompletionRequest"]["properties"]["tokens"]["default"] = 999

    drift = report(live, spec)

    assert "default tokens: 40960 -> 999" in drift


def test_reports_a_version_change(spec):
    live = copy.deepcopy(spec)
    live["info"]["version"] = "v3.0.0"

    drift = report(live, spec)

    assert "version: v2.0.0 -> v3.0.0" in drift


def test_sdk_routes_are_all_present_in_the_fixture(spec):
    """SDK_ROUTES and the committed fixture must agree, in both directions."""
    spec_ops = operation_keys(spec)

    assert not spec_ops - set(SDK_ROUTES), "spec operations with no SDK route"
    assert not set(SDK_ROUTES) - spec_ops, "SDK routes with no spec operation"
