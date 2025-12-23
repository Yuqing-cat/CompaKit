"""
ARM template builders for complex Databricks deployments
"""
from typing import Dict, Any, List, Optional


def build_vnet_template(
    vnet_name: str,
    location: str,
    address_prefix: str = "10.179.0.0/16",
    private_subnet_prefix: str = "10.179.0.0/18",
    public_subnet_prefix: str = "10.179.64.0/18",
    pe_subnet_prefix: str = "10.179.255.0/24"
) -> Dict[str, Any]:
    """
    Build ARM template for VNet with Databricks delegation
    
    Creates:
    - Virtual Network
    - Private subnet (delegated to Databricks)
    - Public subnet (delegated to Databricks)
    - Private endpoint subnet
    """
    return {
        "type": "Microsoft.Network/virtualNetworks",
        "apiVersion": "2023-05-01",
        "name": vnet_name,
        "location": location,
        "properties": {
            "addressSpace": {
                "addressPrefixes": [address_prefix]
            },
            "subnets": [
                {
                    "name": "private-subnet",
                    "properties": {
                        "addressPrefix": private_subnet_prefix,
                        "delegations": [
                            {
                                "name": "databricks-delegation-private",
                                "properties": {
                                    "serviceName": "Microsoft.Databricks/workspaces"
                                }
                            }
                        ]
                    }
                },
                {
                    "name": "public-subnet",
                    "properties": {
                        "addressPrefix": public_subnet_prefix,
                        "delegations": [
                            {
                                "name": "databricks-delegation-public",
                                "properties": {
                                    "serviceName": "Microsoft.Databricks/workspaces"
                                }
                            }
                        ]
                    }
                },
                {
                    "name": "pe-subnet",
                    "properties": {
                        "addressPrefix": pe_subnet_prefix,
                        "privateEndpointNetworkPolicies": "Disabled"
                    }
                }
            ]
        }
    }


def build_workspace_with_vnet_template(
    workspace_name: str,
    location: str,
    vnet_id: str,
    private_subnet_name: str = "private-subnet",
    public_subnet_name: str = "public-subnet",
    sku: str = "premium",
    public_network_access: str = "Disabled"
) -> Dict[str, Any]:
    """
    Build ARM template for Databricks workspace with VNet injection
    """
    return {
        "type": "Microsoft.Databricks/workspaces",
        "apiVersion": "2026-01-01",
        "name": workspace_name,
        "location": location,
        "dependsOn": [
            vnet_id
        ],
        "sku": {
            "name": sku
        },
        "properties": {
            "publicNetworkAccess": public_network_access,
            "requiredNsgRules": "NoAzureDatabricksRules",
            "parameters": {
                "customVirtualNetworkId": {
                    "value": vnet_id
                },
                "customPrivateSubnetName": {
                    "value": private_subnet_name
                },
                "customPublicSubnetName": {
                    "value": public_subnet_name
                }
            }
        }
    }


def build_private_endpoint_template(
    pe_name: str,
    location: str,
    subnet_id: str,
    workspace_id: str,
    group_id: str = "databricks_ui_api"
) -> Dict[str, Any]:
    """
    Build ARM template for private endpoint
    
    Args:
        group_id: 'databricks_ui_api' or 'browser_authentication'
    """
    return {
        "type": "Microsoft.Network/privateEndpoints",
        "apiVersion": "2023-05-01",
        "name": pe_name,
        "location": location,
        "properties": {
            "subnet": {
                "id": subnet_id
            },
            "privateLinkServiceConnections": [
                {
                    "name": f"{pe_name}-connection",
                    "properties": {
                        "privateLinkServiceId": workspace_id,
                        "groupIds": [group_id]
                    }
                }
            ]
        }
    }


def build_nat_gateway_template(
    nat_name: str,
    location: str,
    public_ip_name: str
) -> List[Dict[str, Any]]:
    """
    Build ARM template for NAT Gateway with public IP
    """
    return [
        {
            "type": "Microsoft.Network/publicIPAddresses",
            "apiVersion": "2023-05-01",
            "name": public_ip_name,
            "location": location,
            "sku": {
                "name": "Standard"
            },
            "properties": {
                "publicIPAllocationMethod": "Static"
            }
        },
        {
            "type": "Microsoft.Network/natGateways",
            "apiVersion": "2023-05-01",
            "name": nat_name,
            "location": location,
            "dependsOn": [
                f"[resourceId('Microsoft.Network/publicIPAddresses', '{public_ip_name}')]"
            ],
            "sku": {
                "name": "Standard"
            },
            "properties": {
                "publicIpAddresses": [
                    {
                        "id": f"[resourceId('Microsoft.Network/publicIPAddresses', '{public_ip_name}')]"
                    }
                ]
            }
        }
    ]


def build_full_deployment_template(
    subscription_id: str,
    resource_group: str,
    workspace_name: str,
    location: str,
    vnet_name: str = "dbw-vnet",
    include_nat_gateway: bool = False,
    include_private_endpoint: bool = True
) -> Dict[str, Any]:
    """
    Build complete ARM template for Databricks with private endpoint
    
    This creates everything needed for a secure Databricks deployment:
    - Virtual Network with subnets
    - NAT Gateway (optional)
    - Databricks workspace with VNet injection
    - Private endpoints for UI and auth
    """
    vnet_id = f"/subscriptions/{subscription_id}/resourceGroups/{resource_group}/providers/Microsoft.Network/virtualNetworks/{vnet_name}"
    workspace_id = f"/subscriptions/{subscription_id}/resourceGroups/{resource_group}/providers/Microsoft.Databricks/workspaces/{workspace_name}"
    
    resources = []
    
    # VNet
    resources.append(build_vnet_template(vnet_name, location))
    
    # NAT Gateway (optional)
    if include_nat_gateway:
        nat_resources = build_nat_gateway_template(
            f"{workspace_name}-nat",
            location,
            f"{workspace_name}-nat-pip"
        )
        resources.extend(nat_resources)
    
    # Databricks Workspace
    resources.append(build_workspace_with_vnet_template(
        workspace_name,
        location,
        vnet_id
    ))
    
    # Private Endpoints (optional)
    if include_private_endpoint:
        subnet_id = f"{vnet_id}/subnets/pe-subnet"
        
        # UI API private endpoint
        resources.append(build_private_endpoint_template(
            f"{workspace_name}-pe-ui",
            location,
            subnet_id,
            workspace_id,
            "databricks_ui_api"
        ))
        
        # Browser auth private endpoint
        resources.append(build_private_endpoint_template(
            f"{workspace_name}-pe-auth",
            location,
            subnet_id,
            workspace_id,
            "browser_authentication"
        ))
    
    return {
        "$schema": "https://schema.management.azure.com/schemas/2019-04-01/deploymentTemplate.json#",
        "contentVersion": "1.0.0.0",
        "parameters": {},
        "variables": {},
        "resources": resources,
        "outputs": {
            "workspaceId": {
                "type": "string",
                "value": f"[resourceId('Microsoft.Databricks/workspaces', '{workspace_name}')]"
            },
            "vnetId": {
                "type": "string",
                "value": f"[resourceId('Microsoft.Network/virtualNetworks', '{vnet_name}')]"
            }
        }
    }


def save_template_to_file(template: Dict[str, Any], file_path: str) -> None:
    """Save ARM template to JSON file"""
    import json
    from pathlib import Path
    
    Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(template, f, indent=2)
    
    print(f"✓ Template saved to: {file_path}")
