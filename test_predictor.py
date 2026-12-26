import pandas as pd
from predictor import calculate_risk

def test_empty_history_is_unknown():
    result = calculate_risk(pd.DataFrame())
    assert result["level"] == "UNKNOWN"
    assert result["score"] == 0

def test_failed_checks_raise_risk():
    frame = pd.DataFrame({
        "status_code": [503, 500, 504, 200],
        "latency_ms": [900, 1100, 1200, 150],
    })
    result = calculate_risk(frame)
    assert result["score"] > 30
    assert result["level"] in {"MEDIUM", "HIGH"}
