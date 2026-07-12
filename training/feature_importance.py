import joblib
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

# ----------------------------------------
# Load trained pipeline
# ----------------------------------------

pipeline = joblib.load("models/success_model.pkl")

preprocessor: ColumnTransformer = pipeline.named_steps["preprocessor"]
classifier = pipeline.named_steps["classifier"]

# ----------------------------------------
# Feature names after preprocessing
# ----------------------------------------

feature_names = preprocessor.get_feature_names_out()

importances = classifier.feature_importances_

importance_df = pd.DataFrame(
    {
        "Feature": feature_names,
        "Importance": importances,
    }
)

importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False,
)

print("\nTop 20 Important Features\n")
print(importance_df.head(20))

# ----------------------------------------
# Plot Top 15
# ----------------------------------------

top15 = importance_df.head(15)

plt.figure(figsize=(10, 6))

plt.barh(
    top15["Feature"][::-1],
    top15["Importance"][::-1],
)

plt.xlabel("Importance")
plt.ylabel("Feature")
plt.title("Random Forest Feature Importance")

plt.tight_layout()

plt.show()