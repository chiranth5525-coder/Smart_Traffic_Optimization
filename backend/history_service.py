
from database import (
    SessionLocal,
    TrafficHistory,
    RouteHistory,
    SignalHistory,
    init_db
)


# Convert database records into dictionaries
def serialize_record(record):

    result = {}

    for column in record.__table__.columns:

        value = getattr(record, column.name)

        if column.name == "created_at" and value:

            value = value.isoformat() + "Z"

        result[column.name] = value

    return result


# Save a record safely
def save_record(record):

    with SessionLocal() as db:

        try:

            db.add(record)
            db.commit()
            db.refresh(record)

            return serialize_record(record)

        except Exception:

            db.rollback()
            raise


# Save traffic search
def save_traffic_history(report):

    location = report.get("location") or {}

    traffic = report.get("live_traffic") or {}

    weather = report.get("weather") or {}

    prediction = report.get("ml_prediction") or {}

    # Store the midpoint of the historical
    # prediction scenario range when available
    predicted_congestion = None

    if prediction.get("available"):

        minimum = prediction.get(
            "minimum_congestion"
        )

        maximum = prediction.get(
            "maximum_congestion"
        )

        if minimum is not None and maximum is not None:

            predicted_congestion = round(
                (minimum + maximum) / 2,
                2
            )

    record = TrafficHistory(

        street_name=location.get(
            "name", "Unknown"
        ),

        address=location.get("address"),

        latitude=location.get("latitude"),

        longitude=location.get("longitude"),

        current_speed=traffic.get("current_speed"),

        free_flow_speed=traffic.get("free_flow_speed"),

        congestion=traffic.get("congestion"),

        traffic_category=traffic.get(
            "traffic_category", "Unavailable"
        ),

        temperature=weather.get("temperature"),

        weather_condition=weather.get(
            "weather_condition"
        ),

        predicted_congestion=predicted_congestion
    )

    return save_record(record)


# Save recommended route
def save_route_history(report):

    source = report.get("source_location") or {}

    destination = report.get(
        "destination_location"
    ) or {}

    recommended = report.get("recommended_route")

    # Support either a route dictionary or route ID
    if not isinstance(recommended, dict):

        recommended = next(

            (
                route

                for route in report.get("routes", [])

                if route.get("route_id") == recommended
                or route.get("recommended") is True
            ),

            None
        )

    if not recommended:
        return None

    record = RouteHistory(

        source=source.get("name", "Unknown"),

        destination=destination.get(
            "name", "Unknown"
        ),

        distance_km=recommended.get("distance_km"),

        travel_time_seconds=recommended.get(
            "travel_time_seconds"
        ),

        traffic_delay_seconds=recommended.get(
            "traffic_delay_seconds"
        ),

        traffic_category=recommended.get(
            "traffic_category"
        ),

        recommended_route_id=recommended.get(
            "route_id"
        )
    )

    return save_record(record)


# Save optimized signal timings
def save_signal_history(
    intersection_name,
    result
):

    plan = result.get("signal_plan") or {}

    record = SignalHistory(

        intersection_name=intersection_name,

        north_south_demand=result.get(
            "north_south_demand"
        ),

        east_west_demand=result.get(
            "east_west_demand"
        ),

        north_south_green=plan.get(
            "north_south_green"
        ),

        east_west_green=plan.get(
            "east_west_green"
        ),

        cycle_time=plan.get("cycle_time"),

        controller=result.get(
            "algorithm", "Genetic Algorithm"
        )
    )

    return save_record(record)


# Retrieve recent records
def get_recent_records(model, limit=20):

    limit = max(1, min(int(limit), 100))

    with SessionLocal() as db:

        records = (

            db.query(model)

            .order_by(model.id.desc())

            .limit(limit)

            .all()
        )

        return [
            serialize_record(record)
            for record in records
        ]


def get_traffic_history(limit=20):

    return get_recent_records(
        TrafficHistory, limit
    )


def get_route_history(limit=20):

    return get_recent_records(
        RouteHistory, limit
    )


def get_signal_history(limit=20):

    return get_recent_records(
        SignalHistory, limit
    )


# Retrieve all history categories
def get_all_history(limit=20):

    return {

        "traffic_history":
            get_traffic_history(limit),

        "route_history":
            get_route_history(limit),

        "signal_history":
            get_signal_history(limit)
    }


if __name__ == "__main__":

    init_db()

    print("===== HISTORY SERVICE TEST =====")

    history = get_all_history()

    for name, records in history.items():

        print(f"{name}: {len(records)} records")

    print("\nHistory service working successfully.")
