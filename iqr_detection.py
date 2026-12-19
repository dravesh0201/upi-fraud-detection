import pandas as pd

# Step 1: Load feature-engineered dataset
df = pd.read_csv("upi_transactions_features.csv")

# Step 2: Calculate Q1 and Q3
Q1 = df["Amount"].quantile(0.25)
Q3 = df["Amount"].quantile(0.75)

# Step 3: Calculate IQR
IQR = Q3 - Q1

# Step 4: Calculate lower and upper limits
lower_limit = Q1 - 1.5 * IQR
upper_limit = Q3 + 1.5 * IQR

# Step 5: Identify outliers
df["IQR_Outlier"] = (
    (df["Amount"] < lower_limit)
    | (df["Amount"] > upper_limit)
).astype(int)

# Step 6: Display results
print("----- IQR OUTLIER DETECTION -----")

print("Q1:", round(Q1, 2))
print("Q3:", round(Q3, 2))
print("IQR:", round(IQR, 2))

print("Lower Limit:", round(lower_limit, 2))
print("Upper Limit:", round(upper_limit, 2))

print(
    "\nPotential outliers detected:",
    df["IQR_Outlier"].sum()
)

print("\nOutlier flag distribution:")
print(df["IQR_Outlier"].value_counts())

# Step 7: Show some detected outliers
print("\nSample potential outliers:")

print(
    df.loc[
        df["IQR_Outlier"] == 1,
        ["Transaction_ID", "Amount", "Is_Fraud", "IQR_Outlier"]
    ].head(10)
)

# Step 8: Save results
df.to_csv("upi_transactions_iqr.csv", index=False)

print("\nIQR detection completed successfully!")
print("Saved file: upi_transactions_iqr.csv")