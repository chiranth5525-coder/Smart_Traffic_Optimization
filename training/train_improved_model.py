
import pandas as pd
import numpy as np
import joblib
import json

from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.preprocessing import StandardScaler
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

df = pd.read_csv(
    BASE_DIR / "data" / "processed_traffic.csv"
)

df["date"] = pd.to_datetime(df["date"])
df = df.sort_values("date").reset_index(drop=True)

TARGET = "congestion_level"


# Convert congestion score into category
def classify(value):

    if value < 40:
        return "Low"

    elif value < 70:
        return "Medium"

    return "High"


# Chronological data splitting
dates = sorted(df["date"].unique())

train_end = int(len(dates) * 0.70)
validation_end = int(len(dates) * 0.80)

train = df[
    df["date"] < dates[train_end]
].copy()

validation = df[
    (df["date"] >= dates[train_end]) &
    (df["date"] < dates[validation_end])
].copy()

test = df[
    df["date"] >= dates[validation_end]
].copy()

print("===== DATA SPLIT =====")

print("Training Records:", len(train))
print("Validation Records:", len(validation))
print("Testing Records:", len(test))


# Historical feature mappings
def create_statistics(data):

    return {

        "global_mean": data[TARGET].mean(),

        "road_mean": data.groupby(
            ["area_name", "road_intersection_name"]
        )[TARGET].mean().to_dict(),

        "road_std": data.groupby(
            ["area_name", "road_intersection_name"]
        )[TARGET].std().fillna(0).to_dict(),

        "area_mean": data.groupby(
            "area_name"
        )[TARGET].mean().to_dict(),

        "weather_mean": data.groupby(
            "weather_conditions"
        )[TARGET].mean().to_dict()
    }


# Generate additional features
def add_features(data, stats):

    data = data.copy()

    road_keys = list(zip(
        data["area_name"],
        data["road_intersection_name"]
    ))

    data["historical_road_mean"] = [
        stats["road_mean"].get(
            key, stats["global_mean"]
        )
        for key in road_keys
    ]

    data["historical_road_std"] = [
        stats["road_std"].get(key, 0)
        for key in road_keys
    ]

    data["historical_area_mean"] = (
        data["area_name"]
        .map(stats["area_mean"])
        .fillna(stats["global_mean"])
    )

    data["historical_weather_mean"] = (
        data["weather_conditions"]
        .map(stats["weather_mean"])
        .fillna(stats["global_mean"])
    )

    data["month_sin"] = np.sin(
        2 * np.pi * (data["month"] - 1) / 12
    )

    data["month_cos"] = np.cos(
        2 * np.pi * (data["month"] - 1) / 12
    )

    data["weekday_sin"] = np.sin(
        2 * np.pi * data["day_of_week"] / 7
    )

    data["weekday_cos"] = np.cos(
        2 * np.pi * data["day_of_week"] / 7
    )

    return data


# Build training features using earlier dates only
def build_training_features(data):

    unique_dates = sorted(data["date"].unique())

    blocks = np.array_split(unique_dates, 6)

    history = data[
        data["date"].isin(blocks[0])
    ].copy()

    feature_blocks = []

    for block in blocks[1:]:

        current = data[
            data["date"].isin(block)
        ].copy()

        stats = create_statistics(history)

        feature_blocks.append(
            add_features(current, stats)
        )

        history = pd.concat(
            [history, current],
            ignore_index=True
        )

    return pd.concat(
        feature_blocks,
        ignore_index=True
    )


# Input features
categorical_features = [
    "area_name",
    "road_intersection_name",
    "weather_conditions",
    "roadwork_and_construction_activity"
]

numerical_features = [
    "month",
    "day",
    "day_of_week",
    "is_weekend",
    "historical_road_mean",
    "historical_road_std",
    "historical_area_mean",
    "historical_weather_mean",
    "month_sin",
    "month_cos",
    "weekday_sin",
    "weekday_cos"
]

FEATURES = (
    categorical_features +
    numerical_features
)


# Evaluation function
def evaluate(actual, predicted):

    predicted = np.clip(predicted, 0, 100)

    actual_categories = [
        classify(x) for x in actual
    ]

    predicted_categories = [
        classify(x) for x in predicted
    ]

    return {

        "mae": float(
            mean_absolute_error(actual, predicted)
        ),

        "rmse": float(
            np.sqrt(
                mean_squared_error(actual, predicted)
            )
        ),

        "r2": float(
            r2_score(actual, predicted)
        ),

        "accuracy": float(
            accuracy_score(
                actual_categories,
                predicted_categories
            )
        ),

        "macro_f1": float(
            f1_score(
                actual_categories,
                predicted_categories,
                labels=["Low", "Medium", "High"],
                average="macro",
                zero_division=0
            )
        )
    }


def print_results(name, metrics):

    print("\nModel:", name)

    for key, value in metrics.items():
        print(f"{key.upper()}: {value:.4f}")


# Create preprocessing pipeline
def create_pipeline(model):

    preprocessor = ColumnTransformer(
        transformers=[

            (
                "categorical",
                OneHotEncoder(
                    handle_unknown="ignore"
                ),
                categorical_features
            ),

            (
                "numerical",
                StandardScaler(),
                numerical_features
            )
        ]
    )

    return Pipeline([
        ("preprocessor", preprocessor),
        ("model", model)
    ])


