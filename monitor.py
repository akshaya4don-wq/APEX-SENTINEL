import time
import requests

def check_endpoint(url: str, method: str = "GET", timeout: int = 5) -> dict:
    """Perform one authorized HTTP health check and return normalized metrics."""
    started = time.perf_counter()
    status_code = None
    error = None
    try:
        response = requests.request(method, url, timeout=timeout, allow_redirects=True)
        status_code = response.status_code
        if status_code >= 400:
            error = f"HTTP {status_code}"
    except requests.exceptions.Timeout:
        error = f"Timeout after {timeout}s"
    except requests.exceptions.RequestException as exc:
        error = f"{type(exc).__name__}: {exc}"
    latency_ms = round((time.perf_counter() - started) * 1000, 2)
    return {
        "url": url,
        "method": method,
        "status_code": status_code,
        "latency_ms": latency_ms,
        "error": error,
        "checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
