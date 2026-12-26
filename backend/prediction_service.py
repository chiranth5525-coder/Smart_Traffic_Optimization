
import pandas as pd
import joblib

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]


# Load trained ML model
ml_model = joblib.load(
    BASE_DIR / "models" / "best_model.joblib"
)


# Load historical statistics
historical_bundle = joblib.load(
    BASE_DIR / "models" / "improved_model.joblib"
)

statistics = historical_bundle["statistics"]

supported_locations = historical_bundle[
    "supported_locations"
]

weather_categories = historical_bundle[
    "weather_categories"
]

roadwork_categories = historical_bundle[
    "roadwork_categories"
]


# Classify congestion
def classify_traffic(congestion):

    if congestion < 40:
        return "Low"

    elif congestion < 70:
        return "Medium"

    return "High"


# Return supported ML locations
def get_supported_locations():

    return supported_locations


# Generate traffic prediction
def predict_traffic(
    area,
    road,
    prediction_date,
    weather,
    roadwork
):

    # Validate location
    valid_location = any(

        location["area_name"] == area
        and location["road_intersection_name"] == road

        for location in supported_locations
    )

    if not valid_location:

        return {
            "error": (
                "Historical ML prediction is unavailable "
                "for this road."
            )
        }

    # Validate weather
    if weather not in weather_categories:

        return {
            "error": "Unsupported weather condition",
            "allowed_values": weather_categories
        }

    # Validate roadwork
    if roadwork not in roadwork_categories:

        return {
            "error": "Unsupported roadwork condition",
            "allowed_values": roadwork_categories
        }

    # Validate date
    try:

        date = pd.to_datetime(
            prediction_date,
            format="%Y-%m-%d"
        )

        if pd.isna(date):
            raise ValueError("Invalid date")

    except (ValueError, TypeError):

        return {
            "error": "Invalid date. Use YYYY-MM-DD."
        }

    # Extract date features
    day_of_week = date.day_of_week

    is_weekend = int(
        day_of_week >= 5
    )

    # Prepare ML input
    input_data = pd.DataFrame([{

        "area_name": area,

        "road_intersection_name": road,

        "weather_conditions": weather,

        "roadwork_and_construction_activity": roadwork,

        "month": date.month,

        "day": date.day,

        "day_of_week": day_of_week,

        "is_weekend": is_weekend

    }])

    # Generate ML prediction
    prediction = float(
        ml_model.predict(input_data)[0]
    )

    prediction = max(
        0, min(100, prediction)
    )

    # Calculate historical road average
    road_key = (area, road)

    historical_average = float(
        statistics["road_mean"][road_key]
    )

    # Return prediction result
    return {

        "area": area,

        "road": road,

        "prediction_date": str(date.date()),

        "day": date.day_name(),

        "weather": weather,

        "roadwork": roadwork,

        "predicted_congestion": round(
            prediction, 2
        ),

        "traffic_category": classify_traffic(
            prediction
        ),

        "historical_average": round(
            historical_average, 2
        ),

        "historical_category": classify_traffic(
            historical_average
        ),

        "model": "Linear Regression",

        "historical_method": (
            "Historical Road Average"
        ),

        "training_end_date": historical_bundle[
            "training_end_date"
        ],

        "prediction_type": (
            "Daily historical model estimate"
        ),

        "warning": (
            "Based on historical data ending in 2024. "
            "Not a verified live traffic forecast."
        )
    }


# Independent terminal test
if __name__ == "__main__":

    print(
        "===== ML TRAFFIC PREDICTION TEST ====="
    )

    # Fixed test inputs
    area = "M.G. Road"

    road = "Trinity Circle"

    prediction_date = pd.Timestamp.now(
        tz="Asia/Kolkata"
    ).strftime("%Y-%m-%d")

    weather = "Clear"

    roadwork = "Yes"

    print("\nUsing predefined test inputs.")
    print("Weather and roadwork are test assumptions.")

    # Generate prediction
    result = predict_traffic(
        area,
        road,
        prediction_date,
        weather,
        roadwork
    )

    if "error" in result:

        print("\nError:", result["error"])

    else:

        print("\n===== ML PREDICTION REPORT =====")

        print("Area:", result["area"])

        print("Road:", result["road"])

        print("Prediction Date:",
              result["prediction_date"])

        print("Day:", result["day"])

        print("Weather:", result["weather"])

        print("Roadwork:", result["roadwork"])

        print("\nML Predicted Congestion:",
              result["predicted_congestion"], "/ 100")

        print("Predicted Traffic Category:",
              result["traffic_category"])

        print("\nHistorical Average Congestion:",
              result["historical_average"], "/ 100")

        print("Historical Traffic Category:",
              result["historical_category"])

        print("\nML Model:", result["model"])

        print("Historical Method:",
              result["historical_method"])

        print("Training End Date:",
              result["training_end_date"])

        print("Prediction Type:",
              result["prediction_type"])

        print("Note:", result["warning"])

        print("\n===== PREDICTION COMPLETED =====")
