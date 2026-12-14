"""
Admin service for widget features, branding and auth config.

Covers 17 operations: the per-brand widget settings under
/v1/ai/admin/brands/{app_id}/widget/* and the global feature catalogue under
/v1/ai/admin/widget/features.

WARNING: these endpoints change live widget configuration in production.
`update_*` and `delete_*` mutate or deactivate real resources. The test suite
only exercises these against mocked requests.
"""
import logging
from typing import Any, Dict, Optional

from ._http import request_json
from .auth import CognitoAuth

logger = logging.getLogger(__name__)


class AdminWidgetService:
    """
    Admin operations on widget features, branding and auth config.

    Example:
        admin = AdminWidgetService(auth=auth, base_url="https://api.ai.informa.com")
        features = admin.list_brand_features(app_id="0346dfbd-...")
    """

    def __init__(self, auth: CognitoAuth, base_url: str):
        """
        Initialize the admin widget service.

        Args:
            auth: Cognito authentication instance
            base_url: API base URL
        """
        self.auth = auth
        self.base_url = base_url.rstrip('/')

    # -- per-brand features ------------------------------------------------

    def list_brand_features(self, app_id: str) -> Dict[str, Any]:
        """
        List the features enabled for a brand.

        GET /v1/ai/admin/brands/{app_id}/widget/features

        Returns:
            Dict[str, Any]: Feature records.
        """
        return request_json(
            self.auth, "GET", f"{self.base_url}/v1/ai/admin/brands/{app_id}/widget/features"
        )

    def enable_brand_feature(
        self, app_id: str, feature_id: str, created_by: str
    ) -> Dict[str, Any]:
        """
        Enable a feature for a brand.

        POST /v1/ai/admin/brands/{app_id}/widget/features/{feature_id}

        Returns:
            Dict[str, Any]: API response.
        """
        return request_json(
            self.auth,
            "POST",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}/widget/features/{feature_id}",
            json={"created_by": created_by},
        )

    def disable_brand_feature(
        self, app_id: str, feature_id: str, deleted_by: str
    ) -> Dict[str, Any]:
        """
        Disable a feature for a brand.

        DELETE /v1/ai/admin/brands/{app_id}/widget/features/{feature_id}

        Returns:
            Dict[str, Any]: API response.
        """
        return request_json(
            self.auth,
            "DELETE",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}/widget/features/{feature_id}",
            json={"deleted_by": deleted_by},
        )

    # -- per-brand branding ------------------------------------------------

    def create_branding(
        self, app_id: str, branding_name: str, created_by: str, **fields: Any
    ) -> Dict[str, Any]:
        """
        Create widget branding for a brand.

        POST /v1/ai/admin/brands/{app_id}/widget/branding

        Args:
            app_id: Application ID
            branding_name: Branding name (required)
            created_by: Who made the change (required)
            **fields: Any of header_title, welcome_message, input_placeholder,
                disclaimer, logo_url, body_background_image_url,
                header_gradient_start, header_gradient_end, body_gradient_start,
                body_gradient_end, widget_border_color, widget_width,
                widget_height, history_drawer_width

        Returns:
            Dict[str, Any]: Created branding.
        """
        body = {**fields, "branding_name": branding_name, "created_by": created_by}
        return request_json(
            self.auth,
            "POST",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}/widget/branding",
            json=body,
        )

    def get_branding(self, app_id: str) -> Dict[str, Any]:
        """
        Fetch a brand's widget branding.

        GET /v1/ai/admin/brands/{app_id}/widget/branding

        Returns:
            Dict[str, Any]: Branding record.
        """
        return request_json(
            self.auth, "GET", f"{self.base_url}/v1/ai/admin/brands/{app_id}/widget/branding"
        )

    def update_branding(self, app_id: str, updated_by: str, **fields: Any) -> Dict[str, Any]:
        """
        Update a brand's widget branding.

        PUT /v1/ai/admin/brands/{app_id}/widget/branding

        Args:
            app_id: Application ID
            updated_by: Who made the change (required)
            **fields: Any of branding_name, header_title, welcome_message,
                input_placeholder, disclaimer, logo_url,
                body_background_image_url, header_gradient_start,
                header_gradient_end, body_gradient_start, body_gradient_end,
                widget_border_color, widget_width, widget_height,
                history_drawer_width

        Returns:
            Dict[str, Any]: Updated branding.
        """
        body = {**fields, "updated_by": updated_by}
        return request_json(
            self.auth,
            "PUT",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}/widget/branding",
            json=body,
        )

    def delete_branding(self, app_id: str, deleted_by: str) -> Dict[str, Any]:
        """
        Delete a brand's widget branding.

        DELETE /v1/ai/admin/brands/{app_id}/widget/branding

        Returns:
            Dict[str, Any]: API response.
        """
        return request_json(
            self.auth,
            "DELETE",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}/widget/branding",
            json={"deleted_by": deleted_by},
        )

    # -- per-brand auth config ---------------------------------------------

    def create_auth_config(
        self,
        app_id: str,
        type_: str,
        brand_auth_cookie: str,
        widget_auth_cookie: str,
        api_url: str,
        created_by: str,
        http_method: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Create a widget auth config for a brand.

        POST /v1/ai/admin/brands/{app_id}/widget/auth-config

        Args:
            app_id: Application ID
            type_: Auth type (required). Sent as the 'type' key.
            brand_auth_cookie: Brand auth cookie name (required)
            widget_auth_cookie: Widget auth cookie name (required)
            api_url: Auth API URL (required)
            created_by: Who made the change (required)
            http_method: Optional HTTP method for the auth call

        Returns:
            Dict[str, Any]: Created auth config.
        """
        body: Dict[str, Any] = {
            "type": type_,
            "brand_auth_cookie": brand_auth_cookie,
            "widget_auth_cookie": widget_auth_cookie,
            "api_url": api_url,
            "created_by": created_by,
        }
        if http_method is not None:
            body["http_method"] = http_method
        return request_json(
            self.auth,
            "POST",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}/widget/auth-config",
            json=body,
        )

    def list_auth_configs(self, app_id: str) -> Dict[str, Any]:
        """
        List a brand's widget auth configs.

        GET /v1/ai/admin/brands/{app_id}/widget/auth-config

        Returns:
            Dict[str, Any]: Auth config records.
        """
        return request_json(
            self.auth,
            "GET",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}/widget/auth-config",
        )

    def get_auth_config(self, app_id: str, config_id: str) -> Dict[str, Any]:
        """
        Fetch one widget auth config.

        GET /v1/ai/admin/brands/{app_id}/widget/auth-config/{id}

        Returns:
            Dict[str, Any]: Auth config record.
        """
        return request_json(
            self.auth,
            "GET",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}/widget/auth-config/{config_id}",
        )

    def update_auth_config(
        self, app_id: str, config_id: str, updated_by: str, **fields: Any
    ) -> Dict[str, Any]:
        """
        Update a widget auth config.

        PUT /v1/ai/admin/brands/{app_id}/widget/auth-config/{id}

        Args:
            app_id: Application ID
            config_id: Auth config ID
            updated_by: Who made the change (required)
            **fields: Any of brand_auth_cookie, widget_auth_cookie, api_url,
                http_method

        Returns:
            Dict[str, Any]: Updated auth config.
        """
        body = {**fields, "updated_by": updated_by}
        return request_json(
            self.auth,
            "PUT",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}/widget/auth-config/{config_id}",
            json=body,
        )

    def delete_auth_config(
        self, app_id: str, config_id: str, deleted_by: str
    ) -> Dict[str, Any]:
        """
        Delete a widget auth config.

        DELETE /v1/ai/admin/brands/{app_id}/widget/auth-config/{id}

        Returns:
            Dict[str, Any]: API response.
        """
        return request_json(
            self.auth,
            "DELETE",
            f"{self.base_url}/v1/ai/admin/brands/{app_id}/widget/auth-config/{config_id}",
            json={"deleted_by": deleted_by},
        )

    # -- global feature catalogue ------------------------------------------

    def list_features(
        self,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        include_deleted: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        List the global widget feature catalogue.

        GET /v1/ai/admin/widget/features

        Returns:
            Dict[str, Any]: Feature records.
        """
        params = {
            k: v
            for k, v in (
                ("limit", limit),
                ("offset", offset),
                ("include_deleted", include_deleted),
            )
            if v is not None
        }
        return request_json(
            self.auth, "GET", f"{self.base_url}/v1/ai/admin/widget/features", params=params or None
        )

    def create_feature(
        self,
        feature_key: str,
        feature_name: str,
        created_by: str,
        description: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Create a global widget feature.

        POST /v1/ai/admin/widget/features

        Returns:
            Dict[str, Any]: Created feature.
        """
        body: Dict[str, Any] = {
            "feature_key": feature_key,
            "feature_name": feature_name,
            "created_by": created_by,
        }
        if description is not None:
            body["description"] = description
        return request_json(
            self.auth, "POST", f"{self.base_url}/v1/ai/admin/widget/features", json=body
        )

    def get_feature(self, feature_id: str) -> Dict[str, Any]:
        """
        Fetch one global widget feature.

        GET /v1/ai/admin/widget/features/{feature_id}

        Returns:
            Dict[str, Any]: Feature record.
        """
        return request_json(
            self.auth, "GET", f"{self.base_url}/v1/ai/admin/widget/features/{feature_id}"
        )

    def update_feature(
        self,
        feature_id: str,
        updated_by: str,
        feature_name: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Update a global widget feature.

        PUT /v1/ai/admin/widget/features/{feature_id}

        Returns:
            Dict[str, Any]: Updated feature.
        """
        body: Dict[str, Any] = {"updated_by": updated_by}
        if feature_name is not None:
            body["feature_name"] = feature_name
        if description is not None:
            body["description"] = description
        return request_json(
            self.auth,
            "PUT",
            f"{self.base_url}/v1/ai/admin/widget/features/{feature_id}",
            json=body,
        )

    def delete_feature(self, feature_id: str, deleted_by: str) -> Dict[str, Any]:
        """
        Delete a global widget feature.

        DELETE /v1/ai/admin/widget/features/{feature_id}

        Returns:
            Dict[str, Any]: API response.
        """
        return request_json(
            self.auth,
            "DELETE",
            f"{self.base_url}/v1/ai/admin/widget/features/{feature_id}",
            json={"deleted_by": deleted_by},
        )
