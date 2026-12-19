import pandas as pd

df = pd.read_csv("upi_transactions.csv")

print("Dataset Shape:")
print(df.shape)

print("\nFraud Label Counts:")
print(df["Is_Fraud"].value_counts())

print("\nFraud Percentage:")
print(
    (df["Is_Fraud"].value_counts(normalize=True) * 100).round(2)
)

print("\nFraud Rate by Failed Attempts:")
print(df.groupby("Failed_Attempts")["Is_Fraud"].mean().round(3))

print("\nFraud Rate by Transaction Hour:")
print(df.groupby("Hour")["Is_Fraud"].mean().round(3))