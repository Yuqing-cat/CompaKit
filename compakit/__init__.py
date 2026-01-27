"""
CompaKit - Simple toolkit to validate Azure Databricks API health
"""

__version__ = "1.0.0"

# Core clients
from .core.armClient import ArmClient
from .core.workspaceClient import WorkspaceClient

# Authentication utilities
from .utils.auth import (
    get_arm_token,
    get_auth_headers,
    get_token_with_cli,
    AuthenticationError
)

# Configuration utilities
from .utils.configs import (
    default_ws_name,
    arm_host_from_endpoint,
    compose_base_url
)

# Pollers
from .utils.pollers import (
    wait_for_provisioning,
    wait_for_deletion
)

# Payload builders
from .payloads.workspace_configs import (
    build_create_payload,
    build_patch_tags
)

# Reporters
from .reporters import (
    StepResult,
    ScenarioResult,
    get_reporter
)

__all__ = [
    # Core
    'ArmClient',
    'WorkspaceClient',
    
    # Auth
    'get_arm_token',
    'get_auth_headers',
    'get_token_with_cli',
    'AuthenticationError',
    
    # Config
    'default_ws_name',
    'arm_host_from_endpoint',
    'compose_base_url',
    
    # Pollers
    'wait_for_provisioning',
    'wait_for_deletion',
    
    # Payloads
    'build_create_payload',
    'build_patch_tags',
    
    # Reporters
    'StepResult',
    'ScenarioResult',
    'get_reporter',
]
