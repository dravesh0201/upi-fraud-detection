import numpy as np
import pandas as pd

# Reproducible results
np.random.seed(42)

# Number of transactions
n = 10000

# Generate transaction timestamps
start_date = pd.Timestamp("2026-01-01")
timestamps = start_date + pd.to_timedelta(
    np.random.randint(0, 90 * 24 * 60, n), unit="m"
)

# Generate sender and receiver IDs
sender_ids = np.random.randint(1000, 1500, n)
receiver_ids = np.random.randint(2000, 2500, n)

# Generate transaction amounts
amounts = np.random.lognormal(
    mean=5.5, sigma=1.0, size=n
).round(2)

# Transaction categories
merchant_categories = np.random.choice(
    ["Shopping", "Food", "Travel", "Bills", "Personal"],
    n
)

transaction_types = np.random.choice(
    ["P2P", "Merchant", "Bill Payment", "Recharge"],
    n
)

locations = np.random.choice(
    ["Nagpur", "Pune", "Mumbai", "Nashik", "Delhi"],
    n
)

device_types = np.random.choice(
    ["Android", "iOS", "Web"],
    n,
    p=[0.70, 0.20, 0.10]
)

upi_channels = np.random.choice(
    ["UPI App A", "UPI App B", "UPI App C"],
    n
)

# Time-based features
hours = timestamps.hour
days_of_week = timestamps.dayofweek

# Simulated user history and failed attempts
historical_avg_amount = np.random.lognormal(
    mean=5.2, sigma=0.7, size=n
).round(2)

failed_attempts = np.random.choice(
    [0, 1, 2, 3, 4],
    n,
    p=[0.75, 0.15, 0.06, 0.03, 0.01]
)

# Initial risk signals
unusual_amount = amounts > historical_avg_amount * 4
unusual_time = (hours <= 4) | (hours >= 23)
multiple_failures = failed_attempts >= 2

# Calculate simulated fraud risk
risk_score = (
    unusual_amount.astype(int) * 2
    + unusual_time.astype(int)
    + multiple_failures.astype(int) * 2
)

# Convert risk signals into simulated labels
fraud_probability = np.where(
    risk_score >= 3,
    0.75,
    np.where(risk_score == 2, 0.30, 0.02)
)

is_fraud = (
    np.random.random(n) < fraud_probability
).astype(int)

# Create DataFrame
df = pd.DataFrame({
    "Transaction_ID": [
        f"TXN{i:05d}" for i in range(1, n + 1)
    ],
    "Timestamp": timestamps,
    "Sender_ID": sender_ids,
    "Receiver_ID": receiver_ids,
    "Amount": amounts,
    "Merchant_Category": merchant_categories,
    "Transaction_Type": transaction_types,
    "Location": locations,
    "Device_Type": device_types,
    "UPI_Channel": upi_channels,
    "Hour": hours,
    "Day_of_Week": days_of_week,
    "Historical_Avg_Amount": historical_avg_amount,
    "Failed_Attempts": failed_attempts,
    "Is_Fraud": is_fraud
})

# Save dataset
df.to_csv("upi_transactions.csv", index=False)

# Display summary
print("UPI DATASET GENERATED SUCCESSFULLY!")
print("-" * 40)
print("Total transactions:", len(df))
print("Normal transactions:", (df["Is_Fraud"] == 0).sum())
print("Simulated fraud transactions:", (df["Is_Fraud"] == 1).sum())
print("Dataset shape:", df.shape)

print("\nFirst 5 transactions:")
print(df.head())

print("\nDataset saved as: upi_transactions.csv")