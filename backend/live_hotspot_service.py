
import json

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from concurrent.futures import ThreadPoolExecutor

from hotspot_registry import (
    load_registry
)

from traffic_service import (
    get_live_traffic
)


BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_FILE = (
    BASE_DIR / "data" / "live_hotspots.json"
)


# Map marker colours
TRAFFIC_COLORS = {
    "Low": "#22c55e",
    "Medium": "#eab308",
    "High": "#ef4444",
    "Closed": "#7f1d1d",
    "Unavailable": "#9ca3af"
}


# Retrieve traffic for one mapped location
def monitor_location(location):

    record = {
        "area": location["area"],
        "road": location["road"],
        "historical_congestion":
            location["historical_congestion"],
        "historical_category":
            location["historical_category"],
        "historical_hotspot":
            location["historical_hotspot"]
    }

    if not location["available"]:

        return {
            **record,
            "available": False,
            "live_category": "Unavailable",
            "is_live_hotspot": None,
            "color": TRAFFIC_COLORS["Unavailable"],
            "reason": location.get(
                "reason",
                "Coordinates unavailable."
            )
        }

    latitude = location["latitude"]

    longitude = location["longitude"]

    traffic = get_live_traffic(
        latitude,
        longitude
    )

    record.update({
        "latitude": latitude,
        "longitude": longitude,
        "matched_name": location["matched_name"],
        "address": location["address"],
        "location_verified": location.get(
            "verified", False
        ),
        "area_matched": location.get(
            "area_matched", False
        )
    })

    if "error" in traffic:

        return {
            **record,
            "available": False,
            "live_category": "Unavailable",
            "is_live_hotspot": None,
            "color": TRAFFIC_COLORS["Unavailable"],
            "reason": traffic["error"]
        }

    congestion = traffic["congestion"]

    category = traffic["traffic_category"]

    road_closed = traffic["road_closed"]

    if road_closed:

        is_hotspot = None

    elif congestion is None:

        is_hotspot = None

    else:

        is_hotspot = congestion >= 70

    return {
        **record,
        "available": True,
        "current_speed":
            traffic["current_speed"],
        "free_flow_speed":
            traffic["free_flow_speed"],
        "live_congestion": congestion,
        "live_category": category,
        "delay_seconds":
            traffic["delay_seconds"],
        "confidence":
            traffic["confidence"],
        "road_closed": road_closed,
        "is_live_hotspot": is_hotspot,
        "color": TRAFFIC_COLORS.get(
            category,
            TRAFFIC_COLORS["Unavailable"]
        ),
        "source": traffic["source"]
    }


# Generate live traffic hotspot report
def get_live_hotspots():

    locations = load_registry()

    # Limit simultaneous API requests
    with ThreadPoolExecutor(
        max_workers=3
    ) as executor:

        monitored = list(
            executor.map(
                monitor_location,
                locations
            )
        )

    available = [
        location
        for location in monitored
        if location["available"]
    ]

    classified = [
        location
        for location in available
        if location["live_category"] in [
            "Low", "Medium", "High"
        ]
    ]

    unavailable = [
        location
        for location in monitored
        if location["live_category"] == "Unavailable"
    ]

    hotspots = [
        location
        for location in classified
        if location["is_live_hotspot"] is True
    ]

    hotspots.sort(
        key=lambda location:
            location["live_congestion"],
        reverse=True
    )

    closed_roads = [
        location
        for location in available
        if location["road_closed"]
    ]

    low_count = sum(
        location["live_category"] == "Low"
        for location in classified
    )

    medium_count = sum(
        location["live_category"] == "Medium"
        for location in classified
    )

    high_count = sum(
        location["live_category"] == "High"
        for location in classified
    )

    if classified:

        average_congestion = round(
            sum(
                location["live_congestion"]
                for location in classified
            ) / len(classified),
            2
        )

    else:

        average_congestion = None

    return {
        "timestamp": datetime.now(
            ZoneInfo("Asia/Kolkata")
        ).isoformat(),
        "summary": {
            "total_locations": len(locations),
            "available_locations": len(available),
            "classified_locations": len(classified),
            "unavailable_locations": len(unavailable),
            "low_traffic": low_count,
            "medium_traffic": medium_count,
            "high_traffic": high_count,
            "closed_roads": len(closed_roads),
            "live_hotspots": len(hotspots),
            "average_live_congestion":
                average_congestion
        },
        "locations": monitored,
        "hotspots": hotspots,
        "closed_roads": closed_roads,
        "source": "TomTom Live Traffic API",
        "warning": (
            "Traffic readings represent API-matched "
            "road segments at selected coordinates. "
            "Automatic location matches are provisional. "
            "Historical and live congestion scores "
            "have different definitions."
        )
    }


# Independent live hotspot test
if __name__ == "__main__":

    print(
        "===== LIVE TRAFFIC HOTSPOT MONITOR ====="
    )

    print("\nFetching live traffic conditions...")

    try:

        report = get_live_hotspots()

    except FileNotFoundError as error:

        print("Error:", error)

        raise SystemExit(1)

    print("\nTime:", report["timestamp"])

    print("\n===== LIVE TRAFFIC SUMMARY =====")

    for key, value in report["summary"].items():

        print(f"{key}: {value}")

    print("\n===== ROAD-WISE LIVE TRAFFIC =====")

    for location in report["locations"]:

        print("\nRoad:", location["road"])

        print("Dataset Area:", location["area"])

        if not location["available"]:

            print("Status: Unavailable")

            print("Reason:", location["reason"])

            continue

        print(
            "Matched Location:",
            location["matched_name"]
        )

        print(
            "Current Speed:",
            location["current_speed"],
            "km/h"
        )

        print(
            "Free Flow Speed:",
            location["free_flow_speed"],
            "km/h"
        )

        print(
            "Live Congestion:",
            location["live_congestion"]
        )

        print(
            "Live Traffic Category:",
            location["live_category"]
        )

        print(
            "Historical Congestion:",
            location["historical_congestion"]
        )

        print(
            "Historical Category:",
            location["historical_category"]
        )

        print(
            "API Confidence:",
            location["confidence"]
        )

        print(
            "Live Hotspot:",
            location["is_live_hotspot"]
        )

        print(
            "Map Color:",
            location["color"]
        )

        print(
            "Location Verified:",
            location["location_verified"]
        )

    print("\n===== DETECTED LIVE HOTSPOTS =====")

    if report["hotspots"]:

        for index, hotspot in enumerate(
            report["hotspots"],
            start=1
        ):

            print(
                f"{index}.",
                hotspot["road"],
                "| Congestion:",
                hotspot["live_congestion"],
                "| Speed:",
                hotspot["current_speed"],
                "km/h"
            )

    elif report["summary"]["classified_locations"]:

        print(
            "No high-congestion hotspots detected "
            "among the successfully classified locations."
        )

    else:

        print(
            "Insufficient live traffic data "
            "to determine hotspots."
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

    print("\nLive hotspot report saved to:")

    print(OUTPUT_FILE)

    print("\nNote:", report["warning"])

    print(
        "\n===== LIVE HOTSPOT MONITORING COMPLETED ====="
    )
