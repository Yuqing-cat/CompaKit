
from typing import Dict, Any
from .armClient import ArmClient

class WorkspaceClient:
    def __init__(self, arm: ArmClient):
        self.arm = arm

    def create(self, api_version: str, body: Dict[str, Any]) -> Dict[str, Any]:
        return self.arm.request("PUT", api_version, body)

    def get(self, api_version: str) -> Dict[str, Any]:
        return self.arm.request("GET", api_version)

    def patch_tags(self, api_version: str, tags: Dict[str, str]) -> Dict[str, Any]:
        return self.arm.request("PATCH", api_version, {"tags": tags})

    def delete(self, api_version: str, *, force: bool = True) -> Dict[str, Any]:
        query_params = {"forceDeletion": "true"} if force else None
        return self.arm.request("DELETE", api_version, payload=None, query_params=query_params)
