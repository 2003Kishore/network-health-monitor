"""
dashboard.py
Streamlit dashboard: run a scan on demand, view live device status
table, and display the auto-generated topology diagram.

Usage:
    streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
from scanner import init_db, run_scan
from diagram_generator import get_latest_results, build_diagram

st.set_page_config(page_title="Network Health Monitor", layout="wide")
st.title("Network Health Monitor")
st.caption("Automated device scanning + live topology diagram generation")

init_db()

col1, col2 = st.columns([1, 3])
with col1:
    if st.button("Run Scan Now", type="primary"):
        with st.spinner("Pinging devices..."):
            results = run_scan()
        st.success(f"Scan complete: {sum(1 for r in results if r['status']=='UP')}/{len(results)} devices UP")

# Load latest results (either just scanned, or from last run)
devices = get_latest_results()

if devices:
    df = pd.DataFrame(devices)
    df["status_icon"] = df["status"].apply(lambda s: "🟢 UP" if s == "UP" else "🔴 DOWN")

    st.subheader("Device Status")
    st.dataframe(
        df[["device_name", "ip", "role", "status_icon", "latency_ms"]],
        use_container_width=True,
        hide_index=True,
        column_config={
            "device_name": "Device",
            "ip": "IP Address",
            "role": "Role",
            "status_icon": "Status",
            "latency_ms": "Latency (ms)",
        },
    )

    up_count = sum(1 for d in devices if d["status"] == "UP")
    m1, m2, m3 = st.columns(3)
    m1.metric("Devices Online", f"{up_count}/{len(devices)}")
    avg_latency = [d["latency_ms"] for d in devices if d["latency_ms"]]
    m2.metric("Avg Latency", f"{round(sum(avg_latency)/len(avg_latency), 1)} ms" if avg_latency else "N/A")
    m3.metric("Devices Offline", len(devices) - up_count)

    st.subheader("Auto-Generated Topology Diagram")
    if st.button("Regenerate Diagram"):
        build_diagram(devices)
    try:
        st.image("output/network_topology.png", use_container_width=True)
    except Exception:
        st.info("Click 'Regenerate Diagram' to render the topology.")
else:
    st.info("No scan data yet. Click 'Run Scan Now' to begin.")
