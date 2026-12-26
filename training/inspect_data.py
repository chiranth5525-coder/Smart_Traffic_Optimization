
import pandas as pd
from pathlib import Path

# Load dataset
path = Path(__file__).resolve().parents[1] / "data" / "bangalore_traffic.csv"
df = pd.read_csv(path)

print("\n===== BANGALORE TRAFFIC DATASET =====")

print("\nTotal Records:", len(df))
print("Total Columns:", len(df.columns))

print("\n===== COLUMN NAMES =====")
print(df.columns.tolist())

print("\n===== FIRST 5 RECORDS =====")
print(df.head().to_string())

print("\n===== MISSING VALUES =====")
print(df.isnull().sum())

print("\n===== DUPLICATE RECORDS =====")
print(df.duplicated().sum())

print("\n===== DATA TYPES =====")
print(df.dtypes)

print("\n===== LOCATION COVERAGE =====")

for col in df.columns:
    if any(word in col.lower() for word in
           ["area", "road", "location", "junction", "street"]):
        print(f"\n{col}: {df[col].nunique()} unique values")
        print(df[col].unique().tolist())

print("\n===== DATE RANGE =====")

for col in df.columns:
    if "date" in col.lower():
        dates = pd.to_datetime(df[col], errors="coerce")
        print("Start Date:", dates.min())
        print("End Date:", dates.max())

print("\nDataset inspection completed.")
