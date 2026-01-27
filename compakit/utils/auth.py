"""
Authentication utilities for Azure Resource Manager API access.

Provides Azure CLI authentication for local development.
"""

from typing import Tuple
from datetime import datetime
from azure.identity import AzureCliCredential
from azure.core.credentials import AccessToken
import logging

logger = logging.getLogger(__name__)


class AuthenticationError(Exception):
    """Raised when authentication fails"""
    pass


def get_token_with_cli(scope: str = "https://management.azure.com/.default") -> Tuple[str, datetime]:
    """
    Get ARM token using Azure CLI credentials.
    
    Recommended for local development and testing.
    Requires: az login
    
    Args:
        scope: The scope for which to request the token.
               Default is Azure Resource Manager.
    
    Returns:
        Tuple of (token_string, expiration_datetime)
    
    Raises:
        AuthenticationError: If authentication fails
        
    Example:
        >>> token, expires_at = get_token_with_cli()
        >>> headers = {"Authorization": f"Bearer {token}"}
    """
    try:
        logger.info("Authenticating with Azure CLI credentials...")
        credential = AzureCliCredential()
        
        token: AccessToken = credential.get_token(scope)
        expires_at = datetime.fromtimestamp(token.expires_on)
        
        logger.info(f"✓ Token acquired successfully (expires at {expires_at})")
        return token.token, expires_at
        
    except Exception as e:
        error_msg = f"Azure CLI authentication failed: {str(e)}"
        logger.error(error_msg)
        logger.error("Troubleshooting:")
        logger.error("  1. Run: az login")
        logger.error("  2. Run: az account set --subscription <your-subscription-id>")
        logger.error("  3. Verify: az account show")
        raise AuthenticationError(error_msg) from e


def get_arm_token(scope: str = "https://management.azure.com/.default") -> Tuple[str, datetime]:
    """
    Get Azure ARM token using Azure CLI credentials.
    
    Args:
        scope: The scope for which to request the token
    
    Returns:
        Tuple of (token_string, expiration_datetime)
    
    Raises:
        AuthenticationError: If authentication fails
        
    Example:
        >>> token, expires = get_arm_token()
    """
    return get_token_with_cli(scope)


def get_auth_headers(scope: str = "https://management.azure.com/.default") -> dict:
    """
    Get headers dictionary with authentication token for Azure ARM API requests.
    
    Convenience function that returns ready-to-use headers for requests.
    
    Args:
        scope: The scope for which to request the token
    
    Returns:
        Dictionary with Authorization and Content-Type headers
    
    Raises:
        AuthenticationError: If authentication fails
        
    Example:
        >>> import requests
        >>> from compakit.utils.auth import get_auth_headers
        >>> 
        >>> headers = get_auth_headers()
        >>> response = requests.get(
        ...     "https://management.azure.com/subscriptions?api-version=2022-12-01",
        ...     headers=headers
        ... )
    """
    token, _ = get_arm_token(scope)
    
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
