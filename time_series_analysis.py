import pandas as pd
import matplotlib.pyplot as plt

# Step 1: Load dataset
df = pd.read_csv("upi_transactions_risk_scored.csv")

# Step 2: Convert Timestamp into datetime
df["Timestamp"] = pd.to_datetime(df["Timestamp"])

# Step 3: Extract transaction date
df["Date"] = df["Timestamp"].dt.date

# Step 4: Count transactions per day
daily_transactions = (
    df.groupby("Date")
    .size()
    .reset_index(name="Transaction_Count")
)

# Step 5: Calculate rolling average
daily_transactions["Rolling_Average"] = (
    daily_transactions["Transaction_Count"]
    .rolling(window=7, min_periods=1)
    .mean()
)

# Step 6: Calculate rolling standard deviation
rolling_std = (
    daily_transactions["Transaction_Count"]
    .rolling(window=7, min_periods=2)
    .std()
    .fillna(0)
)

# Step 7: Flag unusually high transaction-volume days
daily_transactions["Time_Anomaly"] = (
    daily_transactions["Transaction_Count"]
    > (
        daily_transactions["Rolling_Average"]
        + 2 * rolling_std
    )
).astype(int)

# Step 8: Display results
print("----- TIME-SERIES ANOMALY DETECTION -----")

print("\nTotal days:", len(daily_transactions))

print(
    "\nPotential unusual days:",
    daily_transactions["Time_Anomaly"].sum()
)

print("\nSample daily transaction counts:")
print(daily_transactions.head(10))

print("\nPotential anomaly days:")
print(
    daily_transactions.loc[
        daily_transactions["Time_Anomaly"] == 1
    ]
)

# Step 9: Plot transaction trends
plt.figure(figsize=(12, 6))

plt.plot(
    daily_transactions["Date"],
    daily_transactions["Transaction_Count"],
    label="Daily Transactions"
)

plt.plot(
    daily_transactions["Date"],
    daily_transactions["Rolling_Average"],
    label="7-Day Rolling Average"
)

anomaly_days = daily_transactions[
    daily_transactions["Time_Anomaly"] == 1
]

plt.scatter(
    anomaly_days["Date"],
    anomaly_days["Transaction_Count"],
    label="Potential Anomaly Days"
)

plt.title("Daily UPI Transaction Trend")
plt.xlabel("Date")
plt.ylabel("Number of Transactions")
plt.xticks(rotation=45)
plt.legend()
plt.tight_layout()

plt.savefig("time_series_anomalies.png")
plt.show()

# Step 10: Save results
daily_transactions.to_csv(
    "daily_transaction_analysis.csv",
    index=False
)

print("\nTime-series analysis completed successfully!")
print("Saved: daily_transaction_analysis.csv")
print("Saved: time_series_anomalies.png")