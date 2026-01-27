"""
Feature definitions for Databricks workspace properties.

This module defines workspace features with their API version compatibility
and workspace type restrictions based on official Microsoft REST API specs.
"""
from dataclasses import dataclass, field
from typing import List, Optional, Callable, Any, Dict


@dataclass
class FeatureDefinition:
    """
    Definition of a workspace feature with version and type compatibility.
    
    Attributes:
        name: Human-readable feature name
        field_path: Dot-notation path in payload (e.g., "properties.publicNetworkAccess")
        min_api_version: Minimum API version that supports this feature
        max_api_version: Maximum API version (None = no upper limit)
        workspace_types: List of workspace types that support this feature
                        ["Serverless", "Hybrid"] or subset
        value_generator: Function to generate the value for this feature
        required_for_types: Workspace types where this feature is REQUIRED
        description: Feature description from API spec
    """
    name: str
    field_path: str
    min_api_version: str
    value_generator: Callable[[str, str], Any]  # (workspace_type, api_version) -> value
    max_api_version: Optional[str] = None
    workspace_types: List[str] = field(default_factory=lambda: ["Serverless", "Hybrid"])
    required_for_types: List[str] = field(default_factory=list)
    description: str = ""


# Value generator functions
def generate_compute_mode(workspace_type: str, api_version: str) -> str:
    """Generate computeMode value based on workspace type."""
    return workspace_type


def generate_public_network_access(workspace_type: str, api_version: str) -> str:
    """Generate publicNetworkAccess value (typically 'Enabled')."""
    return "Enabled"


def generate_managed_resource_group_id(workspace_type: str, api_version: str) -> str:
    """
    Generate managed resource group ID placeholder.
    Note: This should be replaced with actual resource group ID at runtime.
    """
    return "/subscriptions/{subscription_id}/resourceGroups/{workspace_name}-managed-rg"


def generate_enable_no_public_ip(workspace_type: str, api_version: str) -> Dict[str, Any]:
    """Generate enableNoPublicIp parameter structure."""
    return {
        "value": True
    }


def generate_custom_virtual_network_id(workspace_type: str, api_version: str) -> str:
    """
    Generate custom VNet ID placeholder.
    Note: This should be replaced with actual VNet ID at runtime for Hybrid.
    """
    return "/subscriptions/{subscription_id}/resourceGroups/{resource_group}/providers/Microsoft.Network/virtualNetworks/{vnet_name}"


def generate_custom_private_subnet_name(workspace_type: str, api_version: str) -> str:
    """Generate custom private subnet name placeholder."""
    return "private-subnet"


def generate_custom_public_subnet_name(workspace_type: str, api_version: str) -> str:
    """Generate custom public subnet name placeholder."""
    return "public-subnet"


def generate_default_storage_firewall(workspace_type: str, api_version: str) -> str:
    """Generate defaultStorageFirewall value (Enabled/Disabled)."""
    return "Enabled"


def generate_required_nsg_rules(workspace_type: str, api_version: str) -> str:
    """Generate requiredNsgRules value."""
    return "AllRules"


def generate_managed_services_encryption(workspace_type: str, api_version: str) -> Dict[str, Any]:
    """Generate managed services encryption configuration."""
    return {
        "keySource": "Microsoft.Keyvault",
        "keyVaultProperties": {
            "keyVaultUri": "https://{keyvault_name}.vault.azure.net/",
            "keyName": "{key_name}",
            "keyVersion": "{key_version}"
        }
    }


def generate_managed_disk_encryption(workspace_type: str, api_version: str) -> Dict[str, Any]:
    """Generate managed disk encryption configuration (Hybrid only)."""
    return {
        "keySource": "Microsoft.Keyvault",
        "keyVaultProperties": {
            "keyVaultUri": "https://{keyvault_name}.vault.azure.net/",
            "keyName": "{key_name}",
            "keyVersion": "{key_version}"
        },
        "rotationToLatestKeyVersionEnabled": True
    }


# Feature Registry
# Based on Microsoft REST API documentation:
# - 2026-01-01: https://learn.microsoft.com/en-us/rest/api/databricks/workspaces?view=rest-databricks-2026-01-01
# - 2024-05-01: https://learn.microsoft.com/en-us/rest/api/databricks/workspaces?view=rest-databricks-2024-05-01

