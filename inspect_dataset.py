import pandas as pd

# Load the dataset
df = pd.read_csv("upi_transactions.csv")

# 1. Display first 5 rows
print("\n--- FIRST 5 ROWS ---")
print(df.head())

# 2. Check dataset dimensions
print("\n--- DATASET SHAPE ---")
print(df.shape)

# 3. Check column names
print("\n--- COLUMN NAMES ---")
print(df.columns.tolist())

# 4. Check data types
print("\n--- DATA TYPES ---")
print(df.dtypes)

# 5. Check missing values
print("\n--- MISSING VALUES ---")
print(df.isnull().sum())

# 6. Check duplicate rows
print("\n--- DUPLICATE ROWS ---")
print(df.duplicated().sum())

# 7. Check fraud label distribution
print("\n--- FRAUD LABEL DISTRIBUTION ---")
print(df["Is_Fraud"].value_counts())

print("\nDataset inspection completed!")