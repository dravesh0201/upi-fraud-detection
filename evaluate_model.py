import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

# Step 1: Load combined results
df = pd.read_csv("upi_transactions_combined.csv")

# Step 2: Actual labels from our synthetic dataset
y_true = df["Is_Fraud"]

# Step 3: Anomaly flags used as baseline predictions
y_pred = df["Combined_Anomaly"]

# Step 4: Calculate evaluation metrics
accuracy = accuracy_score(y_true, y_pred)

precision = precision_score(
    y_true, y_pred, zero_division=0
)

recall = recall_score(
    y_true, y_pred, zero_division=0
)

f1 = f1_score(
    y_true, y_pred, zero_division=0
)

# Step 5: Display metrics
print("----- BASELINE MODEL EVALUATION -----")

print("Accuracy:", round(accuracy, 4))
print("Precision:", round(precision, 4))
print("Recall:", round(recall, 4))
print("F1-Score:", round(f1, 4))

# Step 6: Confusion matrix
print("\nConfusion Matrix:")

cm = confusion_matrix(y_true, y_pred)

print(cm)

# Step 7: Detailed report
print("\nClassification Report:")

print(
    classification_report(
        y_true,
        y_pred,
        zero_division=0
    )
)

print("\nBaseline evaluation completed successfully!")