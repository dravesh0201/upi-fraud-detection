import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Step 1: Load risk-scored dataset
df = pd.read_csv("upi_transactions_risk_scored.csv")

sns.set_theme(style="whitegrid")

# ----------------------------------
# Chart 1: Fraud vs Non-Fraud
# ----------------------------------

fraud_counts = df["Is_Fraud"].map({
    0: "Non-Fraud",
    1: "Fraud"
}).value_counts()

plt.figure(figsize=(7, 5))

fraud_counts.plot(
    kind="bar",
    title="Fraud vs Non-Fraud Transactions"
)

plt.xlabel("Transaction Type")
plt.ylabel("Number of Transactions")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("fraud_distribution.png")
plt.show()

# ----------------------------------
# Chart 2: Risk Level Distribution
# ----------------------------------

risk_counts = df["Risk_Level"].value_counts().reindex(
    ["Low", "Medium", "High"],
    fill_value=0
)

plt.figure(figsize=(7, 5))

risk_counts.plot(
    kind="bar",
    title="UPI Transaction Risk Level Distribution"
)

plt.xlabel("Risk Level")
plt.ylabel("Number of Transactions")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("risk_distribution.png")
plt.show()

# ----------------------------------
# Chart 3: Transaction Amount Distribution
# ----------------------------------

plt.figure(figsize=(8, 5))

sns.histplot(
    data=df,
    x="Amount",
    bins=40,
    kde=True
)

plt.title("UPI Transaction Amount Distribution")
plt.xlabel("Transaction Amount")
plt.ylabel("Frequency")
plt.tight_layout()
plt.savefig("amount_distribution.png")
plt.show()

print("All charts created successfully!")

print("Saved files:")
print("1. fraud_distribution.png")
print("2. risk_distribution.png")
print("3. amount_distribution.png")