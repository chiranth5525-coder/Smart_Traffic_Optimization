
import json
import time
import math
import os
import requests

from pathlib import Path
from urllib.parse import quote
from dotenv import load_dotenv

from analytics_service import (
    load_traffic_data,
    get_road_analytics
)

from street_search import (
    normalize,
    get_result_name,
    is_bengaluru
)


BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / "backend" / ".env")

API_KEY = os.getenv("TOMTOM_API_KEY")

LOCATION_FILE = (
    BASE_DIR / "data" / "hotspot_locations.json"
)


# Alternative names for dataset roads
ROAD_ALIASES = {

    "Sony World Junction": [
        "Sony World Signal",
        "Sony Signal",
        "Sony World Junction"
    ],

    "Anil Kumble Circle": [
        "Anil Kumble Junction",
        "Anil Kumble Circle"
    ],

    "CMH Road": [
        "Chinmaya Mission Hospital Road",
        "CMH Road"
    ],

    "100 Feet Road": [
        "100 Ft Road",
        "100 Feet Road"
    ],

    "Ballari Road": [
        "Bellary Road"
    ],

    "Jayanagar 4th Block": [
        "Jayanagar Fourth Block",
        "Jayanagar 4th Block"
    ],

    "ITPL Main Road": [
        "ITPL Road",
        "ITPL Main Rd"
    ],

    "Marathahalli Bridge": [
        "Marathahalli Flyover"
    ],

    "Yeshwanthpur Circle": [
        "Yeshwantpur Circle"
    ],

    "Tumkur Road": [
        "Tumakuru Road"
    ],

    "Silk Board Junction": [
        "Central Silk Board",
        "Silk Bord Circle",
        "Silk Board Circle"
    ]
}


# Alternative area names
AREA_ALIASES = {

    "M.G. Road": [
        "MG Road",
        "Mahatma Gandhi Road",
        "Shivaji Nagar",
        "Sivanchetti Gardens"
    ],

    "Yeshwanthpur": [
        "Yeshwantpur",
        "Yeswanthpur"
    ],

    "Jayanagar": [
        "Jaya Nagar"
    ]
}


# Locations with special geographic context
SEARCH_AREAS = {

    "Silk Board Junction": [
        "BTM Layout",
        "HSR Layout",
        "Madiwala"
    ],

    "South End Circle": [
        "Basavangudi",
        "Jayanagar"
    ],

    "Marathahalli Bridge": [
        "Marathahalli"
    ]
}


# Avoid unrelated businesses
BUSINESS_WORDS = {

    "hotel",
    "oyo",
    "rooms",
    "restaurant",
    "mobile",
    "shop",
    "store",
    "cafe",
    "lodge",
    "residency",
    "showroom"
}


# Retrieve unranked search candidates
def search_candidates(query):

    if not API_KEY:

        return []

    url = (
        "https://api.tomtom.com/search/2/search/"
        f"{quote(query, safe='')}.json"
    )

    params = {

        "key": API_KEY,

        "countrySet": "IN",

        "lat": 12.9716,

        "lon": 77.5946,

        "radius": 35000,

        "limit": 30,

        "language": "en-US"
    }

    try:

        response = requests.get(

            url,

            params=params,

            timeout=30
        )

        if response.status_code != 200:

            print(
                "Search API error:",
                response.status_code
            )

            return []

        results = response.json().get(
            "results", []
        )

        return [

            result

            for result in results

            if is_bengaluru(result)
        ]

    except (
        requests.exceptions.RequestException,
        ValueError
    ):

        print("Location search failed.")

        return []


# Calculate distance between two coordinates
def distance_between_points(
    lat1, lon1, lat2, lon2
):

    earth_radius = 6371000

    lat1 = math.radians(lat1)
    lat2 = math.radians(lat2)

    delta_lat = lat2 - lat1

    delta_lon = math.radians(
        lon2 - lon1
    )

    a = (

        math.sin(delta_lat / 2) ** 2

        + math.cos(lat1)

        * math.cos(lat2)

        * math.sin(delta_lon / 2) ** 2
    )

    a = min(1, max(0, a))

    return (

        2 * earth_radius

        * math.asin(math.sqrt(a))
    )


# Score candidate using name and area
def score_candidate(area, road, result):

    address = result.get("address", {})

    name = normalize(
        get_result_name(result)
    )

    street = normalize(
        address.get("streetName", "")
    )

    full_address = normalize(
        address.get("freeformAddress", "")
    )

    if set(name.split()) & BUSINESS_WORDS:

        return 0

    accepted_names = [

        normalize(value)

        for value in (
            [road] + ROAD_ALIASES.get(road, [])
        )
    ]

    score = 0

    # Exact road or junction name
    if name in accepted_names:

        score = 100

    # Exact street name in address
    elif street in accepted_names:

        score = 85

    # Complete road name within result name
    elif any(

        f" {alias} " in f" {name} "

        for alias in accepted_names
    ):

        score = 70

    else:

        return 0

    area_names = (

        [area]

        + AREA_ALIASES.get(area, [])

        + SEARCH_AREAS.get(road, [])
    )

    area_matched = any(

        f" {normalize(value)} "
        in f" {full_address} "

        for value in area_names
    )

    if area_matched:

        score += 30

    result_type = result.get("type", "")

    if result_type in [
        "Street", "Cross Street"
    ]:

        score += 10

    return score


# Remove duplicate candidate coordinates
def remove_duplicates(results):

    unique = []

    seen = set()

    for result in results:

        position = result.get(
            "position", {}
        )

        latitude = position.get("lat")

        longitude = position.get("lon")

        if latitude is None or longitude is None:

            continue

        identity = (

            normalize(
                get_result_name(result)
            ),

            round(latitude, 5),

            round(longitude, 5)
        )

        if identity not in seen:

            seen.add(identity)

            unique.append(result)

    return unique


