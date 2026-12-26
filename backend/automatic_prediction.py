import re
import json
import pandas as pd

from concurrent.futures import ThreadPoolExecutor

from street_search import search_street
from traffic_service import get_live_traffic
from weather_service import get_weather
from incident_service import get_traffic_incidents

from prediction_service import (
    predict_traffic,
    get_supported_locations,
    classify_traffic
)


# ==========================================
# NORMALIZE ROAD NAMES
# ==========================================

def normalize_name(name):

    return " ".join(
        re.findall(
            r"[a-z0-9]+",
            str(name or "").lower()
        )
    )


# ==========================================
# KNOWN ROAD NAME ALIASES
# ==========================================

ROAD_ALIASES = {

    "silk board": "Silk Board Junction",

    "central silk board": "Silk Board Junction",

    "silk board circle": "Silk Board Junction",

    "silk board flyover": "Silk Board Junction",

    "central silk board flyover": "Silk Board Junction",

    "central silk board junction": "Silk Board Junction",

    "silk bord circle": "Silk Board Junction",

    "silk bord junction": "Silk Board Junction",

    "silk bord flyover": "Silk Board Junction",

    "bellary road": "Ballari Road",

    "100 ft road": "100 Feet Road",

    "100 feet rd": "100 Feet Road",

    "itpl main rd": "ITPL Main Road",

    "marathahalli flyover": "Marathahalli Bridge",

    "hosur main road": "Hosur Road"
}


# ==========================================
# EXTRACT LOCATION NAME
# ==========================================

def get_location_name(result):

    address = result.get("address") or {}

    poi = result.get("poi") or {}

    return (
        poi.get("name")
        or address.get("streetName")
        or address.get("freeformAddress")
        or "Unknown location"
    )


# ==========================================
# MATCH HISTORICAL DATASET ROAD
# ==========================================

def find_supported_road(selected):

    address = selected.get("address") or {}

    poi = selected.get("poi") or {}

    locations = get_supported_locations()

    def match_name(name):

        normalized = normalize_name(name)

        if not normalized:
            return []

        alias = ROAD_ALIASES.get(normalized)

        if alias:

            normalized = normalize_name(alias)

        matches = []

        for location in locations:

            road = normalize_name(
                location["road_intersection_name"]
            )

            if normalized == road:

                if location not in matches:

                    matches.append(location)

        return matches

    # First priority: explicitly selected POI name
    poi_name = poi.get("name", "")

    if poi_name:

        matches = match_name(poi_name)

        if len(matches) == 1:

            return matches[0]

        # Avoid assigning an unrelated street prediction
        # to an unsupported point of interest.
        return None

    # Second priority: selected street name
    street_name = address.get("streetName", "")

    matches = match_name(street_name)

    if len(matches) == 1:

        return matches[0]

    # Unsupported or ambiguous historical location
    return None


# ==========================================
# AUTOMATIC WEATHER CATEGORY MAPPING
# ==========================================

def map_weather_condition(weather_data):

    if "error" in weather_data:

        return None

    condition = weather_data.get(
        "weather_condition"
    )

    weather_mapping = {

        "Clear": "Clear",

        "Cloudy": "Overcast",

        "Overcast": "Overcast",

        "Fog": "Fog",

        "Rain": "Rain",

        "Drizzle": "Rain",

        "Rain Showers": "Rain",

        "Thunderstorm": "Rain",

        "Windy": "Windy"
    }

    mapped = weather_mapping.get(condition)

    wind_speed = weather_data.get(
        "wind_speed"
    )

    # Project-defined windy weather threshold
    if (
        mapped in ["Clear", "Overcast"]
        and wind_speed is not None
        and wind_speed >= 30
    ):

        return "Windy"

    return mapped


# ==========================================
# AUTOMATIC ML TRAFFIC PREDICTION
# ==========================================

def get_automatic_prediction(
    selected,
    weather_data,
    incident_data
):

    location = find_supported_road(selected)

    if location is None:

        return {

            "available": False,

            "reason": (
                "No unambiguous historical road "
                "match was found."
            )
        }

    # Automatically retrieve compatible weather category
    weather = map_weather_condition(
        weather_data
    )

    if weather is None:

        return {

            "available": False,

            "reason": (
                "Compatible weather data "
                "is unavailable."
            )
        }

    # Automatically use today's date in India
    today = pd.Timestamp.now(
        tz="Asia/Kolkata"
    ).strftime("%Y-%m-%d")

    area = location["area_name"]

    road = location["road_intersection_name"]

    # Nearby incident reports cannot establish the
    # exact roadwork condition of the selected road.
    # Therefore, evaluate both possible scenarios.

    prediction_no = predict_traffic(

        area,

        road,

        today,

        weather,

        "No"
    )

    prediction_yes = predict_traffic(

        area,

        road,

        today,

        weather,

        "Yes"
    )

    # Check prediction errors
    if (
        "error" in prediction_no
        or "error" in prediction_yes
    ):

        return {

            "available": False,

            "reason": "ML prediction failed."
        }

    # Extract predicted congestion
    congestion_no = prediction_no[
        "predicted_congestion"
    ]

    congestion_yes = prediction_yes[
        "predicted_congestion"
    ]

    minimum = min(
        congestion_no,
        congestion_yes
    )

    maximum = max(
        congestion_no,
        congestion_yes
    )

    # Classify both prediction scenarios
    category_min = classify_traffic(minimum)

    category_max = classify_traffic(maximum)

    if category_min == category_max:

        category = category_min

    else:

        category = (
            f"{category_min} to {category_max}"
        )

    # Return automatic ML prediction
    return {

        "available": True,

        "area": area,

        "road": road,

        "prediction_date": today,

        "weather_used": weather,

        "roadwork_status": incident_data.get(
            "roadwork_status", "Unknown"
        ),

        "exact_roadwork_status": "Unknown",

        "prediction_without_roadwork":
            congestion_no,

        "prediction_with_roadwork":
            congestion_yes,

        "minimum_congestion": minimum,

        "maximum_congestion": maximum,

        "traffic_category": category,

        "historical_average": prediction_no[
            "historical_average"
        ],

        "model": "Linear Regression",

        "training_end_date": prediction_no[
            "training_end_date"
        ],

        "prediction_type": (
            "Daily historical scenario estimate"
        ),

        "warning": (
            "Historical road-name match only. "
            "The range represents two roadwork "
            "scenarios, not a statistical confidence "
            "interval or live traffic forecast."
        )
    }


