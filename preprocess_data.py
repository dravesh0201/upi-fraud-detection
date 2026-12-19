import pandas as pd

# Step 1: Load dataset
df = pd.read_csv("upi_transactions.csv")

print("Original dataset shape:", df.shape)

# Step 2: Convert Timestamp into datetime
df["Timestamp"] = pd.to_datetime(
    df["Timestamp"],
    errors="coerce"
)

# Step 3: Check missing values
print("\nMissing values before cleaning:")
print(df.isnull().sum())

# Step 4: Remove duplicate rows
df = df.drop_duplicates()

# Step 5: Remove rows with invalid timestamps
df = df.dropna(subset=["Timestamp"])

# Step 6: Validate numerical columns
print("\nInvalid amount records:", (df["Amount"] <= 0).sum())

print(
    "Invalid historical average records:",
    (df["Historical_Avg_Amount"] <= 0).sum()
)

# Step 7: Check fraud labels
print(
    "\nFraud labels:",
    sorted(df["Is_Fraud"].dropna().unique())
)

# Step 8: Final dataset information
print("\nFinal dataset shape:", df.shape)

print("\nTimestamp data type:")
print(df["Timestamp"].dtype)

print("\nMissing values after cleaning:")
print(df.isnull().sum())

# Step 9: Save cleaned dataset
df.to_csv("upi_transactions_cleaned.csv", index=False)

print("\nCleaned dataset saved successfully!")