
import pandas as pd
import numpy as np
import joblib
import json
from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    accuracy_score,
    f1_score
)
from xgboost import XGBRegressor

BASE_DIR = Path(__file__).resolve().parents[1]

# Load processed dataset
df = pd.read_csv(
    BASE_DIR / "data/processed_traffic.csv"
)

df["date"] = pd.to_datetime(df["date"])
df = df.sort_values("date")

# Select input features
categorical = [
    "area_name",
    "road_intersection_name",
    "weather_conditions",
    "roadwork_and_construction_activity"
]

numerical = [
    "month",
    "day",
    "day_of_week",
    "is_weekend"
]

features = categorical + numerical
target = "congestion_level"

# Chronological train, validation and test split
dates = sorted(df["date"].unique())

cut1 = dates[int(len(dates) * 0.7)]
cut2 = dates[int(len(dates) * 0.8)]

train = df[df["date"] < cut1]
val = df[(df["date"] >= cut1) & (df["date"] < cut2)]
test = df[df["date"] >= cut2]

X_train = train[features]
y_train = train[target]

X_val = val[features]
y_val = val[target]

X_test = test[features]
y_test = test[target]

print("Training records:", len(train))
print("Validation records:", len(val))
print("Testing records:", len(test))

# Define ML models
models = {
    "Linear Regression": LinearRegression(),

    "Random Forest": RandomForestRegressor(
        n_estimators=150,
        random_state=42,
        n_jobs=-1
    ),

    "XGBoost": XGBRegressor(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.05,
        random_state=42,
        n_jobs=-1
    )
}

def classify(values):
    return np.where(
        values < 40, "Low",
        np.where(values < 70, "Medium", "High")
    )

results = []
best_model = None
best_name = None
best_rmse = float("inf")

# Train and compare models
for name, model in models.items():

    print("\nTraining:", name)

    preprocessor = ColumnTransformer([
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical
        ),
        ("numerical", "passthrough", numerical)
    ])

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", model)
    ])

    pipeline.fit(X_train, y_train)

    predictions = np.clip(
        pipeline.predict(X_val), 0, 100
    )

    mae = mean_absolute_error(y_val, predictions)
    rmse = np.sqrt(
        mean_squared_error(y_val, predictions)
    )
    r2 = r2_score(y_val, predictions)

    results.append({
        "model": name,
        "MAE": float(mae),
        "RMSE": float(rmse),
        "R2": float(r2)
    })

    print("MAE:", round(mae, 4))
    print("RMSE:", round(rmse, 4))
    print("R2:", round(r2, 4))

    if rmse < best_rmse:
        best_rmse = rmse
        best_model = pipeline
        best_name = name

# Retrain selected model
combined = pd.concat([train, val])

best_model.fit(
    combined[features],
    combined[target]
)

# Final evaluation on unseen test data
predictions = np.clip(
    best_model.predict(X_test), 0, 100
)

actual_categories = classify(y_test.to_numpy())
predicted_categories = classify(predictions)

test_results = {
    "model": best_name,
    "MAE": float(mean_absolute_error(
        y_test, predictions
    )),
    "RMSE": float(np.sqrt(mean_squared_error(
        y_test, predictions
    ))),
    "R2": float(r2_score(y_test, predictions)),
    "accuracy": float(accuracy_score(
        actual_categories, predicted_categories
    )),
    "macro_f1": float(f1_score(
        actual_categories,
        predicted_categories,
        labels=["Low", "Medium", "High"],
        average="macro",
        zero_division=0
    ))
}

# Save model and evaluation results
model_dir = BASE_DIR / "models"
model_dir.mkdir(exist_ok=True)

joblib.dump(
    best_model,
    model_dir / "best_model.joblib"
)

with open(
    model_dir / "model_results.json", "w"
) as file:
    json.dump({
        "validation_results": results,
        "test_results": test_results
    }, file, indent=4)

print("\n===== BEST MODEL =====")
print(best_name)

print("\n===== FINAL TEST RESULTS =====")

for key, value in test_results.items():
    print(key, ":", value)

print("\nModel saved successfully.")