# ==========================================
# COMBINED SMART TRAFFIC REPORT
# ==========================================

def get_smart_traffic_report(selected):

    address = selected.get("address") or {}

    position = selected["position"]

    latitude = position["lat"]

    longitude = position["lon"]

    name = get_location_name(selected)

    full_address = (
        address.get("freeformAddress")
        or name
    )

    # Fetch live traffic, weather and incidents
    # simultaneously to reduce response time.

    with ThreadPoolExecutor(
        max_workers=3
    ) as executor:

        traffic_future = executor.submit(

            get_live_traffic,

            latitude,

            longitude
        )

        weather_future = executor.submit(

            get_weather,

            latitude,

            longitude
        )

        incident_future = executor.submit(

            get_traffic_incidents,

            latitude,

            longitude
        )

        traffic = traffic_future.result()

        weather = weather_future.result()

        incidents = incident_future.result()

    # Generate automatic ML prediction
    prediction = get_automatic_prediction(

        selected,

        weather,

        incidents
    )

    # Combined response for FastAPI and React
    return {

        "location": {

            "name": name,

            "address": full_address,

            "latitude": latitude,

            "longitude": longitude
        },

        "timestamp": pd.Timestamp.now(
            tz="Asia/Kolkata"
        ).isoformat(),

        "live_traffic": traffic,

        "weather": weather,

        "incidents": incidents,

        "ml_prediction": prediction
    }


# ==========================================
# INDEPENDENT TERMINAL TEST
# ==========================================

if __name__ == "__main__":

    print("\n====================================")

    print("       SMART TRAFFIC SYSTEM")

    print("====================================")

    query = input(
        "\nSearch Bengaluru road: "
    ).strip()

    if not query:

        print("Enter a location name.")

        raise SystemExit

    results = search_street(query)

    if not results:

        print("No matching locations found.")

        raise SystemExit

    print("\n===== SEARCH RESULTS =====")

    for i, result in enumerate(
        results, start=1
    ):

        name = get_location_name(result)

        address = (
            result.get("address") or {}
        ).get("freeformAddress", "")

        print(f"\n{i}. {name}")

        print(f"   {address}")

    try:

        choice = int(
            input("\nSelect location number: ")
        )

        if choice < 1 or choice > len(results):

            print("Invalid selection.")

            raise SystemExit

    except ValueError:

        print("Enter a valid number.")

        raise SystemExit

    selected = results[choice - 1]

    # Display selected location
    print("\n===== SELECTED LOCATION =====")

    print(
        "Name:",
        get_location_name(selected)
    )

    # Test historical road matching
    matched_road = find_supported_road(selected)

    print("\n===== HISTORICAL ROAD MATCH =====")

    if matched_road:

        print(
            "Dataset Area:",
            matched_road["area_name"]
        )

        print(
            "Dataset Road:",
            matched_road["road_intersection_name"]
        )

    else:

        print("No supported historical road match.")

    print("\nFetching traffic information...")

    report = get_smart_traffic_report(selected)

    # Display complete report
    print("\n===== SMART TRAFFIC REPORT =====")

    print(
        json.dumps(
            report,
            indent=4,
            ensure_ascii=False,
            default=str
        )
    )

    print("\n===== ML PREDICTION STATUS =====")

    prediction = report["ml_prediction"]

    if prediction["available"]:

        print("Prediction successful!")

        print(
            "Historical Road:",
            prediction["road"]
        )

        print(
            "Predicted Congestion:",
            prediction["minimum_congestion"],
            "to",
            prediction["maximum_congestion"]
        )

        print(
            "Traffic Category:",
            prediction["traffic_category"]
        )

        print(
            "ML Model:",
            prediction["model"]
        )

    else:

        print(
            "Prediction unavailable:",
            prediction["reason"]
        )

    print("\n===== MONITORING COMPLETED =====")