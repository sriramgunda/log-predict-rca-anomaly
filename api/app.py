import joblib
import pandas as pd

from fastapi import FastAPI
from api.schemas import SessionInput

app = FastAPI(title="AI Session Predictor")

# ---------------------------------------
# Load Models
# ---------------------------------------
success_model = joblib.load("models/success_model.pkl")
rootcause_model = joblib.load("models/rootcause_model.pkl")
anomaly_bundle = joblib.load("models/anomaly_model.pkl")

anomaly_preprocessor = anomaly_bundle["preprocessor"]
anomaly_model = anomaly_bundle["model"]

recommendations = {
    "GATEWAY_TIMEOUT":[
        "Retry Session",
        "Move to secondary gateway",
        "Notify Gateway Team"
    ],
    "SERVER_BUSY":[
        "Move user to another server",
        "Drain overloaded server",
        "Scale terminal servers"
    ],
    "NETWORK_FAILURE":[
        "Verify VPN",
        "Check firewall",
        "Check network latency"
    ],
    "DATABASE_FAILURE":[
        "Check DB connectivity",
        "Verify DB service",
        "Review DB logs"
    ],
    "APP_FAILURE":[
        "Restart application",
        "Review application logs",
        "Check application dependencies"
    ],
    "SUCCESS":[
        "No action required"
    ]
}


@app.get("/")
def home():
    return {"status":"running"}


@app.post("/predict")
def predict(data: SessionInput):

    df = pd.DataFrame([data.model_dump()])

    # -----------------------------
    # Success Model
    # -----------------------------
    status = success_model.predict(df)[0]
    status_probs = success_model.predict_proba(df)[0]
    status_classes = success_model.classes_
    status_probability = {
        cls: round(float(prob),4)
        for cls,prob in zip(status_classes,status_probs)
    }

    # -----------------------------
    # Root Cause
    # -----------------------------
    root = rootcause_model.predict(df)[0]
    root_probs = rootcause_model.predict_proba(df)[0]
    root_classes = rootcause_model.classes_
    top3 = sorted(
        zip(root_classes,root_probs),
        key=lambda x:x[1],
        reverse=True
    )[:3]

    # -----------------------------
    # Anomaly
    # -----------------------------

    processed = anomaly_preprocessor.transform(df)
    anomaly = anomaly_model.predict(processed)[0]
    anomaly_label = "ANOMALY" if anomaly==-1 else "NORMAL"

    return {
        "predicted_status":status,
        "status_probability":status_probability,
        "predicted_root_cause":root,
        "top3_root_causes":[
            {
                "name":name,
                "probability":round(float(prob),4)
            }
            for name,prob in top3
        ],

        "anomaly":anomaly_label,
        "recommendations":recommendations.get(root,[])
    }