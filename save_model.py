import pandas as pd
import joblib

from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

# Step 1: Load dataset
df = pd.read_csv("upi_transactions_features.csv")

# Step 2: Select the same features used for training
features = [
    "Amount",
    "Amount_Ratio",
    "Failed_Attempts",
    "Hour",
    "Is_Night",
    "High_Failed_Attempts"
]

X = df[features]

# Step 3: Create a pipeline
model = Pipeline([
    ("scaler", StandardScaler()),
    ("isolation_forest", IsolationForest(
        n_estimators=100,
        contamination=0.08,
        random_state=42
    ))
])

# Step 4: Train the model
model.fit(X)

# Step 5: Save the trained model
joblib.dump(model, "upi_isolation_forest.pkl")

print("Model trained and saved successfully!")
print("Saved file: upi_isolation_forest.pkl")