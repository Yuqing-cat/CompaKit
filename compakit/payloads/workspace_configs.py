"""
Enhanced payload generators with template support
"""
from typing import Dict, Any, Optional
import json
from pathlib import Path
from datetime import datetime


def _parse_api_version(api_version: str) -> datetime:
    """
    Parse API version string to datetime for comparison.
    Handles formats like: 2024-05-01, 2025-06-01-preview
    """
    # Remove '-preview' suffix if present
    version_date = api_version.replace('-preview', '')
    return datetime.strptime(version_date, '%Y-%m-%d')


def build_create_payload(workspace_type: str, location: str, 
                        subscription_id: Optional[str] = None,
                        resource_group: Optional[str] = None,
                        api_version: Optional[str] = None,
                        custom_props: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Build workspace creation payload with optional customizations.
    
    API Version Considerations:
    - Before 2025-06-01-preview: computeMode property did not exist, all workspaces were Hybrid
    - 2025-06-01-preview and later: computeMode property introduced, supports "Serverless"
    
    Args:
        workspace_type: "Serverless" or "Hybrid"
        location: Azure region
        subscription_id: Required for Hybrid
        resource_group: Required for Hybrid
        api_version: API version for the request (e.g., "2024-05-01", "2025-06-01-preview")
        custom_props: Additional properties to merge
    
    Raises:
        ValueError: If Serverless workspace requested with API version before 2025-06-01-preview
    """
    base_payload = {
        "location": location,
        "sku": {"name": "premium"},
        "tags": {}
    }
    
    # Determine if computeMode property is supported
    supports_compute_mode = True
    if api_version:
        try:
            version_date = _parse_api_version(api_version)
            compute_mode_introduced = datetime(2025, 6, 1)
            supports_compute_mode = version_date >= compute_mode_introduced
        except ValueError:
            # If we can't parse the version, assume modern API
            supports_compute_mode = True
    
    if workspace_type.lower() == "serverless":
        if not supports_compute_mode:
            raise ValueError(
                f"Serverless workspace requires API version 2025-06-01-preview or later. "
                f"Current API version: {api_version}. "
                f"Serverless compute mode was not available in older API versions."
            )
        base_payload["properties"] = {"computeMode": "Serverless"}
    elif workspace_type.lower() == "hybrid":
        if not subscription_id or not resource_group:
            raise ValueError("Hybrid workspace requires subscription_id and resource_group")
        
        if supports_compute_mode:
            # Modern API: can optionally include computeMode (though it's the default)
            base_payload["properties"] = {
                "managedResourceGroupId": f"/subscriptions/{subscription_id}/resourceGroups/{resource_group}-managed"
            }
        else:
            # Legacy API: computeMode property does not exist, only set managedResourceGroupId
            base_payload["properties"] = {
                "managedResourceGroupId": f"/subscriptions/{subscription_id}/resourceGroups/{resource_group}-managed"
            }
    else:
        raise ValueError(f"Unknown workspace_type: {workspace_type}")
    
    # Merge custom properties
    if custom_props:
        base_payload["properties"].update(custom_props)
    
    return base_payload


def build_patch_tags(run_id: str, additional_tags: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    """Build tags for PATCH operation"""
    tags = {"owner": "baseline", "run": run_id}
    if additional_tags:
        tags.update(additional_tags)
    return tags


class PayloadVariation:
    """Generate payload variations for testing"""
    
    @staticmethod
    def with_different_skus(base_payload: Dict[str, Any]) -> list:
        """Generate variations with different SKU tiers"""
        variations = []
        for sku in ["standard", "premium", "trial"]:
            payload = base_payload.copy()
            payload["sku"] = {"name": sku}
            variations.append((f"sku_{sku}", payload))
        return variations
    
    @staticmethod
    def with_different_tags(base_payload: Dict[str, Any]) -> list:
        """Generate variations with different tag sets"""
        tag_sets = [
            {"env": "dev", "team": "platform"},
            {"env": "prod", "team": "data"},
            {"env": "test", "owner": "automation"}
        ]
        variations = []
        for i, tags in enumerate(tag_sets):
            payload = base_payload.copy()
            payload["tags"] = tags
            variations.append((f"tags_set_{i+1}", payload))
        return variations
    
    @staticmethod
    def with_custom_properties(base_payload: Dict[str, Any], 
                               prop_variations: Dict[str, list]) -> list:
        """
        Generate variations with different property values.
        
        Example:
            prop_variations = {
                "publicNetworkAccess": ["Enabled", "Disabled"],
                "requiredNsgRules": ["AllRules", "NoAzureDatabricksRules"]
            }
        """
        variations = []
        for prop_name, values in prop_variations.items():
            for value in values:
                payload = base_payload.copy()
                if "properties" not in payload:
                    payload["properties"] = {}
                payload["properties"][prop_name] = value
                variations.append((f"{prop_name}_{value}", payload))
        return variations


class PayloadTemplate:
    """Load and manage payload templates"""
    
    def __init__(self, template_dir: Optional[Path] = None):
        self.template_dir = template_dir or Path(__file__).parent / "templates"
    
    def load_template(self, name: str) -> Dict[str, Any]:
        """Load a JSON template by name"""
        template_path = self.template_dir / f"{name}.json"
        if not template_path.exists():
            raise FileNotFoundError(f"Template not found: {template_path}")
        
        with open(template_path, 'r') as f:
            return json.load(f)
    
    def apply_parameters(self, template: Dict[str, Any], 
                        params: Dict[str, Any]) -> Dict[str, Any]:
        """Apply parameters to a template (simple string replacement)"""
        template_str = json.dumps(template)
        for key, value in params.items():
            placeholder = f"${{{key}}}"
            template_str = template_str.replace(placeholder, str(value))
        return json.loads(template_str)
