
from street_search import (
    search_street,
    get_result_name
)

from route_service import get_routes


# Search and select a location
def select_location(location_type):

    while True:

        query = input(

            f"\nEnter {location_type} location: "

        ).strip()

        if not query:

            print("Enter a valid location.")

            continue

        results = search_street(query)

        if not results:

            print(

                "No matching Bengaluru locations."
            )

            print("Try another location name.")

            continue

        print(

            f"\n===== {location_type.upper()} RESULTS ====="
        )

        for i, result in enumerate(

            results, start=1
        ):

            name = get_result_name(result)

            address = result.get(

                "address", {}

            ).get(

                "freeformAddress", ""
            )

            print(f"\n{i}. {name}")

            print(f"   {address}")

        print("\n0. Search again")

        while True:

            try:

                choice = int(

                    input("\nSelect location number: ")
                )

                if choice == 0:

                    break

                if 1 <= choice <= len(results):

                    return results[choice - 1]

                print(

                    "Invalid selection. Try again."
                )

            except ValueError:

                print("Enter a valid number.")


# Extract location information
def extract_location(result):

    return {

        "name": get_result_name(result),

        "address": result.get(

            "address", {}

        ).get(

            "freeformAddress", ""
        ),

        "latitude": result["position"]["lat"],

        "longitude": result["position"]["lon"]
    }


# Generate dynamic route recommendation
def get_smart_routes(
    source_result,
    destination_result
):

    source = extract_location(

        source_result
    )

    destination = extract_location(

        destination_result
    )

    if (

        source["latitude"] == destination["latitude"]

        and source["longitude"] == destination["longitude"]

    ):

        return {

            "error": (

                "Source and destination "

                "cannot be the same."
            )
        }

    result = get_routes(

        source["latitude"],

        source["longitude"],

        destination["latitude"],

        destination["longitude"]
    )

    if "error" in result:

        return result

    result["source_location"] = source

    result["destination_location"] = destination

    return result


# Display route comparison
def display_routes(result):

    source = result["source_location"]

    destination = result["destination_location"]

    print("\n===== SELECTED JOURNEY =====")

    print("Source:", source["name"])

    print("Source Address:", source["address"])

    print("Destination:", destination["name"])

    print(

        "Destination Address:",

        destination["address"]
    )

    print(

        "\nAvailable Routes:",

        result["total_routes"]
    )

    print("\n===== ROUTE COMPARISON =====")

    for route in result["routes"]:

        print("\nRoute:", route["route_id"])

        print("Rank:", route["rank"])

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

            print("Status: RECOMMENDED ROUTE")

    best = result["recommended_route"]

    print("\n===== BEST ROUTE RECOMMENDATION =====")

    print("Source:", source["name"])

    print("Destination:", destination["name"])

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

        "\n===== SMART ROUTING COMPLETED ====="
    )


# Independent terminal test
if __name__ == "__main__":

    print(

        "===== DYNAMIC SMART ROUTING SYSTEM ====="
    )

    source = select_location("source")

    destination = select_location("destination")

    print("\nFetching traffic-aware routes...")

    result = get_smart_routes(

        source,

        destination
    )

    if "error" in result:

        print("\nError:", result["error"])

    else:

        display_routes(result)
