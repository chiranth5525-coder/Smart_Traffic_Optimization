
import json
import math

from pathlib import Path
from datetime import datetime, timezone

from hotspot_locations import (
    load_hotspot_locations
)


BASE_DIR = Path(__file__).resolve().parents[1]

REGISTRY_FILE = (
    BASE_DIR / "data" / "hotspot_registry.json"
)


# Reject known incorrect business matches
BUSINESS_WORDS = {
    "hotel",
    "oyo",
    "rooms",
    "stays",
    "silverkey",
    "restaurant",
    "shop",
    "store",
    "lodge",
    "residency",
    "showroom"
}


# Previously observed TomTom search coordinates.
# These are provisional, not geographically verified.
KNOWN_CANDIDATES = {

    "Trinity Circle": {
        "matched_name": "Trinity Circle",
        "latitude": 12.972622,
        "longitude": 77.619612
    },

    "South End Circle": {
        "matched_name": "South End Circle",
        "latitude": 12.936635,
        "longitude": 77.579942
    },

    "Yeshwanthpur Circle": {
        "matched_name": "Yeshwanthpur Circle",
        "latitude": 13.018514,
        "longitude": 77.557761
    },

    "Ballari Road": {
        "matched_name": "Hebbal Circle",
        "latitude": 13.042884,
        "longitude": 77.590471
    },

    "Hebbal Flyover": {
        "matched_name": "Hebbal Flyover",
        "latitude": 13.000000,
        "longitude": 77.000000
    },

    "Silk Board Junction": {
        "matched_name": "Silk Bord Circle",
        "latitude": 12.917279,
        "longitude": 77.622744
    }
}

# Remove any placeholder coordinates.
# Hebbal Flyover must be reviewed separately.
KNOWN_CANDIDATES.pop("Hebbal Flyover", None)


# Basic coordinate validation
def valid_coordinates(latitude, longitude):

    try:

        latitude = float(latitude)
        longitude = float(longitude)

        if not math.isfinite(latitude):
            return False

        if not math.isfinite(longitude):
            return False

        return (
            12.65 <= latitude <= 13.30
            and
            77.25 <= longitude <= 77.95
        )

    except (TypeError, ValueError):

        return False


# Detect unsuitable business names
def is_business(name):

    words = set(
        str(name).lower().split()
    )

    return bool(
        words & BUSINESS_WORDS
    )


# Generate a clean registry
def create_registry():

    locations = load_hotspot_locations()

    registry = []

    for location in locations:

        road = location["road"]

        record = {
            "area": location["area"],
            "road": road,
            "historical_congestion":
                location["historical_congestion"],
            "historical_category":
                location["historical_category"],
            "historical_hotspot":
                location["historical_hotspot"],
            "available": False,
            "verified": False,
            "review_status": "Pending",
            "latitude": None,
            "longitude": None
        }

        # Reuse suitable existing API matches
        if location.get("available"):

            name = location.get(
                "matched_name", ""
            )

            latitude = location.get(
                "latitude"
            )

            longitude = location.get(
                "longitude"
            )

            if is_business(name):

                record["reason"] = (
                    "Rejected business location."
                )

            elif road == "Jayanagar 4th Block":

                record["reason"] = (
                    "Specific road sampling point required."
                )

            elif valid_coordinates(
                latitude, longitude
            ):

                record.update({
                    "available": True,
                    "matched_name": name,
                    "address": location.get(
                        "address", ""
                    ),
                    "latitude": latitude,
                    "longitude": longitude,
                    "area_matched": location.get(
                        "area_matched", False
                    ),
                    "coordinate_source":
                        "TomTom Search API",
                    "review_status":
                        "Provisional"
                })

        # Recover previously observed candidates
        if not record["available"]:

            candidate = KNOWN_CANDIDATES.get(
                road
            )

            if candidate and valid_coordinates(
                candidate["latitude"],
                candidate["longitude"]
            ):

                record.update({
                    **candidate,
                    "available": True,
                    "address":
                        "Representative point, Bengaluru",
                    "area_matched": False,
                    "coordinate_source":
                        "Previously observed TomTom result",
                    "review_status":
                        "Provisional"
                })

                record.pop("reason", None)

        if not record["available"]:

            record.setdefault(
                "reason",
                location.get(
                    "reason",
                    "Location review required."
                )
            )

            record["candidates"] = location.get(
                "candidates", []
            )

        registry.append(record)

    return registry


# Save registry to disk
def save_registry(registry):

    report = {

        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "description": (
            "Representative monitoring points "
            "for historical Bengaluru roads."
        ),

        "locations": registry
    }

    with open(
        REGISTRY_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
            allow_nan=False
        )


# Load saved registry
def load_registry():

    with open(
        REGISTRY_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)["locations"]


# Independent terminal test
if __name__ == "__main__":

    print(
        "===== HOTSPOT COORDINATE REGISTRY ====="
    )

    # Protect existing reviewed registry
    if REGISTRY_FILE.exists():

        print(
            "Existing registry loaded."
        )

        registry = load_registry()

    else:

        registry = create_registry()

        save_registry(registry)

    for index, location in enumerate(
        registry, start=1
    ):

        print(
            f'\n{index}. {location["road"]}'
        )

        print("Area:", location["area"])

        print(
            "Review Status:",
            location["review_status"]
        )

        if location["available"]:

            print(
                "Matched Location:",
                location["matched_name"]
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
                "Verified:",
                location["verified"]
            )

        else:

            print(
                "Reason:",
                location["reason"]
            )

            for candidate in location.get(
                "candidates", []
            ):

                print(
                    "Candidate:",
                    candidate["name"],
                    "|",
                    candidate["latitude"],
                    "|",
                    candidate["longitude"]
                )

    available = sum(
        location["available"]
        for location in registry
    )

    verified = sum(
        location["available"]
        and location["verified"]
        for location in registry
    )

    print("\n===== REGISTRY SUMMARY =====")

    print("Total Roads:", len(registry))

    print("Available Coordinates:", available)

    print("Verified Coordinates:", verified)

    print(
        "Pending Coordinates:",
        len(registry) - available
    )

    print("\nRegistry saved to:")

    print(REGISTRY_FILE)

    print(
        "\n===== HOTSPOT REGISTRY COMPLETED ====="
    )
