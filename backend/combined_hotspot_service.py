
import json

from pathlib import Path

from analytics_service import (
    get_traffic_analytics
)

from live_hotspot_service import (
    get_live_hotspots
)


BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_FILE = (
    BASE_DIR / "data" / "combined_hotspots.json"
)


# Traffic map marker colours
TRAFFIC_COLORS = {
    "Low": "#22c55e",
    "Medium": "#eab308",
    "High": "#ef4444",
    "Closed": "#7f1d1d",
    "Unavailable": "#9ca3af"
}


# Combine historical and live information
def combine_road_information(
    historical_roads,
    live_locations
):

    live_lookup = {

        (location["area"], location["road"]):
            location

        for location in live_locations
    }

    combined = []

    for road in historical_roads:

        area = road["area_name"]

        road_name = road[
            "road_intersection_name"
        ]

        live = live_lookup.get(
            (area, road_name),
            {}
        )

        category = live.get(
            "live_category",
            "Unavailable"
        )

        record = {

            "area": area,

            "road": road_name,

            "latitude":
                live.get("latitude"),

            "longitude":
                live.get("longitude"),

            "matched_name":
                live.get("matched_name"),

            "address":
                live.get("address"),

            "location_verified":
                live.get(
                    "location_verified",
                    False
                ),

            "historical": {

                "average_congestion":
                    road["average_congestion"],

                "category":
                    road["traffic_category"],

                "average_speed":
                    road["average_speed"],

                "average_traffic_volume":
                    road["average_traffic_volume"],

                "high_traffic_frequency":
                    road["high_traffic_percentage"],

                "is_hotspot":
                    road["is_hotspot"],

                "rank":
                    road["rank"]
            },

            "live": {

                "available":
                    live.get("available", False),

                "congestion":
                    live.get("live_congestion"),

                "category": category,

                "current_speed":
                    live.get("current_speed"),

                "free_flow_speed":
                    live.get("free_flow_speed"),

                "delay_seconds":
                    live.get("delay_seconds"),

                "confidence":
                    live.get("confidence"),

                "road_closed":
                    live.get("road_closed"),

                "is_hotspot":
                    live.get("is_live_hotspot"),

                "reason":
                    live.get("reason")
            },

            "map_color":
                TRAFFIC_COLORS.get(
                    category,
                    TRAFFIC_COLORS["Unavailable"]
                )
        }

        combined.append(record)

    return combined


# Prepare map markers
def generate_map_markers(roads):

    markers = []

    for road in roads:

        latitude = road["latitude"]

        longitude = road["longitude"]

        # Do not create markers without coordinates
        if latitude is None or longitude is None:

            continue

        marker = {

            "name": road["road"],

            "area": road["area"],

            "latitude": latitude,

            "longitude": longitude,

            "matched_name":
                road["matched_name"],

            "address":
                road["address"],

            "location_verified":
                road["location_verified"],

            "traffic_category":
                road["live"]["category"],

            "congestion":
                road["live"]["congestion"],

            "current_speed":
                road["live"]["current_speed"],

            "historical_congestion":
                road["historical"][
                    "average_congestion"
                ],

            "color":
                road["map_color"],

            "is_live_hotspot":
                road["live"]["is_hotspot"],

            "road_closed":
                road["live"]["road_closed"]
        }

        markers.append(marker)

    return markers


