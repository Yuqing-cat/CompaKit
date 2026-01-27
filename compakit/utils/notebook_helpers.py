"""
Notebook helper utilities for test scenarios.
Simplifies common setup tasks across all test notebooks.
"""

import sys
from pathlib import Path
from datetime import datetime


def setup_project_root():
    """
    Setup project root path for imports.
    Handles both notebooks/ directory and root directory execution.
    
    Returns:
        Path: The project root directory
    """
    cwd = Path.cwd()
    if cwd.name == 'notebooks':
        project_root = cwd.parent
    else:
        project_root = cwd
    
    sys.path.insert(0, str(project_root))
    return project_root


def create_test_config(scenario_name, subscription_id, resource_group, location, 
                       api_version='2026-01-01', arm_endpoint='Canary', auth_token=None, 
                       **custom_config):
    """
    Create standardized test configuration dictionary with unique resource names.
    
    Args:
        scenario_name: Short name for scenario (e.g., 'pe', 'esc', 'cmk')
        subscription_id: Azure subscription ID
        resource_group: Resource group name
        location: Azure region
        api_version: Databricks API version (default: 2026-01-01)
        arm_endpoint: ARM endpoint (default: Canary)
        auth_token: Authentication token (optional, can be set later)
        **custom_config: Additional custom configuration keys
            - Use {suffix} placeholder in values for automatic unique naming
    
    Returns:
        dict: Configuration dictionary with unique resource names
    """
    # Generate unique timestamp suffix
    unique_suffix = datetime.now().strftime('%m%d%H%M')
    
    # Base configuration
    config = {
        'subscriptionId': subscription_id,
        'resourceGroupName': resource_group,
        'location': location,
        'apiVersion': api_version,
        'armEndpoint': arm_endpoint,
        'workspaceName': f'dbw-{scenario_name}-{unique_suffix}',
        'uniqueSuffix': unique_suffix  # Store for reference
    }
    
    # Add token if provided
    if auth_token:
        config['token'] = auth_token
    
    # Merge custom configuration and replace {suffix} placeholder
    for key, value in custom_config.items():
        if isinstance(value, str) and '{suffix}' in value:
            config[key] = value.replace('{suffix}', unique_suffix)
        else:
            config[key] = value
    
    return config


def print_config_summary(config):
    """
    Print configuration summary in consistent format.
    
    Args:
        config: Configuration dictionary
    """
    print(f"✓ Configuration loaded")
    print(f"  Region: {config.get('location')}")
    print(f"  Workspace: {config.get('workspaceName')}")
    
    # Print network resources if present
    if 'vnetName' in config:
        print(f"  VNet: {config.get('vnetName')}")
    if 'privateEndpointName' in config:
        print(f"  Private Endpoint: {config.get('privateEndpointName')}")


def initialize_arm_client(config):
    """
    Initialize ARM client and workspace client.
    
    Args:
        config: Configuration dictionary with token, subscriptionId, resourceGroupName
    
    Returns:
        tuple: (arm_host, headers, workspace_client)
    """
    from compakit.utils.configs import arm_host_from_endpoint
    from compakit.core.armClient import ArmClient
    from compakit.core.workspaceClient import WorkspaceClient
    
    arm_host = arm_host_from_endpoint(config['armEndpoint'])
    
    headers = {
        "Authorization": f"Bearer {config['token']}",
        "Content-Type": "application/json"
    }
    
    # Create workspace client
    ws_base_url = (
        f"{arm_host}/subscriptions/{config['subscriptionId']}"
        f"/resourceGroups/{config['resourceGroupName']}"
        f"/providers/Microsoft.Databricks/workspaces/{config['workspaceName']}"
    )
    
    arm_client = ArmClient(base_url=ws_base_url, headers=headers, dry_run=False)
    workspace = WorkspaceClient(arm=arm_client)
    
    print(f"✓ ARM client initialized")
    print(f"  Endpoint: {arm_host}")
    
    return arm_host, headers, workspace


def generate_portal_url(subscription_id, resource_group, resource_type, resource_name):
    """
    Generate Azure Portal URL for a resource.
    
    Args:
        subscription_id: Azure subscription ID
        resource_group: Resource group name
        resource_type: Resource type (e.g., 'Microsoft.Databricks/workspaces')
        resource_name: Resource name
    
    Returns:
        str: Azure Portal URL
    """
    portal_base = "https://portal.azure.com/#@/resource"
    return (
        f"{portal_base}/subscriptions/{subscription_id}"
        f"/resourceGroups/{resource_group}"
        f"/providers/{resource_type}/{resource_name}"
        f"/overview"
    )
