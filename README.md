# 🛡️ API Sentinel
### Intelligent API Health Monitor & Failure-Risk Analyzer

API Sentinel is a Python dashboard that checks API endpoint availability, measures response latency, stores historical observations and calculates an explainable failure-risk score.

## Features
- **Live health checks:** Send authorized `GET` or `HEAD` requests to an endpoint.
- **Latency tracking:** Measure response time in milliseconds.
- **HTTP status monitoring:** Identify successful, failed and rate-limited responses.
- **Risk analysis:** Calculate a 0–100 heuristic score from recent failures and latency.
- **History storage:** Save observations locally in SQLite.
- **Dashboard & export:** Visualize latency and download results as CSV.
- **Demo mode:** Explore the complete dashboard without needing an external API.

## Architecture
```text
User / Streamlit UI
        |
        v
Endpoint Monitor (requests)
        |
        v
HTTP status + latency + errors
        |
        v
SQLite history store
        |
        v
Risk Scoring Engine
        |
        v
Dashboard + CSV export
```

## Tech stack
Python · Streamlit · Requests · Pandas · Plotly · SQLite · Pytest

## Run locally (Windows)
1. Install Python 3.10 or newer.
2. Download or clone this repository.
3. Open the project folder in VS Code.
4. Open Terminal and run:

```bash
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
streamlit run app.py
```

If `py` is unavailable, use `python` in place of `py`.

The dashboard opens in your browser. Select **Demo mode** and click **Run health checks** to explore it. For live monitoring, select **Live endpoint**, enter an API URL you own or are authorized to test, and run checks.

## Run tests
```bash
py -m pytest
```

## Understanding the risk score
The current version uses a transparent heuristic—not a trained machine-learning model:
- Recent failed / server-error / rate-limited checks increase risk.
- High average latency increases risk.
- Repeated responses above 1,000 ms add another warning signal.

The result is an operational warning, not a promise that an outage will happen. The score should be calibrated against real production observations before operational use.

## Project structure
```text
API-Sentinel/
├── app.py
├── monitor.py
├── predictor.py
├── storage.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example
├── data/
└── tests/
    └── test_predictor.py
```

## Roadmap
- [ ] Scheduled background monitoring
- [ ] Email / Slack alert integration
- [ ] Multi-endpoint monitoring and comparison
- [ ] Configurable latency thresholds
- [ ] Baseline learning and anomaly detection
- [ ] Authentication support using environment variables

## Responsible use
Only monitor APIs you own or have explicit permission to test. Avoid high-frequency checks against third-party services. Do not commit API keys, passwords, tokens or private endpoint details.

## Author
**Akshaya R** · First-year B.E. Computer & Communication Engineering student

---
Built as a learning project to explore API reliability, observability and practical Python development.
