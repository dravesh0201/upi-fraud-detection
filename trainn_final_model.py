import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

# 1. Load dataset
df = pd.read_csv("upi_transactions.csv")

# 2. Select features
features = [
    "Amount",
    "Merchant_Category",
    "Transaction_Type",
    "Location",
    "Device_Type",
    "UPI_Channel",
    "Hour",
    "Day_of_Week",
    "Historical_Avg_Amount",
    "Failed_Attempts"
]

X = df[features]
y = df["Is_Fraud"]

# 3. Separate columns
numeric_features = [
    "Amount",
    "Hour",
    "Day_of_Week",
    "Historical_Avg_Amount",
    "Failed_Attempts"
]

categorical_features = [
    "Merchant_Category",
    "Transaction_Type",
    "Location",
    "Device_Type",
    "UPI_Channel"
]

# 4. Preprocessing
numeric_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

categorical_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer(transformers=[
    ("num", numeric_transformer, numeric_features),
    ("cat", categorical_transformer, categorical_features)
])

# 5. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 6. Create final model pipeline
final_model = Pipeline(steps=[
    ("preprocessor", preprocessor),
    ("classifier", RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced"
    ))
])

# 7. Train model
final_model.fit(X_train, y_train)

# 8. Predict
y_pred = final_model.predict(X_test)

# 9. Evaluate
print("----- FINAL RANDOM FOREST MODEL -----")

print("Accuracy:", round(accuracy_score(y_test, y_pred), 4))
print("Precision:", round(precision_score(y_test, y_pred), 4))
print("Recall:", round(recall_score(y_test, y_pred), 4))
print("F1 Score:", round(f1_score(y_test, y_pred), 4))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# 10. Save complete pipeline
joblib.dump(final_model, "upi_fraud_classifier.pkl")

print("\nFinal model saved successfully!")
print("File: upi_fraud_classifier.pkl")