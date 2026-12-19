import pandas as pd

# Step 1: Load cleaned dataset
df = pd.read_csv("upi_transactions_cleaned.csv")

# Step 2: Convert Timestamp into datetime
df["Timestamp"] = pd.to_datetime(df["Timestamp"])

# Step 3: Amount deviation
df["Amount_Deviation"] = (
    df["Amount"] - df["Historical_Avg_Amount"]
)

# Step 4: Amount ratio
df["Amount_Ratio"] = (
    df["Amount"] / df["Historical_Avg_Amount"]
)

# Step 5: Identify night transactions
df["Is_Night"] = (
    (df["Hour"] >= 23) | (df["Hour"] <= 4)
).astype(int)

# Step 6: Identify multiple failed attempts
df["High_Failed_Attempts"] = (
    df["Failed_Attempts"] >= 2
).astype(int)

# Step 7: Identify weekend transactions
df["Is_Weekend"] = (
    df["Timestamp"].dt.dayofweek >= 5
).astype(int)

# Step 8: Display selected columns
print("\n--- FEATURE ENGINEERING RESULTS ---")

print(
    df[
        [
            "Amount",
            "Historical_Avg_Amount",
            "Amount_Deviation",
            "Amount_Ratio",
            "Hour",
            "Is_Night",
            "Failed_Attempts",
            "High_Failed_Attempts",
            "Is_Weekend",
            "Is_Fraud"
        ]
    ].head(10)
)

# Step 9: Check dataset shape
print("\nDataset shape:", df.shape)

# Step 10: Save the new dataset
df.to_csv("upi_transactions_features.csv", index=False)

print("\nFeature engineering completed successfully!")
print("Saved file: upi_transactions_features.csv")