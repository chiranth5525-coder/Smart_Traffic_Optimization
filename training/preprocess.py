
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

df = pd.read_csv(BASE_DIR / "data/bangalore_traffic.csv")

df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(r"[^a-z0-9]+", "_", regex=True)
    .str.strip("_")
)

df = df.drop_duplicates().dropna()

df["date"] = pd.to_datetime(df["date"])

df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month
df["day"] = df["date"].dt.day
df["day_of_week"] = df["date"].dt.day_of_week
df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)

def classify_traffic(level):
    if level < 40:
        return "Low"
    elif level < 70:
        return "Medium"
    else:
        return "High"

df["traffic_category"] = df["congestion_level"].apply(
    classify_traffic
)

df = df.sort_values("date").reset_index(drop=True)

output = BASE_DIR / "data/processed_traffic.csv"
df.to_csv(output, index=False)

print("===== PREPROCESSING COMPLETED =====")
print("Total Records:", len(df))
print("Total Columns:", len(df.columns))
print(df["traffic_category"].value_counts())
print("Missing Values:", df.isnull().sum().sum())
print("Dataset saved to:", output)
