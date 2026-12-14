"""
Unit tests for AdminWidgetService.

All requests are mocked — these endpoints mutate live widget configuration in
production, so they must never be called for real from the test suite.
"""
from unittest.mock import Mock, patch

import pytest

from elysia_community_api.admin_widget import AdminWidgetService

BASE = "https://api.stage.ai.informa.com"


@pytest.fixture
def service():
    auth = Mock()
    auth.get_auth_header.return_value = {"Authorization": "Bearer token"}
    return AdminWidgetService(auth=auth, base_url=BASE)


@pytest.fixture
def mock_request():
    with patch("elysia_community_api._http.requests.request") as mock:
        response = Mock()
        response.json.return_value = {"status": "ok"}
        response.content = b'{"status": "ok"}'
        response.raise_for_status = Mock()
        mock.return_value = response
        yield mock


def test_initialization(service):
    assert service.base_url == BASE


# -- per-brand features ----------------------------------------------------


def test_list_brand_features(service, mock_request):
    service.list_brand_features("app-1")

    args, _ = mock_request.call_args
    assert args == ("GET", f"{BASE}/v1/ai/admin/brands/app-1/widget/features")


def test_enable_brand_feature(service, mock_request):
    service.enable_brand_feature("app-1", "feat-1", created_by="tester")

    args, kwargs = mock_request.call_args
    assert args[0] == "POST"
    assert args[1] == f"{BASE}/v1/ai/admin/brands/app-1/widget/features/feat-1"
    assert kwargs["json"] == {"created_by": "tester"}


def test_disable_brand_feature(service, mock_request):
    service.disable_brand_feature("app-1", "feat-1", deleted_by="tester")

    args, kwargs = mock_request.call_args
    assert args[0] == "DELETE"
    assert kwargs["json"] == {"deleted_by": "tester"}


# -- branding --------------------------------------------------------------


def test_create_branding(service, mock_request):
    service.create_branding(
        "app-1", branding_name="Look 1", created_by="tester", header_title="Hi"
    )

    args, kwargs = mock_request.call_args
    assert args[0] == "POST"
    assert args[1] == f"{BASE}/v1/ai/admin/brands/app-1/widget/branding"
    assert kwargs["json"] == {
        "header_title": "Hi",
        "branding_name": "Look 1",
        "created_by": "tester",
    }


def test_get_branding(service, mock_request):
    service.get_branding("app-1")

    args, _ = mock_request.call_args
    assert args == ("GET", f"{BASE}/v1/ai/admin/brands/app-1/widget/branding")


def test_update_branding(service, mock_request):
    service.update_branding("app-1", updated_by="tester", widget_width="400px")

    args, kwargs = mock_request.call_args
    assert args[0] == "PUT"
    assert kwargs["json"] == {"widget_width": "400px", "updated_by": "tester"}


def test_delete_branding(service, mock_request):
    service.delete_branding("app-1", deleted_by="tester")

    args, kwargs = mock_request.call_args
    assert args[0] == "DELETE"
    assert kwargs["json"] == {"deleted_by": "tester"}


# -- auth config -----------------------------------------------------------


def test_create_auth_config_maps_type_key(service, mock_request):
    """The API field is 'type', a Python keyword — it must be sent as 'type'."""
    service.create_auth_config(
        "app-1",
        type_="cookie",
        brand_auth_cookie="brand",
        widget_auth_cookie="widget",
        api_url="https://example.com/auth",
        created_by="tester",
        http_method="POST",
    )

    args, kwargs = mock_request.call_args
    assert args[0] == "POST"
    assert args[1] == f"{BASE}/v1/ai/admin/brands/app-1/widget/auth-config"
    assert kwargs["json"]["type"] == "cookie"
    assert kwargs["json"]["http_method"] == "POST"
    assert kwargs["json"]["created_by"] == "tester"


def test_list_auth_configs(service, mock_request):
    service.list_auth_configs("app-1")

    args, _ = mock_request.call_args
    assert args == ("GET", f"{BASE}/v1/ai/admin/brands/app-1/widget/auth-config")


def test_get_auth_config(service, mock_request):
    service.get_auth_config("app-1", "cfg-1")

    args, _ = mock_request.call_args
    assert args == ("GET", f"{BASE}/v1/ai/admin/brands/app-1/widget/auth-config/cfg-1")


def test_update_auth_config(service, mock_request):
    service.update_auth_config("app-1", "cfg-1", updated_by="tester", api_url="https://x.test")

    args, kwargs = mock_request.call_args
    assert args[0] == "PUT"
    assert kwargs["json"] == {"api_url": "https://x.test", "updated_by": "tester"}


def test_delete_auth_config(service, mock_request):
    service.delete_auth_config("app-1", "cfg-1", deleted_by="tester")

    args, kwargs = mock_request.call_args
    assert args[0] == "DELETE"
    assert kwargs["json"] == {"deleted_by": "tester"}


# -- global features -------------------------------------------------------


def test_list_features_with_filters(service, mock_request):
    service.list_features(limit=10, include_deleted=True)

    args, kwargs = mock_request.call_args
    assert args == ("GET", f"{BASE}/v1/ai/admin/widget/features")
    assert kwargs["params"] == {"limit": 10, "include_deleted": True}


def test_create_feature_omits_optional_description(service, mock_request):
    service.create_feature("key-1", "Feature One", created_by="tester")

    args, kwargs = mock_request.call_args
    assert args[0] == "POST"
    assert kwargs["json"] == {
        "feature_key": "key-1",
        "feature_name": "Feature One",
        "created_by": "tester",
    }


def test_create_feature_with_description(service, mock_request):
    service.create_feature("key-1", "F", created_by="t", description="desc")

    _, kwargs = mock_request.call_args
    assert kwargs["json"]["description"] == "desc"


def test_get_feature(service, mock_request):
    service.get_feature("feat-1")

    args, _ = mock_request.call_args
    assert args == ("GET", f"{BASE}/v1/ai/admin/widget/features/feat-1")


def test_update_feature(service, mock_request):
    service.update_feature("feat-1", updated_by="tester", feature_name="New")

    args, kwargs = mock_request.call_args
    assert args[0] == "PUT"
    assert kwargs["json"] == {"updated_by": "tester", "feature_name": "New"}


def test_delete_feature(service, mock_request):
    service.delete_feature("feat-1", deleted_by="tester")

    args, kwargs = mock_request.call_args
    assert args[0] == "DELETE"
    assert kwargs["json"] == {"deleted_by": "tester"}
