import os
import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

# ----------------------------------------------------
# Load dataset
# ----------------------------------------------------

df = pd.read_csv("data/sessions.csv")

print(df.head())

# ----------------------------------------------------
# Target
# ----------------------------------------------------

y = df["failure_reason"]

# ----------------------------------------------------
# Features
# ----------------------------------------------------

X = df.drop(
    columns=[
        "session_id",
        "user_id",
        "status",
        "failure_reason",
    ]
)

# ----------------------------------------------------
# Categorical/Numeric columns
# ----------------------------------------------------

categorical_cols = X.select_dtypes(include=["object"]).columns.tolist()

numeric_cols = X.select_dtypes(exclude=["object"]).columns.tolist()

print("\nCategorical Features")
print(categorical_cols)

print("\nNumeric Features")
print(numeric_cols)

# ----------------------------------------------------
# Preprocessing
# ----------------------------------------------------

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
            OneHotEncoder(
                handle_unknown="ignore"
            ),
        ),
    ]
)

preprocessor = ColumnTransformer(
    transformers=[
        ("num", numeric_transformer, numeric_cols),
        ("cat", categorical_transformer, categorical_cols),
    ]
)

# ----------------------------------------------------
# Train Test Split
# ----------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y,
)

# ----------------------------------------------------
# Model
# ----------------------------------------------------

model = RandomForestClassifier(
    n_estimators=500,
    max_depth=15,
    min_samples_leaf=5,
    class_weight="balanced_subsample",
    random_state=42,
    n_jobs=-1
)

pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("classifier", model),
    ]
)

print("\nTraining model...")

pipeline.fit(X_train, y_train)

print("Training completed.")

# ----------------------------------------------------
# Prediction
# ----------------------------------------------------

pred = pipeline.predict(X_test)

print("\nAccuracy")

print(accuracy_score(y_test, pred))

print("\nConfusion Matrix")

print(confusion_matrix(y_test, pred))

print("\nClassification Report")

print(classification_report(y_test, pred))

# ----------------------------------------------------
# Save
# ----------------------------------------------------

os.makedirs("models", exist_ok=True)

joblib.dump(
    pipeline,
    "models/rootcause_model.pkl",
)

print("\nModel saved successfully.")