"""
Admin service for brand registration, inference config and node prompts.

Covers 14 operations under /v1/ai/admin/brands/*.

WARNING: these endpoints change live brand configuration in production.
`update_*` and `delete_*` mutate or deactivate real resources. The test suite
only exercises these against mocked requests.
"""
import logging
from typing import Any, Dict, List, Optional

from ._http import request_json
from .auth import CognitoAuth

logger = logging.getLogger(__name__)


class AdminBrandsService:
    """
    Admin operations on brands, their inference config and node prompts.

    Example:
        admin = AdminBrandsService(auth=auth, base_url="https://api.ai.informa.com")
        brands = admin.list_brands(status="active", limit=20)
    """

    def __init__(self, auth: CognitoAuth, base_url: str):
        """
        Initialize the admin brands service.

        Args:
            auth: Cognito authentication instance
            base_url: API base URL
        """
        self.auth = auth
        self.base_url = base_url.rstrip('/')

    # -- brands ------------------------------------------------------------

    def register_brand(
        self,
        brand_name: str,
        s3_raw_prefix: str,
        s3_processed_prefix: str,
        knowledge_base_id: str,
        kb_region: str,
        supported_formats: List[str],
        md_template: str,
        alert_from_email: str,
        alert_to_email: str,
        success_email_template: str,
        failure_email_template: str,
        created_by: str,
        cognito_client_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Register a new brand.

        POST /v1/ai/admin/brands

        Returns:
            Dict[str, Any]: Created brand record.
        """
        body: Dict[str, Any] = {
            "brand_name": brand_name,
            "s3_raw_prefix": s3_raw_prefix,
            "s3_processed_prefix": s3_processed_prefix,
            "knowledge_base_id": knowledge_base_id,
            "kb_region": kb_region,
            "supported_formats": supported_formats,
            "md_template": md_template,
            "alert_from_email": alert_from_email,
            "alert_to_email": alert_to_email,
            "success_email_template": success_email_template,
            "failure_email_template": failure_email_template,
            "created_by": created_by,
        }
        if cognito_client_id is not None:
            body["cognito_client_id"] = cognito_client_id

        return request_json(self.auth, "POST", f"{self.base_url}/v1/ai/admin/brands", json=body)

    def list_brands(
        self,
        status: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        List brands.

        GET /v1/ai/admin/brands

        Returns:
            Dict[str, Any]: Paginated brand records.
        """
        params = {
            k: v
            for k, v in (("status", status), ("limit", limit), ("offset", offset))
            if v is not None
        }
        return request_json(
            self.auth, "GET", f"{self.base_url}/v1/ai/admin/brands", params=params or None
        )

    def get_brand(self, app_id: str) -> Dict[str, Any]:
        """
        Fetch one brand.

        GET /v1/ai/admin/brands/{app_id}

        Returns:
            Dict[str, Any]: Brand record.
        """
        return request_json(self.auth, "GET", f"{self.base_url}/v1/ai/admin/brands/{app_id}")

    def update_brand(self, app_id: str, updated_by: str, **fields: Any) -> Dict[str, Any]:
        """
        Update a brand. Only the fields you pass are sent.

        PUT /v1/ai/admin/brands/{app_id}

        Args:
            app_id: Application ID
            updated_by: Who made the change (required by the API)
            **fields: Any of brand_name, s3_raw_prefix, s3_processed_prefix,
                knowledge_base_id, kb_region, cognito_client_id,
                supported_formats, md_template, alert_from_email,
                alert_to_email, success_email_template,
                failure_email_template, status

        Returns:
            Dict[str, Any]: Updated brand record.
        """
        body = {**fields, "updated_by": updated_by}
        return request_json(
            self.auth, "PUT", f"{self.base_url}/v1/ai/admin/brands/{app_id}", json=body
        )

    def deactivate_brand(self, app_id: str, deleted_by: str) -> Dict[str, Any]:
        """
        Deactivate a brand.

        DELETE /v1/ai/admin/brands/{app_id}

        Args:
            app_id: Application ID
            deleted_by: Who made the change (required by the API)

        Returns:
            Dict[str, Any]: API response.
        """
        return request_json(
            self.auth,
            "DELETE",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}",
            json={"deleted_by": deleted_by},
        )

    # -- inference config --------------------------------------------------

    def create_inference_config(
        self, app_id: str, graph: Dict[str, Any], created_by: str, **fields: Any
    ) -> Dict[str, Any]:
        """
        Create a brand's inference config.

        POST /v1/ai/admin/brands/{app_id}/inference-config

        Args:
            app_id: Application ID
            graph: Inference graph (required)
            created_by: Who made the change (required)
            **fields: Any of primary_model_name, primary_model_provider,
                fallback_model_name, fallback_model_provider, max_tokens,
                temperature, enable_guardrails, kb_number_of_results,
                kb_rerank_model_name, kb_rerank_top_k, access_metadata_keys,
                node_llm_overrides

        Returns:
            Dict[str, Any]: Created config.
        """
        body = {**fields, "graph": graph, "created_by": created_by}
        return request_json(
            self.auth,
            "POST",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}/inference-config",
            json=body,
        )

    def get_inference_config(self, app_id: str) -> Dict[str, Any]:
        """
        Fetch a brand's inference config.

        GET /v1/ai/admin/brands/{app_id}/inference-config

        Returns:
            Dict[str, Any]: Inference config.
        """
        return request_json(
            self.auth, "GET", f"{self.base_url}/v1/ai/admin/brands/{app_id}/inference-config"
        )

    def update_inference_config(
        self, app_id: str, graph: Dict[str, Any], updated_by: str, **fields: Any
    ) -> Dict[str, Any]:
        """
        Update a brand's inference config.

        PUT /v1/ai/admin/brands/{app_id}/inference-config

        Args:
            app_id: Application ID
            graph: Inference graph (required)
            updated_by: Who made the change (required)
            **fields: Same optional fields as create_inference_config

        Returns:
            Dict[str, Any]: Updated config.
        """
        body = {**fields, "graph": graph, "updated_by": updated_by}
        return request_json(
            self.auth,
            "PUT",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}/inference-config",
            json=body,
        )

    def delete_inference_config(self, app_id: str, deleted_by: str) -> Dict[str, Any]:
        """
        Delete a brand's inference config.

        DELETE /v1/ai/admin/brands/{app_id}/inference-config

        Returns:
            Dict[str, Any]: API response.
        """
        return request_json(
            self.auth,
            "DELETE",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}/inference-config",
            json={"deleted_by": deleted_by},
        )

    # -- node prompts ------------------------------------------------------

    def list_prompts(self, app_id: str) -> Dict[str, Any]:
        """
        List a brand's node prompts.

        GET /v1/ai/admin/brands/{app_id}/prompts

        Returns:
            Dict[str, Any]: Prompt records.
        """
        return request_json(
            self.auth, "GET", f"{self.base_url}/v1/ai/admin/brands/{app_id}/prompts"
        )

    def create_prompt(
        self,
        app_id: str,
        node_name: str,
        template: str,
        created_by: str,
        variables: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Create a node prompt.

        POST /v1/ai/admin/brands/{app_id}/prompts/{node_name}

        Returns:
            Dict[str, Any]: Created prompt.
        """
        body: Dict[str, Any] = {"template": template, "created_by": created_by}
        if variables is not None:
            body["variables"] = variables
        return request_json(
            self.auth,
            "POST",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}/prompts/{node_name}",
            json=body,
        )

    def get_prompt(self, app_id: str, node_name: str) -> Dict[str, Any]:
        """
        Fetch one node prompt.

        GET /v1/ai/admin/brands/{app_id}/prompts/{node_name}

        Returns:
            Dict[str, Any]: Prompt record.
        """
        return request_json(
            self.auth,
            "GET",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}/prompts/{node_name}",
        )

    def update_prompt(
        self,
        app_id: str,
        node_name: str,
        template: str,
        updated_by: str,
        variables: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Update a node prompt.

        PUT /v1/ai/admin/brands/{app_id}/prompts/{node_name}

        Returns:
            Dict[str, Any]: Updated prompt.
        """
        body: Dict[str, Any] = {"template": template, "updated_by": updated_by}
        if variables is not None:
            body["variables"] = variables
        return request_json(
            self.auth,
            "PUT",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}/prompts/{node_name}",
            json=body,
        )

    def delete_prompt(self, app_id: str, node_name: str, deleted_by: str) -> Dict[str, Any]:
        """
        Delete a node prompt.

        DELETE /v1/ai/admin/brands/{app_id}/prompts/{node_name}

        Returns:
            Dict[str, Any]: API response.
        """
        return request_json(
            self.auth,
            "DELETE",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}/prompts/{node_name}",
            json={"deleted_by": deleted_by},
        )