# Prepare training and validation data
train_stats = create_statistics(train)

train_features = build_training_features(train)

validation_features = add_features(
    validation, train_stats
)

X_train = train_features[FEATURES]
y_train = train_features[TARGET]

X_validation = validation_features[FEATURES]
y_validation = validation_features[TARGET]


print("\n===== BASELINE VALIDATION =====")

validation_results = {}


# Global average baseline
global_predictions = np.full(
    len(validation),
    train_stats["global_mean"]
)

validation_results["Global Average"] = evaluate(
    y_validation,
    global_predictions
)

print_results(
    "Global Average",
    validation_results["Global Average"]
)


# Road average baseline
road_predictions = validation_features[
    "historical_road_mean"
].values

validation_results["Historical Road Average"] = evaluate(
    y_validation,
    road_predictions
)

print_results(
    "Historical Road Average",
    validation_results["Historical Road Average"]
)


# Machine learning models
models = {

    "Linear Regression": LinearRegression(),

    "Random Forest": RandomForestRegressor(
        n_estimators=200,
        max_depth=10,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1
    ),

    "XGBoost": XGBRegressor(
        n_estimators=250,
        max_depth=4,
        learning_rate=0.03,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        n_jobs=-1
    )
}


print("\n===== ML MODEL VALIDATION =====")

pipelines = {}

for name, model in models.items():

    print("\nTraining:", name)

    pipeline = create_pipeline(model)

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(
        X_validation
    )

    metrics = evaluate(
        y_validation, predictions
    )

    validation_results[name] = metrics

    pipelines[name] = pipeline

    print_results(name, metrics)


# Select best overall method
best_name = min(
    validation_results,
    key=lambda name:
        validation_results[name]["rmse"]
)

print("\n===== BEST VALIDATION METHOD =====")
print(best_name)


# Combine training and validation data
final_train = pd.concat(
    [train, validation],
    ignore_index=True
)

final_stats = create_statistics(final_train)

final_train_features = build_training_features(
    final_train
)

test_features = add_features(
    test, final_stats
)

X_test = test_features[FEATURES]
y_test = test_features[TARGET]


# Train selected method
best_model = None

if best_name == "Global Average":

    test_predictions = np.full(
        len(test),
        final_stats["global_mean"]
    )

elif best_name == "Historical Road Average":

    test_predictions = test_features[
        "historical_road_mean"
    ].values

else:

    best_model = create_pipeline(
        models[best_name]
    )

    best_model.fit(
        final_train_features[FEATURES],
        final_train_features[TARGET]
    )

    test_predictions = best_model.predict(
        X_test
    )


# Final test evaluation
test_results = evaluate(
    y_test, test_predictions
)

print("\n===== FINAL TEST RESULTS =====")

print_results(best_name, test_results)


# Majority-class classification baseline
majority_class = (
    final_train[TARGET]
    .apply(classify)
    .mode()
    .iloc[0]
)

actual_classes = [
    classify(x) for x in y_test
]

majority_predictions = [
    majority_class
] * len(test)

majority_accuracy = accuracy_score(
    actual_classes,
    majority_predictions
)

majority_f1 = f1_score(
    actual_classes,
    majority_predictions,
    labels=["Low", "Medium", "High"],
    average="macro",
    zero_division=0
)

print("\n===== MAJORITY CLASS BASELINE =====")

print("Majority Class:", majority_class)

print("Accuracy:", round(
    majority_accuracy, 4
))

print("Macro F1:", round(
    majority_f1, 4
))


# Evaluate regression baselines on same test set
test_baselines = {

    "Global Average": evaluate(
        y_test,
        np.full(
            len(test),
            final_stats["global_mean"]
        )
    ),

    "Historical Road Average": evaluate(
        y_test,
        test_features["historical_road_mean"]
    )
}

print("\n===== TEST BASELINE COMPARISON =====")

for name, metrics in test_baselines.items():
    print_results(name, metrics)


# Save improved model bundle
model_dir = BASE_DIR / "models"

model_dir.mkdir(exist_ok=True)

bundle = {
    "model_name": best_name,
    "model": best_model,
    "statistics": final_stats,
    "features": FEATURES,
    "supported_locations": final_train[
        ["area_name", "road_intersection_name"]
    ].drop_duplicates().to_dict("records"),
    "weather_categories": sorted(
        final_train["weather_conditions"].unique()
    ),
    "roadwork_categories": sorted(
        final_train[
            "roadwork_and_construction_activity"
        ].unique()
    ),
    "training_end_date": str(
        final_train["date"].max().date()
    )
}

joblib.dump(
    bundle,
    model_dir / "improved_model.joblib"
)


# Save evaluation results
results = {

    "best_method": best_name,

    "validation_results": validation_results,

    "test_results": test_results,

    "test_baselines": test_baselines,

    "majority_class_baseline": {
        "class": majority_class,
        "accuracy": float(majority_accuracy),
        "macro_f1": float(majority_f1)
    }
}

with open(
    model_dir / "improved_model_results.json",
    "w"
) as file:

    json.dump(results, file, indent=4)


print("\n===== MODEL SAVED SUCCESSFULLY =====")

print("Saved: improved_model.joblib")

print("Saved: improved_model_results.json")
