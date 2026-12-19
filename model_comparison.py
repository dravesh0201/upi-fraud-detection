import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.linear_model import LogisticRegression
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

# 3. Separate numerical and categorical columns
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

# 5. Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 6. Create models
models = {
    "Logistic Regression": LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced"
    )
}

# 7. Train and evaluate
for name, model in models.items():

    pipeline = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("model", model)
    ])

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    print("\n==============================")
    print(name)
    print("==============================")

    print("Accuracy:", round(
        accuracy_score(y_test, predictions), 4
    ))

    print("Precision:", round(
        precision_score(y_test, predictions, zero_division=0), 4
    ))

    print("Recall:", round(
        recall_score(y_test, predictions, zero_division=0), 4
    ))

    print("F1 Score:", round(
        f1_score(y_test, predictions, zero_division=0), 4
    ))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))

print("\nModel comparison completed successfully!")