import pandas as pd

def calculate_risk(history: pd.DataFrame) -> dict:
    """
    Explainable heuristic risk score (0-100), based on recent observations.
    This is a monitoring signal, not a trained predictive ML model.
    """
    if history is None or history.empty:
        return {"score": 0, "level": "UNKNOWN", "summary": "No observations available.", "reasons": []}

    recent = history.head(20).copy()
    count = len(recent)
    failures = recent["status_code"].isna() | (recent["status_code"] >= 500) | (recent["status_code"] == 429)
    failure_rate = float(failures.mean()) if count else 0.0
    latency = pd.to_numeric(recent["latency_ms"], errors="coerce").dropna()
    avg_latency = float(latency.mean()) if not latency.empty else 0.0
    slow_rate = float((latency > 1000).mean()) if not latency.empty else 0.0

    score = min(100, round(failure_rate * 65 + min(avg_latency / 2000, 1) * 25 + slow_rate * 10))
    reasons = []
    if failure_rate > 0:
        reasons.append(f"{failure_rate:.0%} of the latest checks were failures or rate-limited responses.")
    if avg_latency > 500:
        reasons.append(f"Average response time is elevated ({avg_latency:.0f} ms).")
    if slow_rate > 0:
        reasons.append(f"{slow_rate:.0%} of measured responses exceeded 1,000 ms.")

    if score >= 65:
        level, summary = "HIGH", "The endpoint is showing multiple warning signals; investigate availability and upstream dependencies."
    elif score >= 30:
        level, summary = "MEDIUM", "Some degradation signals are present; continue monitoring and inspect recent failures."
    else:
        level, summary = "LOW", "Recent observations look relatively stable."
    return {"score": score, "level": level, "summary": summary, "reasons": reasons}
