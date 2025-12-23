
from typing import Dict, Any

def build_create_serverless(location: str) -> Dict[str, Any]:
    return {"location": location, "sku": {"name": "premium"}, "properties": {"computeMode": "Serverless"}, "tags": {}}

def build_create_hybrid(location: str, subscription_id: str, resource_group: str) -> Dict[str, Any]:
    return {
        "location": location,
        "sku": {"name": "premium"},
        "properties": {"computeMode": "Hybrid", "managedResourceGroupId": f"/subscriptions/{subscription_id}/resourceGroups/{resource_group}-managed"},
        "tags": {}
    }

def build_patch_tags(run_id: str) -> Dict[str, str]:
    return {"owner": "baseline", "run": run_id}
