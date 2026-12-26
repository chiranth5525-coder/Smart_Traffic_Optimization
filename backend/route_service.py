
import os
import requests

from pathlib import Path
from dotenv import load_dotenv


load_dotenv(
    Path(__file__).parent / ".env"
)

API_KEY = os.getenv("TOMTOM_API_KEY")


# Route ranking weights
TRAFFIC_WEIGHT = 0.50
TIME_WEIGHT = 0.35
DISTANCE_WEIGHT = 0.15


# Convert seconds into readable time
def format_duration(seconds):

    seconds = int(seconds)

    hours = seconds // 3600

    minutes = (seconds % 3600) // 60

    remaining_seconds = seconds % 60

    if hours > 0:

        return (
            f"{hours} hr {minutes} min "
            f"{remaining_seconds} sec"
        )

    return (
        f"{minutes} min "
        f"{remaining_seconds} sec"
    )


# Normalize route values between 0 and 1
def normalize(value, minimum, maximum):

    if maximum == minimum:

        return 0.0

    return (
        (value - minimum)
        / (maximum - minimum)
    )


# Calculate traffic delay percentage
def calculate_delay_percentage(
    travel_time,
    traffic_delay
):

    if travel_time <= 0:

        return None

    return round(
        min(
            100,
            max(
                0,
                traffic_delay / travel_time * 100
            )
        ),
        2
    )


# Project-defined route traffic classification
def classify_route_traffic(delay_percentage):

    if delay_percentage is None:

        return "Unavailable"

    if delay_percentage < 15:

        return "Low"

    elif delay_percentage < 35:

        return "Medium"

    return "High"


# Rank routes using weighted scoring
def rank_routes(routes):

    if not routes:

        return []

    delays = [
        route["traffic_delay_seconds"]
        for route in routes
    ]

    times = [
        route["travel_time_seconds"]
        for route in routes
    ]

    distances = [
        route["distance_meters"]
        for route in routes
    ]

    for route in routes:

        normalized_delay = normalize(

            route["traffic_delay_seconds"],

            min(delays),

            max(delays)
        )

        normalized_time = normalize(

            route["travel_time_seconds"],

            min(times),

            max(times)
        )

        normalized_distance = normalize(

            route["distance_meters"],

            min(distances),

            max(distances)
        )

        score = (

            TRAFFIC_WEIGHT
            * normalized_delay

            + TIME_WEIGHT
            * normalized_time

            + DISTANCE_WEIGHT
            * normalized_distance
        )

        route["route_score"] = round(
            score, 6
        )

    ranked = sorted(

        routes,

        key=lambda route: (

            route["route_score"],

            route["travel_time_seconds"],

            route["traffic_delay_seconds"]
        )
    )

    for rank, route in enumerate(
        ranked, start=1
    ):

        route["rank"] = rank

        route["recommended"] = (
            rank == 1
        )

    return ranked


