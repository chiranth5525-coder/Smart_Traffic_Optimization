
import os
import math
import requests

from pathlib import Path
from dotenv import load_dotenv


load_dotenv(
    Path(__file__).parent / ".env"
)

API_KEY = os.getenv("TOMTOM_API_KEY")


# TomTom incident categories
INCIDENT_TYPES = {
    0: "Unknown",
    1: "Accident",
    2: "Fog",
    3: "Dangerous Conditions",
    4: "Rain",
    5: "Ice",
    6: "Traffic Jam",
    7: "Lane Closed",
    8: "Road Closed",
    9: "Roadworks",
    10: "Wind",
    11: "Flooding",
    14: "Broken Down Vehicle"
}


# Create search area around selected location
def create_bounding_box(
    latitude,
    longitude,
    radius_km=0.5
):

    lat_offset = radius_km / 111.32

    lon_offset = radius_km / (
        111.32 * math.cos(
            math.radians(latitude)
        )
    )

    min_lat = latitude - lat_offset
    max_lat = latitude + lat_offset

    min_lon = longitude - lon_offset
    max_lon = longitude + lon_offset

    return (
        f"{min_lon},{min_lat},"
        f"{max_lon},{max_lat}"
    )


# Fetch nearby traffic incidents
def get_traffic_incidents(
    latitude,
    longitude,
    radius_km=0.5
):

    if not API_KEY:

        return {
            "error": "TomTom API key not found",
            "roadwork_status": "Unknown"
        }

    bbox = create_bounding_box(
        latitude,
        longitude,
        radius_km
    )

    url = (
        "https://api.tomtom.com/"
        "traffic/services/5/incidentDetails"
    )

    params = {

        "key": API_KEY,

        "bbox": bbox,

        "fields": (
            "{incidents{type,geometry{type,coordinates},"
            "properties{id,iconCategory,magnitudeOfDelay,"
            "events{description,code,iconCategory},"
            "startTime,endTime,from,to,length,delay,"
            "roadNumbers}}}"
        ),

        "language": "en-GB",

        "timeValidityFilter": "present"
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
                    f"Incident API error: "
                    f"{response.status_code}"
                ),
                "roadwork_status": "Unknown"
            }

        data = response.json()

        raw_incidents = data["incidents"]

        incidents = []

        roadwork_count = 0
        accident_count = 0
        closure_count = 0
        traffic_jam_count = 0

        for incident in raw_incidents:

            properties = incident.get(
                "properties", {}
            )

            category = properties.get(
                "iconCategory", 0
            )

            incident_type = INCIDENT_TYPES.get(
                category, "Other"
            )

            events = properties.get(
                "events", []
            )

            categories = {category}

            for event in events:

                categories.add(
                    event.get("iconCategory")
                )

            descriptions = [

                event.get("description", "")

                for event in events

                if event.get("description")
            ]

            if 9 in categories:
                roadwork_count += 1

            if 1 in categories:
                accident_count += 1

            if 8 in categories:
                closure_count += 1

            if 6 in categories:
                traffic_jam_count += 1

            incidents.append({

                "id": properties.get("id"),

                "incident_type": incident_type,

                "category_code": category,

                "description": (
                    ", ".join(descriptions)
                    or incident_type
                ),

                "from": properties.get("from"),

                "to": properties.get("to"),

                "road_numbers": properties.get(
                    "roadNumbers", []
                ),

                "delay_seconds": properties.get(
                    "delay"
                ),

                "length_meters": properties.get(
                    "length"
                ),

                "start_time": properties.get(
                    "startTime"
                ),

                "end_time": properties.get(
                    "endTime"
                ),

                "geometry": incident.get(
                    "geometry"
                )
            })

        # Nearby roadworks are not necessarily
        # on the exact selected road
        if roadwork_count > 0:

            roadwork_status = "Reported nearby"

        else:

            roadwork_status = "None reported nearby"

        return {

            "latitude": latitude,

            "longitude": longitude,

            "search_radius_km": radius_km,

            "total_incidents": len(incidents),

            "roadwork_count": roadwork_count,

            "accident_count": accident_count,

            "road_closure_count": closure_count,

            "traffic_jam_count": traffic_jam_count,

            "roadwork_status": roadwork_status,

            "incidents": incidents,

            "source": "TomTom Traffic Incidents API"
        }

    except requests.exceptions.RequestException:

        return {
            "error": "Incident API connection failed",
            "roadwork_status": "Unknown"
        }

    except (KeyError, ValueError, TypeError):

        return {
            "error": "Invalid incident API response",
            "roadwork_status": "Unknown"
        }


# Independent test
if __name__ == "__main__":

    print(
        "===== TRAFFIC INCIDENT DETECTION ====="
    )

    location = "Silk Board Junction"

    latitude = 12.917279

    longitude = 77.622744

    print("\nLocation:", location)
    print("Latitude:", latitude)
    print("Longitude:", longitude)

    result = get_traffic_incidents(
        latitude,
        longitude
    )

    if "error" in result:

        print("\nError:", result["error"])

        print(
            "Roadwork Status:",
            result["roadwork_status"]
        )

    else:

        print("\n===== INCIDENT REPORT =====")

        print(
            "Search Radius:",
            result["search_radius_km"],
            "km"
        )

        print(
            "Total Incidents:",
            result["total_incidents"]
        )

        print(
            "Roadworks:",
            result["roadwork_count"]
        )

        print(
            "Accidents:",
            result["accident_count"]
        )

        print(
            "Road Closures:",
            result["road_closure_count"]
        )

        print(
            "Traffic Jams:",
            result["traffic_jam_count"]
        )

        print(
            "Roadwork Status:",
            result["roadwork_status"]
        )

        print(
            "Data Source:",
            result["source"]
        )

        if result["incidents"]:

            print("\n===== INCIDENT DETAILS =====")

            for i, incident in enumerate(
                result["incidents"], start=1
            ):

                print("\nIncident:", i)

                print(
                    "Type:",
                    incident["incident_type"]
                )

                print(
                    "Description:",
                    incident["description"]
                )

                print(
                    "From:",
                    incident["from"]
                )

                print(
                    "To:",
                    incident["to"]
                )

                print(
                    "Delay (seconds):",
                    incident["delay_seconds"]
                )

        else:

            print(
                "\nNo incidents reported "
                "in the selected search area."
            )

        print(
            "\n===== INCIDENT CHECK COMPLETED ====="
        )
