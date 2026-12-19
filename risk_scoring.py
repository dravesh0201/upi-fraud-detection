import pandas as pd

# Step 1: Load combined anomaly results
df = pd.read_csv("upi_transactions_combined.csv")

# Step 2: Initialize risk score
df["Risk_Score"] = 0

# Step 3: Add points for IQR outliers
df.loc[df["IQR_Outlier"] == 1, "Risk_Score"] += 2

# Step 4: Add points for Isolation Forest anomalies
df.loc[df["IF_Anomaly"] == 1, "Risk_Score"] += 2

# Step 5: Add points for multiple failed attempts
df.loc[
    df["High_Failed_Attempts"] == 1,
    "Risk_Score"
] += 1

# Step 6: Assign risk categories
df["Risk_Level"] = "Low"

df.loc[
    df["Risk_Score"].between(2, 3),
    "Risk_Level"
] = "Medium"

df.loc[
    df["Risk_Score"] >= 4,
    "Risk_Level"
] = "High"

# Step 7: Display results
print("----- UPI TRANSACTION RISK SCORING -----")

print("\nRisk level distribution:")
print(df["Risk_Level"].value_counts())

print("\nAverage risk score by synthetic fraud label:")
print(df.groupby("Is_Fraud")["Risk_Score"].mean().round(2))

print("\nSample high-risk transactions:")

print(
    df.loc[
        df["Risk_Level"] == "High",
        [
            "Transaction_ID",
            "Amount",
            "Failed_Attempts",
            "IQR_Outlier",
            "IF_Anomaly",
            "Risk_Score",
            "Risk_Level",
            "Is_Fraud"
        ]
    ].head(10)
)

# Step 8: Save results
df.to_csv("upi_transactions_risk_scored.csv", index=False)

print("\nRisk scoring completed successfully!")
print("Saved file: upi_transactions_risk_scored.csv")