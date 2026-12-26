
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    BASE_DIR / "data" / "processed_traffic.csv"
)

print("===== DATASET FEATURE ANALYSIS =====")

print("\nTotal Records:", len(df))

# Weather conditions
print("\n===== WEATHER CONDITIONS =====")
print(df["weather_conditions"].value_counts())

# Roadwork conditions
print("\n===== ROADWORK CONDITIONS =====")
print(df["roadwork_and_construction_activity"].value_counts())

# Traffic categories
print("\n===== TRAFFIC CATEGORY DISTRIBUTION =====")
print(df["traffic_category"].value_counts())

print("\n===== TRAFFIC CATEGORY PERCENTAGE =====")
print(
    df["traffic_category"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
)

# Available areas
print("\n===== AVAILABLE AREAS =====")

for area in sorted(df["area_name"].unique()):
    print(area)

# Available roads
print("\n===== AVAILABLE ROADS AND INTERSECTIONS =====")

locations = df[
    ["area_name", "road_intersection_name"]
].drop_duplicates()

print(
    locations.sort_values(
        ["area_name", "road_intersection_name"]
    ).to_string(index=False)
)

# Numerical feature correlation
print("\n===== CORRELATION WITH CONGESTION =====")

numeric_df = df.select_dtypes(include="number")

correlation = (
    numeric_df.corr()["congestion_level"]
    .sort_values(ascending=False)
)

print(correlation.round(4))

# Average congestion by weather
print("\n===== AVERAGE CONGESTION BY WEATHER =====")

print(
    df.groupby("weather_conditions")["congestion_level"]
    .mean()
    .round(2)
    .sort_values(ascending=False)
)

# Average congestion by day
print("\n===== AVERAGE CONGESTION BY DAY =====")

days = {
    0: "Monday",
    1: "Tuesday",
    2: "Wednesday",
    3: "Thursday",
    4: "Friday",
    5: "Saturday",
    6: "Sunday"
}

daily = df.groupby("day_of_week")["congestion_level"].mean()

daily.index = daily.index.map(days)

print(daily.round(2))

# Average congestion by road
print("\n===== AVERAGE CONGESTION BY ROAD =====")

print(
    df.groupby(
        ["area_name", "road_intersection_name"]
    )["congestion_level"]
    .mean()
    .round(2)
    .sort_values(ascending=False)
)

print("\n===== FEATURE ANALYSIS COMPLETED =====")
