import pandas as pd
import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000/predict"

st.set_page_config(
    page_title="AI Session Failure Predictor",
    layout="wide",
)

st.title("🤖 AI Powered Session Failure Prediction")

st.markdown(
    "Predict session success, identify the most likely root cause, detect anomalies, and recommend actions."
)

# ------------------------------------------------------
# Sidebar
# ------------------------------------------------------

st.sidebar.header("Session Details")

session_type = st.sidebar.selectbox(
    "Session Type",
    ["WINDOWS"],
)

server = st.sidebar.selectbox(
    "Server",
    [
        "TS01",
        "TS02",
        "TS03",
        "TS04",
        "TS05",
    ],
)

application = st.sidebar.selectbox(
    "Application",
    [
        "SQL Server Management Studio",
        "Toad for Oracle",
        "SAP GUI",
        "Power BI Desktop",
        "Excel",
        "Chrome",
    ],
)

cpu = st.sidebar.slider("CPU %", 0, 100, 50)

memory = st.sidebar.slider("Memory %", 0, 100, 50)

latency = st.sidebar.slider("Latency (ms)", 0, 500, 120)

packet_loss = st.sidebar.slider("Packet Loss %", 0.0, 8.0, 1.0)

concurrent_sessions = st.sidebar.slider(
    "Concurrent Sessions",
    1,
    150,
    40,
)

retry_count = st.sidebar.slider(
    "Retry Count",
    0,
    5,
    0,
)

auth_time = st.sidebar.slider(
    "Authentication Time",
    50,
    500,
    150,
)

profile_time = st.sidebar.slider(
    "Profile Load Time",
    20,
    300,
    100,
)

allocation_time = st.sidebar.slider(
    "Allocation Time",
    10,
    200,
    80,
)

rdp_time = st.sidebar.slider(
    "RDP Time",
    50,
    400,
    150,
)

gateway_time = st.sidebar.slider(
    "Gateway Time",
    50,
    1500,
    250,
)

app_launch_time = st.sidebar.slider(
    "Application Launch",
    200,
    7000,
    1500,
)

control_load_time = st.sidebar.slider(
    "Control Load Time",
    50,
    1500,
    300,
)

total_time = (
    auth_time
    + profile_time
    + allocation_time
    + rdp_time
    + gateway_time
    + app_launch_time
    + control_load_time
)

# ------------------------------------------------------
# Predict Button
# ------------------------------------------------------

if st.sidebar.button("Predict"):

    payload = {

        "session_type": session_type,
        "server": server,
        "application": application,

        "cpu": cpu,
        "memory": memory,
        "latency": latency,
        "packet_loss": packet_loss,
        "concurrent_sessions": concurrent_sessions,
        "retry_count": retry_count,

        "auth_time": auth_time,
        "profile_time": profile_time,
        "allocation_time": allocation_time,
        "rdp_time": rdp_time,
        "gateway_time": gateway_time,
        "app_launch_time": app_launch_time,
        "control_load_time": control_load_time,
        "total_time": total_time,
    }

    response = requests.post(
        API_URL,
        json=payload,
        timeout=10,
    )

    if response.status_code != 200:

        st.error(response.text)

        st.stop()

    result = response.json()

    # --------------------------------------------------
    # Metrics
    # --------------------------------------------------

    c1, c2, c3 = st.columns(3)

    status_prob = max(result["status_probability"].values())

    with c1:

        st.metric(
            "Predicted Status",
            result["predicted_status"],
        )

    with c2:

        st.metric(
            "Failure Confidence",
            f"{status_prob*100:.1f}%",
        )

    with c3:

        st.metric(
            "Anomaly",
            result["anomaly"],
        )

    st.divider()

    # --------------------------------------------------
    # Failure Probability
    # --------------------------------------------------

    st.subheader("Session Success Probability")

    status_df = pd.DataFrame(
        {
            "Status": list(result["status_probability"].keys()),
            "Probability": list(result["status_probability"].values()),
        }
    )

    st.bar_chart(
        status_df.set_index("Status")
    )

    # --------------------------------------------------
    # Root Cause
    # --------------------------------------------------

    st.subheader("Predicted Root Cause")

    st.success(result["predicted_root_cause"])

    top3 = pd.DataFrame(
        result["top3_root_causes"]
    )

    st.write("Top 3 Predictions")

    st.dataframe(
        top3,
        use_container_width=True,
    )

    st.bar_chart(
        top3.set_index("name")["probability"]
    )

    # --------------------------------------------------
    # Recommendations
    # --------------------------------------------------

    st.subheader("Recommended Actions")

    for rec in result["recommendations"]:

        st.write(f"✅ {rec}")

    st.divider()

    st.subheader("Raw API Response")

    st.json(result)