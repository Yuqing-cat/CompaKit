"""
Feature-based workspace payload builder.

This module provides a new payload builder that uses the feature registry
to construct workspace payloads with proper API version and type compatibility.
"""
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field

from compakit.payloads.features import (
    WORKSPACE_FEATURES,
    get_supported_features,
    get_required_features
)
from compakit.utils.api_versions import set_nested_value


@dataclass
class PayloadBuildResult:
    """
    Result of building a workspace payload with features.
    
    Attributes:
        payload: The generated workspace payload dictionary
        applied_features: List of feature keys that were applied
        skipped_features: List of (feature_key, reason) tuples for skipped features
        warnings: List of warning messages
    """
    payload: Dict[str, Any]
    applied_features: List[str] = field(default_factory=list)
    skipped_features: List[tuple] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


class FeatureBasedPayloadBuilder:
    """
    Builder for constructing workspace payloads using feature definitions.
    
    This builder respects API version compatibility and workspace type restrictions
    when applying features to payloads.
    """
    
    def __init__(
        self,
        subscription_id: str,
        resource_group: str,
        location: str
    ):
        """
        Initialize payload builder.
        
        Args:
            subscription_id: Azure subscription ID
            resource_group: Resource group name
            location: Azure region
        """
        self.subscription_id = subscription_id
        self.resource_group = resource_group
        self.location = location
    
    def build_workspace_payload(
        self,
        workspace_name: str,
        workspace_type: str,
        api_version: str,
        feature_keys: Optional[List[str]] = None,
        custom_values: Optional[Dict[str, Any]] = None
    ) -> PayloadBuildResult:
        """
        Build workspace creation payload with specified features.
        
        Args:
            workspace_name: Name of the workspace to create
            workspace_type: "Serverless" or "Hybrid"
            api_version: API version string (e.g., "2026-01-01")
            feature_keys: List of feature keys to include (None = all supported)
            custom_values: Dictionary mapping feature keys to custom values
                          (overrides generated values)
        
        Returns:
            PayloadBuildResult with payload and metadata
        
        Example:
            >>> builder = FeatureBasedPayloadBuilder(
            ...     subscription_id="sub-123",
            ...     resource_group="my-rg",
            ...     location="eastus2euap"
            ... )
            >>> result = builder.build_workspace_payload(
            ...     workspace_name="test-ws",
            ...     workspace_type="Serverless",
            ...     api_version="2026-01-01",
            ...     feature_keys=["compute_mode", "public_network_access"]
            ... )
            >>> result.payload['properties']['computeMode']
            'Serverless'
        """
        custom_values = custom_values or {}
        
        # Start with base payload
        payload = {
            "location": self.location,
            "properties": {}
        }
        
        result = PayloadBuildResult(payload=payload)
        
        # Determine which features to apply
        if feature_keys is None:
            # Apply all supported features
            features_to_apply = get_supported_features(api_version, workspace_type)
        else:
            # Use specified features, but validate they're supported
            features_to_apply = []
            supported = get_supported_features(api_version, workspace_type)
            
            for key in feature_keys:
                if key not in WORKSPACE_FEATURES:
                    result.warnings.append(
                        f"Feature '{key}' not found in registry, skipping"
                    )
                    continue
                
                if key not in supported:
                    feature = WORKSPACE_FEATURES[key]
                    if workspace_type not in feature.workspace_types:
                        reason = f"Not supported for {workspace_type} workspace"
                    else:
                        reason = f"Not supported in API version {api_version}"
                    
                    result.skipped_features.append((key, reason))
                    continue
                
                features_to_apply.append(key)
        
        # Check for required features
        required = get_required_features(api_version, workspace_type)
        missing_required = set(required) - set(features_to_apply)
        
        if missing_required:
            # Auto-add required features
            for key in missing_required:
                features_to_apply.append(key)
                result.warnings.append(
                    f"Auto-added required feature: {key}"
                )
        
        # Apply features
        for key in features_to_apply:
            feature = WORKSPACE_FEATURES[key]
            
            # Get value (custom or generated)
            if key in custom_values:
                value = custom_values[key]
            else:
                # Generate value
                value = feature.value_generator(workspace_type, api_version)
                
                # Replace placeholders with actual values
                value = self._replace_placeholders(value, workspace_name)
            
            # Set value in payload
            set_nested_value(payload, feature.field_path, value)
            result.applied_features.append(key)
        
        return result
    
    def _replace_placeholders(
        self,
        value: Any,
        workspace_name: str
    ) -> Any:
        """
        Replace placeholder strings in values with actual runtime values.
        
        Args:
            value: Value that may contain placeholders
            workspace_name: Workspace name for placeholder replacement
        
        Returns:
            Value with placeholders replaced
        """
        if isinstance(value, str):
            return (value
                    .replace("{subscription_id}", self.subscription_id)
                    .replace("{resource_group}", self.resource_group)
                    .replace("{workspace_name}", workspace_name))
        
        elif isinstance(value, dict):
            return {
                k: self._replace_placeholders(v, workspace_name)
                for k, v in value.items()
            }
        
        elif isinstance(value, list):
            return [
                self._replace_placeholders(item, workspace_name)
                for item in value
            ]
        
        return value
    
    def build_minimal_payload(
        self,
        workspace_name: str,
        workspace_type: str,
        api_version: str
    ) -> PayloadBuildResult:
        """
        Build minimal valid payload with only required features.
        
        Args:
            workspace_name: Name of the workspace
            workspace_type: "Serverless" or "Hybrid"
            api_version: API version string
        
        Returns:
            PayloadBuildResult with minimal payload
        
        Example:
            >>> builder = FeatureBasedPayloadBuilder(
            ...     subscription_id="sub-123",
            ...     resource_group="my-rg",
            ...     location="eastus2euap"
            ... )
            >>> result = builder.build_minimal_payload(
            ...     workspace_name="minimal-ws",
            ...     workspace_type="Serverless",
            ...     api_version="2026-01-01"
            ... )
            >>> # Only required features will be in payload
            >>> 'computeMode' in result.payload['properties']
            True
        """
        required = get_required_features(api_version, workspace_type)
        
        return self.build_workspace_payload(
            workspace_name=workspace_name,
            workspace_type=workspace_type,
            api_version=api_version,
            feature_keys=required
        )
    
    def build_full_payload(
        self,
        workspace_name: str,
        workspace_type: str,
        api_version: str,
        exclude_features: Optional[List[str]] = None
    ) -> PayloadBuildResult:
        """
        Build payload with all supported features.
        
        Args:
            workspace_name: Name of the workspace
            workspace_type: "Serverless" or "Hybrid"
            api_version: API version string
            exclude_features: List of feature keys to exclude
        
        Returns:
            PayloadBuildResult with comprehensive payload
        """
        exclude_features = exclude_features or []
        
        # Get all supported features
        all_features = get_supported_features(api_version, workspace_type)
        
        # Filter out excluded features
        features_to_apply = [
            key for key in all_features
            if key not in exclude_features
        ]
        
        return self.build_workspace_payload(
            workspace_name=workspace_name,
            workspace_type=workspace_type,
            api_version=api_version,
            feature_keys=features_to_apply
        )
    
    def get_compatibility_report(
        self,
        workspace_type: str,
        api_versions: List[str]
    ) -> Dict[str, Any]:
        """
        Generate compatibility report showing which features are supported
        across multiple API versions.
        
        Args:
            workspace_type: "Serverless" or "Hybrid"
            api_versions: List of API versions to compare
        
        Returns:
            Dictionary with compatibility matrix
        
        Example:
            >>> builder = FeatureBasedPayloadBuilder("sub", "rg", "eastus")
            >>> report = builder.get_compatibility_report(
            ...     workspace_type="Serverless",
            ...     api_versions=["2024-05-01", "2026-01-01"]
            ... )
            >>> report['features']['compute_mode']['2026-01-01']
            True
            >>> report['features']['compute_mode']['2024-05-01']
            False
        """
        report = {
            "workspace_type": workspace_type,
            "api_versions": api_versions,
            "features": {}
        }
        
        for key, feature in WORKSPACE_FEATURES.items():
            feature_report = {
                "name": feature.name,
                "description": feature.description,
                "field_path": feature.field_path,
                "supported_in": {}
            }
            
            for version in api_versions:
                supported_features = get_supported_features(version, workspace_type)
                feature_report["supported_in"][version] = key in supported_features
            
            report["features"][key] = feature_report
        
        return report


def print_build_result(result: PayloadBuildResult) -> None:
    """
    Pretty-print PayloadBuildResult for debugging.
    
    Args:
        result: PayloadBuildResult to print
    """
    print("=== Payload Build Result ===")
    print(f"\nApplied Features ({len(result.applied_features)}):")
    for key in result.applied_features:
        feature = WORKSPACE_FEATURES.get(key)
        if feature:
            print(f"  ✓ {key}: {feature.name}")
    
    if result.skipped_features:
        print(f"\nSkipped Features ({len(result.skipped_features)}):")
        for key, reason in result.skipped_features:
            feature = WORKSPACE_FEATURES.get(key)
            name = feature.name if feature else key
            print(f"  ✗ {key}: {name} - {reason}")
    
    if result.warnings:
        print(f"\nWarnings ({len(result.warnings)}):")
        for warning in result.warnings:
            print(f"  ⚠ {warning}")
    
    print(f"\nPayload Properties:")
    import json
    print(json.dumps(result.payload.get("properties", {}), indent=2))