# Retrieve traffic-aware alternative routes
def get_routes(
    source_latitude,
    source_longitude,
    destination_latitude,
    destination_longitude
):

    if not API_KEY:

        return {
            "error": "TomTom API key not found."
        }

    locations = (

        f"{source_latitude},"
        f"{source_longitude}:"

        f"{destination_latitude},"
        f"{destination_longitude}"
    )

    url = (

        "https://api.tomtom.com/"
        "routing/1/calculateRoute/"

        f"{locations}/json"
    )

    params = {

        "key": API_KEY,

        "traffic": "true",

        "routeType": "fastest",

        "travelMode": "car",

        "maxAlternatives": 2,

        "computeTravelTimeFor": "all",

        "routeRepresentation": "polyline",

        "departAt": "now"
    }

    try:

        response = requests.get(

            url,

            params=params,

            timeout=30
        )

        if response.status_code != 200:

            return {

                "error": (
                    f"Routing API error: "
                    f"{response.status_code}"
                )
            }

        data = response.json()

        raw_routes = data.get(
            "routes", []
        )

        if not raw_routes:

            return {
                "error": "No driving routes found."
            }

        routes = []

        for index, raw_route in enumerate(
            raw_routes, start=1
        ):

            summary = raw_route["summary"]

            distance = summary[
                "lengthInMeters"
            ]

            travel_time = summary[
                "travelTimeInSeconds"
            ]

            traffic_delay = summary.get(
                "trafficDelayInSeconds"
            )

            # Do not assume missing delay is zero
            if traffic_delay is None:

                continue

            traffic_delay = max(
                0, traffic_delay
            )

            no_traffic_time = summary.get(
                "noTrafficTravelTimeInSeconds"
            )

            delay_percentage = (
                calculate_delay_percentage(
                    travel_time,
                    traffic_delay
                )
            )

            traffic_category = (
                classify_route_traffic(
                    delay_percentage
                )
            )

            # Extract coordinates for map display
            coordinates = []

            for leg in raw_route.get(
                "legs", []
            ):

                for point in leg.get(
                    "points", []
                ):

                    coordinates.append([

                        point["latitude"],

                        point["longitude"]
                    ])

            routes.append({

                "route_id": index,

                "distance_meters": distance,

                "distance_km": round(
                    distance / 1000, 2
                ),

                "travel_time_seconds":
                    travel_time,

                "travel_time":
                    format_duration(
                        travel_time
                    ),

                "traffic_delay_seconds":
                    traffic_delay,

                "traffic_delay":
                    format_duration(
                        traffic_delay
                    ),

                "no_traffic_time_seconds":
                    no_traffic_time,

                "traffic_delay_percentage":
                    delay_percentage,

                "traffic_category":
                    traffic_category,

                "departure_time":
                    summary.get(
                        "departureTime"
                    ),

                "arrival_time":
                    summary.get(
                        "arrivalTime"
                    ),

                "coordinates": coordinates
            })

        if not routes:

            return {

                "error": (
                    "Route traffic information "
                    "is unavailable."
                )
            }

        # Rank available routes
        ranked_routes = rank_routes(
            routes
        )

        recommended_route = ranked_routes[0]

        # Fastest available route
        fastest_route = min(

            ranked_routes,

            key=lambda route:
                route["travel_time_seconds"]
        )

        # Shortest available route
        shortest_route = min(

            ranked_routes,

            key=lambda route:
                route["distance_meters"]
        )

        # Route with lowest reported delay
        least_traffic_route = min(

            ranked_routes,

            key=lambda route: (

                route["traffic_delay_seconds"],

                route["travel_time_seconds"]
            )
        )

        # Slowest available route
        slowest_route = max(

            ranked_routes,

            key=lambda route:
                route["travel_time_seconds"]
        )

        time_saved = (

            slowest_route["travel_time_seconds"]

            - recommended_route[
                "travel_time_seconds"
            ]
        )

        return {

            "source": {

                "latitude": source_latitude,

                "longitude": source_longitude
            },

            "destination": {

                "latitude": destination_latitude,

                "longitude": destination_longitude
            },

            "total_routes": len(ranked_routes),

            "recommended_route":
                recommended_route,

            "fastest_route_id":
                fastest_route["route_id"],

            "shortest_route_id":
                shortest_route["route_id"],

            "least_traffic_route_id":
                least_traffic_route["route_id"],

            "time_saved_seconds":
                time_saved,

            "time_saved":
                format_duration(time_saved),

            "routes": ranked_routes,

            "ranking_weights": {

                "traffic_delay": TRAFFIC_WEIGHT,

                "travel_time": TIME_WEIGHT,

                "distance": DISTANCE_WEIGHT
            },

            "data_source":
                "TomTom Routing API",

            "recommendation_method":
                "Traffic-aware weighted ranking"
        }

    except requests.exceptions.RequestException:

        return {
            "error": "Routing API connection failed."
        }

    except (KeyError, ValueError, TypeError):

        return {
            "error": "Invalid routing API response."
        }


# Independent routing test
if __name__ == "__main__":

    print(
        "===== SMART ROUTE RECOMMENDATION ====="
    )

    # Fixed test coordinates
    source_name = "Silk Board Junction"

    source_latitude = 12.917279

    source_longitude = 77.622744

    destination_name = "Whitefield Main Road"

    destination_latitude = 13.000502

    destination_longitude = 77.679613

    print("\nSource:", source_name)

    print("Destination:", destination_name)

    print("\nFetching traffic-aware routes...")

    result = get_routes(

        source_latitude,

        source_longitude,

        destination_latitude,

        destination_longitude
    )

    if "error" in result:

        print("\nError:", result["error"])

    else:

        print(
            "\nTotal Available Routes:",
            result["total_routes"]
        )

        print("\n===== ROUTE COMPARISON =====")

        for route in result["routes"]:

            print(
                "\nRoute:",
                route["route_id"]
            )

            print(
                "Rank:",
                route["rank"]
            )

            print(
                "Distance:",
                route["distance_km"],
                "km"
            )

            print(
                "Travel Time:",
                route["travel_time"]
            )

            print(
                "Traffic Delay:",
                route["traffic_delay"]
            )

            print(
                "Traffic Delay Percentage:",
                route["traffic_delay_percentage"],
                "%"
            )

            print(
                "Traffic Category:",
                route["traffic_category"]
            )

            print(
                "Route Score:",
                route["route_score"]
            )

            print(
                "Estimated Arrival:",
                route["arrival_time"]
            )

            print(
                "Map Coordinate Points:",
                len(route["coordinates"])
            )

            if route["recommended"]:

                print(
                    "Status: RECOMMENDED ROUTE"
                )

        best = result["recommended_route"]

        print("\n===== BEST ROUTE =====")

        print(
            "Recommended Route:",
            best["route_id"]
        )

        print(
            "Distance:",
            best["distance_km"],
            "km"
        )

        print(
            "Estimated Travel Time:",
            best["travel_time"]
        )

        print(
            "Traffic Delay:",
            best["traffic_delay"]
        )

        print(
            "Traffic Category:",
            best["traffic_category"]
        )

        print(
            "Fastest Route:",
            result["fastest_route_id"]
        )

        print(
            "Shortest Available Route:",
            result["shortest_route_id"]
        )

        print(
            "Least Traffic Delay Route:",
            result["least_traffic_route_id"]
        )

        print(
            "Estimated Time Saved vs Slowest Route:",
            result["time_saved"]
        )

        print(
            "Data Source:",
            result["data_source"]
        )

        print(
            "\n===== ROUTE RECOMMENDATION COMPLETED ====="
        )