# Generate complete hotspot report
def get_combined_hotspot_report():

    historical = get_traffic_analytics()

    live = get_live_hotspots()

    roads = combine_road_information(

        historical["road_analytics"],

        live["locations"]
    )

    historical_hotspots = [

        road

        for road in roads

        if road["historical"]["is_hotspot"]
    ]

    live_hotspots = [

        road

        for road in roads

        if road["live"]["is_hotspot"] is True
    ]

    live_hotspots.sort(

        key=lambda road:
            road["live"]["congestion"],

        reverse=True
    )

    closed_roads = [

        road

        for road in roads

        if road["live"]["road_closed"] is True
    ]

    unavailable_roads = [

        road

        for road in roads

        if road["live"]["category"]
        == "Unavailable"
    ]

    markers = generate_map_markers(roads)

    verified_markers = sum(

        marker["location_verified"]

        for marker in markers
    )

    return {

        "timestamp": live["timestamp"],

        "summary": {

            "total_roads": len(roads),

            "historical_hotspots":
                len(historical_hotspots),

            "live_hotspots":
                len(live_hotspots),

            "closed_roads":
                len(closed_roads),

            "unavailable_roads":
                len(unavailable_roads),

            "map_markers":
                len(markers),

            "verified_map_markers":
                verified_markers,

            "provisional_map_markers":
                len(markers) - verified_markers,

            "low_traffic":
                live["summary"]["low_traffic"],

            "medium_traffic":
                live["summary"]["medium_traffic"],

            "high_traffic":
                live["summary"]["high_traffic"],

            "classified_locations":
                live["summary"][
                    "classified_locations"
                ],

            "average_live_congestion":
                live["summary"][
                    "average_live_congestion"
                ]
        },

        "roads": roads,

        "historical_hotspots":
            historical_hotspots,

        "live_hotspots":
            live_hotspots,

        "closed_roads":
            closed_roads,

        "unavailable_roads":
            unavailable_roads,

        "map_markers":
            markers,

        "sources": {

            "historical":
                "Historical Bengaluru dataset",

            "live":
                "TomTom Live Traffic API"
        },

        "warning": (

            "Historical and live congestion "
            "scores have different definitions. "
            "Monitoring covers selected road "
            "segments, not the entire city. "
            "Provisional coordinates require "
            "geographic verification."
        )
    }


# Independent terminal test
if __name__ == "__main__":

    print(
        "===== COMBINED TRAFFIC HOTSPOT SYSTEM ====="
    )

    print(
        "\nFetching historical and live information..."
    )

    report = get_combined_hotspot_report()

    print("\nTime:", report["timestamp"])

    print("\n===== COMBINED SUMMARY =====")

    for key, value in report["summary"].items():

        print(f"{key}: {value}")

    print("\n===== ROAD-WISE TRAFFIC REPORT =====")

    for road in report["roads"]:

        print("\nRoad:", road["road"])

        print("Area:", road["area"])

        print(
            "Historical Congestion:",
            road["historical"][
                "average_congestion"
            ]
        )

        print(
            "Historical Category:",
            road["historical"]["category"]
        )

        print(
            "Historical Hotspot:",
            road["historical"]["is_hotspot"]
        )

        print(
            "Live Category:",
            road["live"]["category"]
        )

        if road["live"]["category"] == "Unavailable":

            print(
                "Reason:",
                road["live"]["reason"]
            )

        else:

            print(
                "Live Congestion:",
                road["live"]["congestion"]
            )

            print(
                "Current Speed:",
                road["live"]["current_speed"],
                "km/h"
            )

            print(
                "Live Hotspot:",
                road["live"]["is_hotspot"]
            )

            print(
                "Road Closed:",
                road["live"]["road_closed"]
            )

    print("\n===== LIVE HOTSPOTS =====")

    if report["live_hotspots"]:

        for road in report["live_hotspots"]:

            print(

                road["road"],

                "| Congestion:",

                road["live"]["congestion"]
            )

    elif report["summary"]["classified_locations"]:

        print(
            "No high-congestion hotspots "
            "among classified locations."
        )

    else:

        print(
            "Insufficient live traffic data."
        )

    print("\n===== MAP MARKERS =====")

    for marker in report["map_markers"]:

        print(

            marker["name"],

            "| Lat:", marker["latitude"],

            "| Lon:", marker["longitude"],

            "| Category:",
            marker["traffic_category"],

            "| Color:", marker["color"],

            "| Verified:",
            marker["location_verified"]
        )

    with open(

        OUTPUT_FILE,

        "w",

        encoding="utf-8"

    ) as file:

        json.dump(

            report,

            file,

            indent=4,

            allow_nan=False
        )

    print("\nCombined report saved to:")

    print(OUTPUT_FILE)

    print("\nNote:", report["warning"])

    print(
        "\n===== COMBINED HOTSPOT SYSTEM COMPLETED ====="
    )
