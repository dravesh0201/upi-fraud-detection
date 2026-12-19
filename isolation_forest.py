import pandas as pd
from sklearn.ensemble import IsolationForest

# Step 1: Load dataset
df = pd.read_csv("upi_transactions_iqr.csv")

# Step 2: Select features for anomaly detection
features = [
    "Amount",
    "Amount_Ratio",
    "Failed_Attempts",
    "Hour",
    "Is_Night",
    "High_Failed_Attempts"
]

X = df[features]

# Step 3: Create Isolation Forest model
model = IsolationForest(
    n_estimators=100,
    contamination=0.08,
    random_state=42
)

# Step 4: Train the model and predict anomalies
predictions = model.fit_predict(X)

# Step 5: Convert predictions into readable labels
df["IF_Anomaly"] = (predictions == -1).astype(int)

# Step 6: Display results
print("----- ISOLATION FOREST RESULTS -----")

print("\nTotal transactions:", len(df))

print(
    "\nPotential anomalies detected:",
    df["IF_Anomaly"].sum()
)

print("\nAnomaly distribution:")
print(df["IF_Anomaly"].value_counts())

print("\nSample potential anomalies:")

print(
    df.loc[
        df["IF_Anomaly"] == 1,
        [
            "Transaction_ID",
            "Amount",
            "Failed_Attempts",
            "Is_Fraud",
            "IF_Anomaly"
        ]
    ].head(10)
)

# Step 7: Save results
df.to_csv("upi_transactions_iforest.csv", index=False)

print("\nIsolation Forest completed successfully!")
print("Saved file: upi_transactions_iforest.csv")