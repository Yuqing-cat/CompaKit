"""
API Version utilities for comparing and validating Databricks API versions.
"""
from typing import Tuple


def parse_version(version: str) -> Tuple[int, int, int, str]:
    """
    Parse API version string into comparable tuple.
    
    Args:
        version: API version string like "2024-05-01" or "2025-10-01-preview"
    
    Returns:
        Tuple of (year, month, day, suffix) where suffix is "" or "preview"
    
    Examples:
        >>> parse_version("2024-05-01")
        (2024, 5, 1, "")
        >>> parse_version("2025-10-01-preview")
        (2025, 10, 1, "preview")
    """
    parts = version.split("-")
    
    if len(parts) < 3:
        raise ValueError(f"Invalid API version format: {version}")
    
    year = int(parts[0])
    month = int(parts[1])
    day = int(parts[2])
    suffix = parts[3] if len(parts) > 3 else ""
    
    return (year, month, day, suffix)


def compare_versions(v1: str, v2: str) -> int:
    """
    Compare two API version strings.
    
    Args:
        v1: First version string
        v2: Second version string
    
    Returns:
        -1 if v1 < v2
         0 if v1 == v2
         1 if v1 > v2
    
    Note:
        Preview versions are considered less than release versions on same date.
        E.g., "2024-05-01-preview" < "2024-05-01"
    
    Examples:
        >>> compare_versions("2024-05-01", "2024-06-01")
        -1
        >>> compare_versions("2026-01-01", "2024-05-01")
        1
        >>> compare_versions("2024-05-01", "2024-05-01")
        0
        >>> compare_versions("2024-05-01-preview", "2024-05-01")
        -1
    """
    p1 = parse_version(v1)
    p2 = parse_version(v2)
    
    # Compare year, month, day
    for i in range(3):
        if p1[i] < p2[i]:
            return -1
        elif p1[i] > p2[i]:
            return 1
    
    # If dates are equal, compare suffix
    # No suffix (release) > "preview"
    suffix1 = p1[3]
    suffix2 = p2[3]
    
    if suffix1 == suffix2:
        return 0
    elif suffix1 == "":
        return 1  # Release version is greater than preview
    elif suffix2 == "":
        return -1
    else:
        # Both have suffixes, compare alphabetically
        if suffix1 < suffix2:
            return -1
        else:
            return 1


def is_version_supported(
    version: str,
    min_version: str,
    max_version: str = None
) -> bool:
    """
    Check if version is within supported range.
    
    Args:
        version: Version to check
        min_version: Minimum supported version (inclusive)
        max_version: Maximum supported version (inclusive), None means no upper limit
    
    Returns:
        True if version is supported, False otherwise
    
    Examples:
        >>> is_version_supported("2024-05-01", "2024-01-01")
        True
        >>> is_version_supported("2024-05-01", "2024-06-01")
        False
        >>> is_version_supported("2024-05-01", "2024-01-01", "2024-12-01")
        True
        >>> is_version_supported("2025-01-01", "2024-01-01", "2024-12-01")
        False
    """
    if compare_versions(version, min_version) < 0:
        return False
    
    if max_version is not None and compare_versions(version, max_version) > 0:
        return False
    
    return True


def set_nested_value(obj: dict, path: str, value: any) -> None:
    """
    Set a value in nested dictionary using dot notation path.
    
    Args:
        obj: Dictionary to modify
        path: Dot-notation path like "properties.parameters.enableNoPublicIp.value"
        value: Value to set
    
    Examples:
        >>> payload = {}
        >>> set_nested_value(payload, "properties.publicNetworkAccess", "Enabled")
        >>> payload
        {'properties': {'publicNetworkAccess': 'Enabled'}}
        
        >>> set_nested_value(payload, "properties.parameters.enableNoPublicIp.value", True)
        >>> payload['properties']['parameters']['enableNoPublicIp']['value']
        True
    """
    keys = path.split(".")
    current = obj
    
    # Navigate to the parent of the target key
    for key in keys[:-1]:
        if key not in current:
            current[key] = {}
        current = current[key]
    
    # Set the final value
    current[keys[-1]] = value


def get_nested_value(obj: dict, path: str, default=None) -> any:
    """
    Get a value from nested dictionary using dot notation path.
    
    Args:
        obj: Dictionary to read from
        path: Dot-notation path like "properties.publicNetworkAccess"
        default: Default value if path doesn't exist
    
    Returns:
        Value at path or default if not found
    
    Examples:
        >>> payload = {'properties': {'publicNetworkAccess': 'Enabled'}}
        >>> get_nested_value(payload, "properties.publicNetworkAccess")
        'Enabled'
        >>> get_nested_value(payload, "properties.missing", "default")
        'default'
    """
    keys = path.split(".")
    current = obj
    
    for key in keys:
        if not isinstance(current, dict) or key not in current:
            return default
        current = current[key]
    
    return current
