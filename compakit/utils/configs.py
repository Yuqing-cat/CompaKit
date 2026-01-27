
import re
from datetime import datetime

def normalize_name(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r"[^a-z0-9\-]", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s

def arm_host_from_endpoint(arm_endpoint: str) -> str:
    return {
        "Prod":   "https://management.azure.com",
        "Canary": "https://eastus2euap.management.azure.com",
    }[arm_endpoint]

def compose_base_url(arm_host: str, subscription_id: str, resource_group: str, ws_name: str) -> str:
    return f"{arm_host}/subscriptions/{subscription_id}/resourceGroups/{resource_group}/providers/Microsoft.Databricks/workspaces/{ws_name}"

def default_ws_name(workspace_type: str) -> str:
    # Format: compakit-{type}-{MMdd}-{HHmm} e.g., compakit-serverless-0127-1430
    timestamp = datetime.now().strftime("%m%d-%H%M")
    return normalize_name(f"compakit-{workspace_type}-{timestamp}")
