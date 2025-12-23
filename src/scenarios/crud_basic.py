"""
Basic CRUD scenario - the baseline test that was in gatest.ipynb
"""
from typing import Dict, Any
from datetime import datetime
from .base_scenario import BaseScenario, ScenarioResult
from ..core.workspaceClient import WorkspaceClient
from ..payloads.workspace_configs import build_create_payload, build_patch_tags
from ..utils.pollers import wait_for_provisioning, wait_for_deletion


class CRUDBasicScenario(BaseScenario):
    """
    Basic CRUD scenario: CREATE → GET → PATCH → GET → DELETE
    This is the baseline test for workspace operations.
    """
    
    def get_description(self) -> str:
        return "Basic CRUD operations: CREATE → GET → PATCH → GET → DELETE"
    
    def get_steps(self) -> list:
        return [
            "create_workspace",
            "wait_provisioning",
            "get_workspace",
            "patch_tags",
            "get_after_patch",
            "delete_workspace",
            "wait_deletion"
        ]
    
    def execute(self) -> ScenarioResult:
        """Execute the CRUD scenario"""
        start_time = datetime.now()
        success = False
        
        try:
            # Initialize workspace client
            from ..core.armClient import ArmClient
            from ..utils.configs import compose_base_url, arm_host_from_endpoint
            
            arm_host = arm_host_from_endpoint(self.config["armEndpoint"])
            base_url = compose_base_url(
                arm_host,
                self.config["subscriptionId"],
                self.config["resourceGroupName"],
                self.config["workspaceName"]
            )
            
            headers = {
                "Authorization": f"Bearer {self.config['token']}",
                "Content-Type": "application/json"
            }
            
            arm_client = ArmClient(base_url=base_url, headers=headers, dry_run=False)
            self.workspace_client = WorkspaceClient(arm=arm_client)
            
            # Build payload
            create_body = build_create_payload(
                self.config["workspaceType"],
                self.config["location"],
                self.config.get("subscriptionId"),
                self.config.get("resourceGroupName")
            )
            
            # Step 1: CREATE
            create_res, duration = self.measure_operation(
                self.workspace_client.create,
                self.config["apiCreate"],
                create_body
            )
            self.record_step("create_workspace", "PUT", 
                           self.config["apiCreate"], create_res, duration)
            
            # Step 2: Wait for provisioning
            prov_res = wait_for_provisioning(
                self.workspace_client,
                self.config["apiValidate"]
            )
            self.metadata["provisioning_time_sec"] = prov_res["elapsedSec"]
            self.metadata["provisioning_attempts"] = prov_res["attempts"]
            
            # Step 3: GET
            get_res, duration = self.measure_operation(
                self.workspace_client.get,
                self.config["apiValidate"]
            )
            self.record_step("get_workspace", "GET",
                           self.config["apiValidate"], get_res, duration)
            
            # Step 4: PATCH tags
            import time
            patch_payload = build_patch_tags(str(int(time.time())))
            patch_res, duration = self.measure_operation(
                self.workspace_client.patch_tags,
                self.config["apiValidate"],
                patch_payload
            )
            self.record_step("patch_tags", "PATCH",
                           self.config["apiValidate"], patch_res, duration)
            
            # Step 5: GET after patch
            get2_res, duration = self.measure_operation(
                self.workspace_client.get,
                self.config["apiValidate"]
            )
            self.record_step("get_after_patch", "GET",
                           self.config["apiValidate"], get2_res, duration)
            
            # Step 6: DELETE
            del_res, duration = self.measure_operation(
                self.workspace_client.delete,
                self.config["apiValidate"]
            )
            self.record_step("delete_workspace", "DELETE",
                           self.config["apiValidate"], del_res, duration)
            
            # Step 7: Wait for deletion
            del_poll = wait_for_deletion(
                self.workspace_client,
                self.config["apiValidate"]
            )
            self.metadata["deletion_time_sec"] = del_poll["elapsedSec"]
            self.metadata["deletion_attempts"] = del_poll["attempts"]
            
            success = True
            
        except Exception as e:
            self.metadata["error"] = str(e)
            print(f"[ERROR] Scenario failed: {e}")
        
        return self.finalize_results(start_time, success)
