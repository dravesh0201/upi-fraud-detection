import pandas as pd
import joblib

# Load saved model
model = joblib.load("upi_fraud_classifier.pkl")

# Create a sample transaction
new_transaction = pd.DataFrame([{
    "Amount": 1500,
    "Merchant_Category": "Shopping",
    "Transaction_Type": "Merchant",
    "Location": "Nagpur",
    "Device_Type": "Android",
    "UPI_Channel": "UPI App A",
    "Hour": 23,
    "Day_of_Week": 6,
    "Historical_Avg_Amount": 300,
    "Failed_Attempts": 3
}])

# Predict
prediction = model.predict(new_transaction)[0]

probability = model.predict_proba(new_transaction)[0][1]

print("----- UPI FRAUD DETECTION -----")

if prediction == 1:
    print("Result: FRAUDULENT TRANSACTION")
else:
    print("Result: NORMAL TRANSACTION")

print("Fraud Probability:", round(probability * 100, 2), "%")