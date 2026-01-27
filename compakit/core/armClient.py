import time, json, requests
from typing import Optional, Dict, Any, Callable

def safe_json(response: requests.Response) -> Optional[Dict[str, Any]]:
    try:
        return response.json()
    except ValueError:
        return None

def with_retry(max_attempts: int = 5, backoff_sec: int = 2):
    def deco(fn: Callable[..., Dict[str, Any]]):
        def wrapper(*args, **kwargs):
            attempt = 0
            last = None
            while attempt < max_attempts:
                attempt += 1
                res = fn(*args, **kwargs)
                last = res
                status = res.get("status", 0)
                if status in (429,) or (500 <= status < 600):
                    wait = backoff_sec * attempt
                    print(f"[RETRY] HTTP={status} attempt={attempt}/{max_attempts}, sleep={wait}s")
                    time.sleep(wait)
                    continue
                return res
            return last
        return wrapper
    return deco

class ArmClient:
    def __init__(self, base_url: str, headers: Dict[str, str], dry_run: bool = False):
        self.base_url = base_url
        self.headers = headers
        self.dry_run = dry_run

    @with_retry()
    def request(self, method: str, api_version: str, payload: Optional[Dict[str, Any]] = None, query_params: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}?api-version={api_version}"
        # Add additional query parameters if provided
        if query_params:
            for key, value in query_params.items():
                url += f"&{key}={value}"
        print(f"[ARM] {method} {url}")
        if self.dry_run:
            return {"method": method, "api": api_version, "url": url, "status": "DRY_RUN", "json": None, "text": ""}
        r = requests.request(method, url, headers=self.headers, json=payload)
        parsed = safe_json(r)
        preview = (r.text or "")[:800] if parsed is None else json.dumps(parsed)[:800]
        
        # If request failed (4xx or 5xx), print detailed error information
        if r.status_code >= 400:
            print(f"[ARM ERROR] HTTP {r.status_code} - Request failed")
            if parsed:
                print(f"[ARM ERROR] Response body:")
                print(json.dumps(parsed, indent=2))
            elif r.text:
                print(f"[ARM ERROR] Response text:")
                print(r.text[:2000])  # Print more of the error text
        
        return {"method": method, "api": api_version, "url": url, "status": r.status_code, "json": parsed, "text": preview}
