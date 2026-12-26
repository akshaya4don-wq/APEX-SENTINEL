import time
import pandas as pd
import streamlit as st
import plotly.express as px
from monitor import check_endpoint
from predictor import calculate_risk
from storage import init_db, save_check, load_checks, clear_checks

st.set_page_config(page_title="API Sentinel", page_icon="🛡️", layout="wide")
init_db()

st.markdown("""
<style>
.main {background: #0b1220;}
[data-testid="stMetric"] {background: #121d30; padding: 16px; border-radius: 12px;}
.block-container {padding-top: 2rem;}
</style>
""", unsafe_allow_html=True)

st.title("🛡️ API SENTINEL")
st.caption("Intelligent API Health Monitor & Failure-Risk Analyzer")
st.write("Observe endpoint availability, response time and HTTP behaviour. API Sentinel converts recent checks into an explainable risk signal.")

with st.sidebar:
    st.header("Monitor configuration")
    mode = st.radio("Choose mode", ["Demo mode", "Live endpoint"])
    interval = st.slider("Checks to run", 1, 10, 3)
    timeout = st.slider("Request timeout (seconds)", 1, 15, 5)
    if mode == "Live endpoint":
        url = st.text_input("API endpoint URL", placeholder="https://api.example.com/health")
        method = st.selectbox("HTTP method", ["GET", "HEAD"])
    else:
        url, method = "", "GET"
    run = st.button("▶ Run health checks", use_container_width=True)
    st.caption("Only monitor endpoints you own or are authorized to test.")

if run:
    results = []
    progress = st.progress(0)
    for i in range(interval):
        if mode == "Demo mode":
            # Deterministic demo sequence: healthy, slow, then intermittent failure.
            samples = [
                {"status_code": 200, "latency_ms": 118, "error": None},
                {"status_code": 200, "latency_ms": 420, "error": None},
                {"status_code": 503, "latency_ms": 850, "error": "HTTP 503"},
                {"status_code": 200, "latency_ms": 165, "error": None},
                {"status_code": 504, "latency_ms": 1200, "error": "HTTP 504"},
                {"status_code": 200, "latency_ms": 190, "error": None},
                {"status_code": 429, "latency_ms": 90, "error": "HTTP 429"},
                {"status_code": 200, "latency_ms": 145, "error": None},
                {"status_code": 500, "latency_ms": 700, "error": "HTTP 500"},
                {"status_code": 200, "latency_ms": 130, "error": None},
            ]
            sample = samples[i % len(samples)]
            result = {"url": "DEMO://sample-api", "method": "GET", **sample, "checked_at": pd.Timestamp.utcnow().isoformat()}
        else:
            if not url.strip():
                st.error("Enter an endpoint URL before running live checks.")
                st.stop()
            result = check_endpoint(url.strip(), method, timeout)
        save_check(result)
        results.append(result)
        progress.progress((i + 1) / interval)
        if i < interval - 1:
            time.sleep(0.35)
    st.session_state["latest_results"] = results
    st.success(f"Completed {len(results)} check(s).")

history = load_checks(limit=200)
if not history.empty:
    latest = history.iloc[0].to_dict()
    risk = calculate_risk(history.head(20))
    total = len(history)
    uptime = (history["status_code"].between(200, 399)).mean() * 100
    avg_latency = history["latency_ms"].dropna().mean()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Recent availability", f"{uptime:.1f}%")
    c2.metric("Average latency", f"{avg_latency:.0f} ms" if pd.notna(avg_latency) else "—")
    c3.metric("Latest HTTP status", str(latest["status_code"] or "Error"))
    c4.metric("Failure risk", f"{risk['score']}/100", risk["level"])

    st.subheader("Failure-risk assessment")
    st.progress(risk["score"] / 100)
    st.write(f"**{risk['level']} risk** — {risk['summary']}")
    if risk["reasons"]:
        for reason in risk["reasons"]:
            st.write(f"• {reason}")
    else:
        st.write("• No notable failure signals in the recent sample.")

    st.subheader("Response-time history")
    chart_df = history.dropna(subset=["latency_ms"]).sort_values("checked_at")
    if not chart_df.empty:
        fig = px.line(chart_df, x="checked_at", y="latency_ms", color="url",
                      markers=True, title="Latency per health check")
        fig.update_layout(template="plotly_dark", xaxis_title="Check time", yaxis_title="Latency (ms)")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Recent checks")
    display = history[["checked_at", "url", "method", "status_code", "latency_ms", "error"]].copy()
    st.dataframe(display, use_container_width=True, hide_index=True)
    csv = history.to_csv(index=False).encode("utf-8")
    st.download_button("⬇ Download check history (CSV)", csv, "api_sentinel_history.csv", "text/csv")
    if st.button("Clear local history"):
        clear_checks()
        st.rerun()
else:
    st.info("No checks yet. Choose Demo mode and run checks to explore the dashboard, or enter an authorized live endpoint.")
    st.markdown("**How the risk score works:** recent HTTP failures, slow responses and repeated errors increase the score. The score is a heuristic warning—not a guarantee that an outage will occur.")
