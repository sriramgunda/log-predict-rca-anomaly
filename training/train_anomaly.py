import os
import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

# ---------------------------------------
# Load Dataset
# ---------------------------------------

df = pd.read_csv("data/sessions.csv")

# ---------------------------------------
# IMPORTANT
# Train only on successful sessions
# ---------------------------------------

df = df[df["status"] == "SUCCESS"].copy()

print("Training samples :", len(df))

# ---------------------------------------
# Remove labels
# ---------------------------------------

X = df.drop(
    columns=[
        "session_id",
        "user_id",
        "status",
        "failure_reason",
    ]
)

# ---------------------------------------
# Column Types
# ---------------------------------------

categorical_cols = X.select_dtypes(include=["object"]).columns

numeric_cols = X.select_dtypes(exclude=["object"]).columns

# ---------------------------------------
# Preprocessing
# ---------------------------------------

numeric_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median"))
    ]
)

categorical_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        (
            "encoder",
            OneHotEncoder(handle_unknown="ignore")
        )
    ]
)

preprocessor = ColumnTransformer(
    transformers=[
        ("num", numeric_transformer, numeric_cols),
        ("cat", categorical_transformer, categorical_cols),
    ]
)

# ---------------------------------------
# Fit preprocessor first
# ---------------------------------------

X_processed = preprocessor.fit_transform(X)

# ---------------------------------------
# Isolation Forest
# ---------------------------------------

model = IsolationForest(
    contamination=0.05,
    random_state=42,
    n_estimators=300,
)

model.fit(X_processed)

# ---------------------------------------
# Save
# ---------------------------------------

os.makedirs("models", exist_ok=True)

joblib.dump(
    {
        "preprocessor": preprocessor,
        "model": model,
    },
    "models/anomaly_model.pkl",
)

print("Anomaly model saved.")