# Find a representative monitoring location
def find_road_location(area, road):

    search_area = SEARCH_AREAS.get(
        road, [area]
    )[0]

    queries = [

        f"{road} {search_area}",

        road
    ]

    aliases = ROAD_ALIASES.get(road, [])

    if aliases:

        queries.append(

            f"{aliases[0]} {search_area}"
        )

    all_results = []

    for query in dict.fromkeys(queries):

        print("  Query:", query)

        all_results.extend(
            search_candidates(query)
        )

        time.sleep(0.3)

    candidates = remove_duplicates(
        all_results
    )

    ranked = []

    for candidate in candidates:

        score = score_candidate(

            area,

            road,

            candidate
        )

        if score >= 85:

            ranked.append(
                (score, candidate)
            )

    ranked.sort(

        key=lambda item: item[0],

        reverse=True
    )

    if not ranked:

        return {

            "available": False,

            "reason":
                "No suitable road-name candidate."
        }

    best_score, best = ranked[0]

    latitude = best["position"]["lat"]

    longitude = best["position"]["lon"]

    # Check similarly ranked candidates
    ambiguous = []

    for score, candidate in ranked[1:]:

        if best_score - score > 15:

            continue

        distance = distance_between_points(

            latitude,

            longitude,

            candidate["position"]["lat"],

            candidate["position"]["lon"]
        )

        # Nearby points may represent the same
        # junction or road sampling area.
        if distance > 500:

            ambiguous.append(
                (score, candidate)
            )

    if ambiguous:

        return {

            "available": False,

            "reason":
                "Multiple geographically separated candidates.",

            "candidates": [

                {

                    "name": get_result_name(candidate),

                    "address": candidate.get(
                        "address", {}
                    ).get("freeformAddress", ""),

                    "latitude":
                        candidate["position"]["lat"],

                    "longitude":
                        candidate["position"]["lon"],

                    "match_score": score
                }

                for score, candidate in (
                    [ranked[0]] + ambiguous
                )
            ]
        }

    address = best.get("address", {})

    full_address = address.get(
        "freeformAddress", ""
    )

    area_names = (

        [area]

        + AREA_ALIASES.get(area, [])
    )

    area_matched = any(

        f" {normalize(value)} "
        in f" {normalize(full_address)} "

        for value in area_names
    )

    return {

        "available": True,

        "matched_name":
            get_result_name(best),

        "address": full_address,

        "latitude": latitude,

        "longitude": longitude,

        "area_matched": area_matched,

        "match_score": best_score,

        "match_type":
            "Provisional representative sampling point",

        "verified": False
    }


# Generate mapping for all dataset roads
def generate_hotspot_locations():

    df = load_traffic_data()

    roads = get_road_analytics(df)

    locations = []

    for index, road in enumerate(
        roads, start=1
    ):

        area = road["area_name"]

        road_name = road[
            "road_intersection_name"
        ]

        print(
            f"\n[{index}/{len(roads)}] "
            f"Searching: {road_name}"
        )

        location = find_road_location(

            area,

            road_name
        )

        record = {

            "area": area,

            "road": road_name,

            "historical_congestion":
                road["average_congestion"],

            "historical_category":
                road["traffic_category"],

            "historical_hotspot":
                road["is_hotspot"],

            **location
        }

        locations.append(record)

        if location["available"]:

            print(
                "Matched:",
                location["matched_name"]
            )

            print(
                "Address:",
                location["address"]
            )

            print(
                "Latitude:",
                location["latitude"]
            )

            print(
                "Longitude:",
                location["longitude"]
            )

            print(
                "Match Score:",
                location["match_score"]
            )

            print(
                "Dataset Area Matched:",
                location["area_matched"]
            )

        else:

            print(
                "Unavailable:",
                location["reason"]
            )

            for candidate in location.get(
                "candidates", []
            ):

                print(
                    "  Candidate:",
                    candidate["name"],
                    "|",
                    candidate["address"]
                )

    with open(

        LOCATION_FILE,

        "w",

        encoding="utf-8"

    ) as file:

        json.dump(

            locations,

            file,

            indent=4,

            allow_nan=False
        )

    return locations


# Load saved location mapping
def load_hotspot_locations():

    if not LOCATION_FILE.exists():

        raise FileNotFoundError(
            "Run hotspot_locations.py first."
        )

    with open(

        LOCATION_FILE,

        "r",

        encoding="utf-8"

    ) as file:

        return json.load(file)


# Independent test
if __name__ == "__main__":

    print(
        "===== IMPROVED HOTSPOT LOCATION MAPPING ====="
    )

    if not API_KEY:

        print("TomTom API key not found.")

        raise SystemExit(1)

    locations = generate_hotspot_locations()

    available = [

        location

        for location in locations

        if location["available"]
    ]

    unavailable = [

        location

        for location in locations

        if not location["available"]
    ]

    coverage = round(

        len(available) / len(locations) * 100,

        2

    ) if locations else 0

    print("\n===== LOCATION MAPPING SUMMARY =====")

    print("Total Roads:", len(locations))

    print("Automatically Matched:", len(available))

    print("Unresolved Locations:", len(unavailable))

    print("Mapping Coverage:", coverage, "%")

    print("\n===== UNRESOLVED ROADS =====")

    for location in unavailable:

        print(

            location["road"],

            "|",

            location["reason"]
        )

    print("\nLocation mapping saved to:")

    print(LOCATION_FILE)

    print(
        "\nNote: All automatic coordinates "
        "require geographic verification."
    )

    print(
        "\n===== IMPROVED LOCATION MAPPING COMPLETED ====="
    )