WORKSPACE_FEATURES: Dict[str, FeatureDefinition] = {
    # Core Properties
    "compute_mode": FeatureDefinition(
        name="Compute Mode",
        field_path="properties.computeMode",
        min_api_version="2026-01-01",
        workspace_types=["Serverless", "Hybrid"],
        required_for_types=["Serverless", "Hybrid"],
        value_generator=generate_compute_mode,
        description="Specifies whether workspace is Serverless or Hybrid. Required in 2026-01-01+."
    ),
    
    "public_network_access": FeatureDefinition(
        name="Public Network Access",
        field_path="properties.publicNetworkAccess",
        min_api_version="2024-05-01",
        workspace_types=["Serverless", "Hybrid"],
        value_generator=generate_public_network_access,
        description="Controls public network access. For Serverless, used for front-end only private link."
    ),
    
    # Managed Resource Group (complex version-dependent rules)
    "managed_resource_group_id": FeatureDefinition(
        name="Managed Resource Group ID",
        field_path="properties.managedResourceGroupId",
        min_api_version="2024-05-01",
        workspace_types=["Hybrid"],  # In 2026-01-01+, only Hybrid
        required_for_types=["Hybrid"],
        value_generator=generate_managed_resource_group_id,
        description="Azure Resource ID for managed resource group. Required for Hybrid in 2026-01-01+, required for all in 2024-05-01."
    ),
    
    # Storage Firewall (Hybrid only in all versions)
    "default_storage_firewall": FeatureDefinition(
        name="Default Storage Firewall",
        field_path="properties.defaultStorageFirewall",
        min_api_version="2024-05-01",
        workspace_types=["Hybrid"],  # ONLY Hybrid
        value_generator=generate_default_storage_firewall,
        description="Storage firewall configuration. NOT allowed in Serverless ComputeMode."
    ),
    
    # Network Parameters (Hybrid only in 2026-01-01+)
    "enable_no_public_ip": FeatureDefinition(
        name="Enable No Public IP",
        field_path="properties.parameters.enableNoPublicIp",
        min_api_version="2024-05-01",
        workspace_types=["Hybrid"],  # In 2026-01-01+, parameters not allowed in Serverless
        value_generator=generate_enable_no_public_ip,
        description="Disables public IP assignment. Not allowed in Serverless ComputeMode in 2026-01-01+."
    ),
    
    "custom_virtual_network_id": FeatureDefinition(
        name="Custom Virtual Network ID",
        field_path="properties.parameters.customVirtualNetworkId",
        min_api_version="2024-05-01",
        workspace_types=["Hybrid"],
        value_generator=generate_custom_virtual_network_id,
        description="Custom VNet for workspace. Not allowed in Serverless ComputeMode in 2026-01-01+."
    ),
    
    "custom_private_subnet_name": FeatureDefinition(
        name="Custom Private Subnet Name",
        field_path="properties.parameters.customPrivateSubnetName",
        min_api_version="2024-05-01",
        workspace_types=["Hybrid"],
        value_generator=generate_custom_private_subnet_name,
        description="Private subnet name. Not allowed in Serverless ComputeMode in 2026-01-01+."
    ),
    
    "custom_public_subnet_name": FeatureDefinition(
        name="Custom Public Subnet Name",
        field_path="properties.parameters.customPublicSubnetName",
        min_api_version="2024-05-01",
        workspace_types=["Hybrid"],
        value_generator=generate_custom_public_subnet_name,
        description="Public subnet name. Not allowed in Serverless ComputeMode in 2026-01-01+."
    ),
    
    "required_nsg_rules": FeatureDefinition(
        name="Required NSG Rules",
        field_path="properties.parameters.requiredNsgRules",
        min_api_version="2024-05-01",
        workspace_types=["Hybrid"],
        value_generator=generate_required_nsg_rules,
        description="NSG rules configuration. Not allowed in Serverless ComputeMode in 2026-01-01+."
    ),
    
    # Encryption
    "encryption_managed_services": FeatureDefinition(
        name="Managed Services Encryption",
        field_path="properties.encryption.entities.managedServices",
        min_api_version="2024-05-01",
        workspace_types=["Serverless", "Hybrid"],
        value_generator=generate_managed_services_encryption,
        description="Customer-managed key encryption for managed services. Supported in both workspace types."
    ),
    
    "encryption_managed_disk": FeatureDefinition(
        name="Managed Disk Encryption",
        field_path="properties.encryption.entities.managedDisk",
        min_api_version="2024-05-01",
        workspace_types=["Hybrid"],  # NOT allowed in Serverless
        value_generator=generate_managed_disk_encryption,
        description="Customer-managed key encryption for managed disks. NOT allowed in Serverless ComputeMode."
    ),
}


def get_supported_features(
    api_version: str,
    workspace_type: str
) -> List[str]:
    """
    Get list of feature keys supported for given API version and workspace type.
    
    Args:
        api_version: API version string (e.g., "2024-05-01")
        workspace_type: Workspace type ("Serverless" or "Hybrid")
    
    Returns:
        List of feature keys that are supported
    
    Example:
        >>> get_supported_features("2026-01-01", "Serverless")
        ['compute_mode', 'public_network_access', 'encryption_managed_services']
    """
    from compakit.utils.api_versions import is_version_supported
    
    supported = []
    
    for key, feature in WORKSPACE_FEATURES.items():
        # Check workspace type compatibility
        if workspace_type not in feature.workspace_types:
            continue
        
        # Check API version compatibility
        if not is_version_supported(
            api_version,
            feature.min_api_version,
            feature.max_api_version
        ):
            continue
        
        supported.append(key)
    
    return supported


def get_required_features(
    api_version: str,
    workspace_type: str
) -> List[str]:
    """
    Get list of feature keys REQUIRED for given API version and workspace type.
    
    Args:
        api_version: API version string
        workspace_type: Workspace type ("Serverless" or "Hybrid")
    
    Returns:
        List of feature keys that are required
    
    Example:
        >>> get_required_features("2026-01-01", "Serverless")
        ['compute_mode']
    """
    from compakit.utils.api_versions import is_version_supported
    
    required = []
    
    for key, feature in WORKSPACE_FEATURES.items():
        # Check if required for this workspace type
        if workspace_type not in feature.required_for_types:
            continue
        
        # Check API version compatibility
        if not is_version_supported(
            api_version,
            feature.min_api_version,
            feature.max_api_version
        ):
            continue
        
        required.append(key)
    
    return required
