
import time
SUCCESS_STATES = {"Succeeded"}
FAILURE_STATES = {"Failed", "Canceled"}

def wait_for_provisioning(ws, api_validate: str, poll_interval_sec: int = 15, timeout_sec: int = 60 * 45):
    start = time.time()
    attempts = 0
    while True:
        attempts += 1
        res = ws.get(api_validate)
        elapsed = int(time.time() - start)

        if res["status"] >= 400:
            raise RuntimeError(f"[POLL #{attempts}] HTTP={res['status']} url={res['url']} preview={res['text']}")

        body = res["json"]
        if not isinstance(body, dict):
            raise RuntimeError(f"[POLL #{attempts}] Non-JSON preview={res['text']}")

        prov = body.get("properties", {}).get("provisioningState")
        print(f"[POLL #{attempts}] provisioningState={prov} elapsed={elapsed}s")

        if prov in SUCCESS_STATES:
            print(f"[SUCCESS] Provisioned in {elapsed}s")
            return {"finalState": prov, "elapsedSec": elapsed, "attempts": attempts, "last": body}

        if prov in FAILURE_STATES:
            raise RuntimeError(f"[FAILURE] Provisioning failed state={prov} preview={res['text']}")

        if elapsed > timeout_sec:
            raise TimeoutError(f"[TIMEOUT] No 'Succeeded' after {elapsed}s")

        time.sleep(poll_interval_sec)

def wait_for_deletion(ws, api_validate: str, poll_interval_sec: int = 20, timeout_sec: int = 60 * 30):
    start = time.time()
    attempts = 0
    while True:
        attempts += 1
        res = ws.get(api_validate)
        elapsed = int(time.time() - start)

        if res["status"] == 404:
            print(f"[DELETED] Removed in {elapsed}s")
            return {"finalState": "Deleted", "elapsedSec": elapsed, "attempts": attempts}

        if res["status"] >= 500:
            raise RuntimeError(f"[DELETE POLL #{attempts}] HTTP={res['status']} url={res['url']}")

        body = res.get("json")
        prov = None
        if isinstance(body, dict):
            prov = body.get("properties", {}).get("provisioningState")

        print(f"[DELETE POLL #{attempts}] HTTP={res['status']} provisioningState={prov} elapsed={elapsed}s")

        if elapsed > timeout_sec:
            raise TimeoutError(f"[TIMEOUT] Not deleted after {elapsed}s")

        time.sleep(poll_interval_sec)
