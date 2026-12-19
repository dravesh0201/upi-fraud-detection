import pandas as pd

# Step 1: Load Isolation Forest results
df = pd.read_csv("upi_transactions_iforest.csv")

# Step 2: Combine both detection methods
df["Combined_Anomaly"] = (
    (df["IQR_Outlier"] == 1)
    | (df["IF_Anomaly"] == 1)
).astype(int)

# Step 3: Identify the detection category
df["Detection_Method"] = "Normal"

df.loc[
    (df["IQR_Outlier"] == 1) &
    (df["IF_Anomaly"] == 0),
    "Detection_Method"
] = "IQR Only"

df.loc[
    (df["IQR_Outlier"] == 0) &
    (df["IF_Anomaly"] == 1),
    "Detection_Method"
] = "Isolation Forest Only"

df.loc[
    (df["IQR_Outlier"] == 1) &
    (df["IF_Anomaly"] == 1),
    "Detection_Method"
] = "Both Methods"

# Step 4: Display results
print("----- COMBINED ANOMALY DETECTION -----")

print("\nTotal transactions:", len(df))

print(
    "\nCombined potential anomalies:",
    df["Combined_Anomaly"].sum()
)

print("\nDetection method distribution:")
print(df["Detection_Method"].value_counts())

print("\nSample suspicious transactions:")

print(
    df.loc[
        df["Combined_Anomaly"] == 1,
        [
            "Transaction_ID",
            "Amount",
            "IQR_Outlier",
            "IF_Anomaly",
            "Is_Fraud",
            "Detection_Method",
            "Combined_Anomaly"
        ]
    ].head(10)
)

# Step 5: Save the combined results
df.to_csv("upi_transactions_combined.csv", index=False)

print("\nCombined anomaly detection completed successfully!")
print("Saved file: upi_transactions_combined.csv")