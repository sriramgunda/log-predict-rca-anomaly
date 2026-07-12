import pandas as pd

df = pd.read_csv("data/sessions.csv")

cols = [
    "cpu",
    "memory",
    "latency",
    "packet_loss",
    "concurrent_sessions",
    "auth_time",
    "gateway_time",
    "app_launch_time",
]

print(df.groupby("failure_reason")[cols].mean().round(2))