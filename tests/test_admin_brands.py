"""
Unit tests for AdminBrandsService.

All requests are mocked — these endpoints mutate live brand configuration in
production, so they must never be called for real from the test suite.
"""
from unittest.mock import Mock, patch

import pytest

from elysia_community_api.admin_brands import AdminBrandsService

BASE = "https://api.stage.ai.informa.com"


@pytest.fixture
def service():
    auth = Mock()
    auth.get_auth_header.return_value = {"Authorization": "Bearer token"}
    return AdminBrandsService(auth=auth, base_url=BASE)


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


# -- brands ----------------------------------------------------------------


def test_register_brand(service, mock_request):
    service.register_brand(
        brand_name="Test Brand",
        s3_raw_prefix="raw/",
        s3_processed_prefix="processed/",
        knowledge_base_id="kb-1",
        kb_region="eu-west-1",
        supported_formats=["pdf"],
        md_template="template",
        alert_from_email="from@example.com",
        alert_to_email="to@example.com",
        success_email_template="ok",
        failure_email_template="fail",
        created_by="tester",
        cognito_client_id="client-1",
    )

    args, kwargs = mock_request.call_args
    assert args[0] == "POST"
    assert args[1] == f"{BASE}/v1/ai/admin/brands"
    assert kwargs["json"]["brand_name"] == "Test Brand"
    assert kwargs["json"]["cognito_client_id"] == "client-1"
    assert kwargs["json"]["created_by"] == "tester"


def test_register_brand_omits_optional_cognito_client_id(service, mock_request):
    service.register_brand(
        brand_name="B", s3_raw_prefix="r/", s3_processed_prefix="p/",
        knowledge_base_id="kb", kb_region="eu", supported_formats=["pdf"],
        md_template="t", alert_from_email="a@b.com", alert_to_email="c@d.com",
        success_email_template="s", failure_email_template="f", created_by="tester",
    )

    _, kwargs = mock_request.call_args
    assert "cognito_client_id" not in kwargs["json"]


def test_list_brands_sends_only_provided_filters(service, mock_request):
    service.list_brands(status="active", limit=20)

    args, kwargs = mock_request.call_args
    assert args[0] == "GET"
    assert kwargs["params"] == {"status": "active", "limit": 20}


def test_list_brands_without_filters_sends_no_params(service, mock_request):
    service.list_brands()

    _, kwargs = mock_request.call_args
    assert kwargs["params"] is None


def test_get_brand(service, mock_request):
    service.get_brand("app-1")

    args, _ = mock_request.call_args
    assert args == ("GET", f"{BASE}/v1/ai/admin/brands/app-1")


def test_update_brand_sends_updated_by_and_fields(service, mock_request):
    service.update_brand("app-1", updated_by="tester", brand_name="New Name", status="active")

    args, kwargs = mock_request.call_args
    assert args[0] == "PUT"
    assert kwargs["json"] == {
        "brand_name": "New Name",
        "status": "active",
        "updated_by": "tester",
    }


def test_deactivate_brand(service, mock_request):
    service.deactivate_brand("app-1", deleted_by="tester")

    args, kwargs = mock_request.call_args
    assert args[0] == "DELETE"
    assert args[1] == f"{BASE}/v1/ai/admin/brands/app-1"
    assert kwargs["json"] == {"deleted_by": "tester"}


# -- inference config ------------------------------------------------------


def test_create_inference_config(service, mock_request):
    service.create_inference_config(
        "app-1", graph={"nodes": []}, created_by="tester", max_tokens=4096
    )

    args, kwargs = mock_request.call_args
    assert args[0] == "POST"
    assert args[1] == f"{BASE}/v1/ai/admin/brands/app-1/inference-config"
    assert kwargs["json"]["graph"] == {"nodes": []}
    assert kwargs["json"]["max_tokens"] == 4096
    assert kwargs["json"]["created_by"] == "tester"


def test_get_inference_config(service, mock_request):
    service.get_inference_config("app-1")

    args, _ = mock_request.call_args
    assert args == ("GET", f"{BASE}/v1/ai/admin/brands/app-1/inference-config")


def test_update_inference_config(service, mock_request):
    service.update_inference_config("app-1", graph={}, updated_by="tester")

    args, kwargs = mock_request.call_args
    assert args[0] == "PUT"
    assert kwargs["json"] == {"graph": {}, "updated_by": "tester"}


def test_delete_inference_config(service, mock_request):
    service.delete_inference_config("app-1", deleted_by="tester")

    args, kwargs = mock_request.call_args
    assert args[0] == "DELETE"
    assert kwargs["json"] == {"deleted_by": "tester"}


# -- prompts ---------------------------------------------------------------


def test_list_prompts(service, mock_request):
    service.list_prompts("app-1")

    args, _ = mock_request.call_args
    assert args == ("GET", f"{BASE}/v1/ai/admin/brands/app-1/prompts")


def test_create_prompt(service, mock_request):
    service.create_prompt("app-1", "router", "template text", created_by="tester")

    args, kwargs = mock_request.call_args
    assert args[0] == "POST"
    assert args[1] == f"{BASE}/v1/ai/admin/brands/app-1/prompts/router"
    assert kwargs["json"] == {"template": "template text", "created_by": "tester"}


def test_create_prompt_with_variables(service, mock_request):
    service.create_prompt(
        "app-1", "router", "t", created_by="tester", variables={"a": 1}
    )

    _, kwargs = mock_request.call_args
    assert kwargs["json"]["variables"] == {"a": 1}


def test_get_prompt(service, mock_request):
    service.get_prompt("app-1", "router")

    args, _ = mock_request.call_args
    assert args == ("GET", f"{BASE}/v1/ai/admin/brands/app-1/prompts/router")


def test_update_prompt(service, mock_request):
    service.update_prompt("app-1", "router", "new template", updated_by="tester")

    args, kwargs = mock_request.call_args
    assert args[0] == "PUT"
    assert kwargs["json"] == {"template": "new template", "updated_by": "tester"}


def test_delete_prompt(service, mock_request):
    service.delete_prompt("app-1", "router", deleted_by="tester")

    args, kwargs = mock_request.call_args
    assert args[0] == "DELETE"
    assert args[1] == f"{BASE}/v1/ai/admin/brands/app-1/prompts/router"
    assert kwargs["json"] == {"deleted_by": "tester"}
