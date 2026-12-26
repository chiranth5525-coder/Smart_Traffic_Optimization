
import os
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

API_KEY = os.getenv("TOMTOM_API_KEY")


def get_live_traffic(latitude, longitude):

    if not API_KEY:
        return {"error": "API key not found"}

    url = (
        "https://api.tomtom.com/traffic/services/4/"
        "flowSegmentData/absolute/10/json"
    )

    params = {
        "key": API_KEY,
        "point": f"{latitude},{longitude}",
        "unit": "KMPH"
    }

    try:
        response = requests.get(
            url, params=params, timeout=30
        )

        if response.status_code != 200:
            return {
                "error": f"API error: {response.status_code}"
            }

        data = response.json()["flowSegmentData"]

        current_speed = data["currentSpeed"]
        free_flow_speed = data["freeFlowSpeed"]
        road_closed = data["roadClosure"]

        if free_flow_speed > 0:
            congestion = max(
                0, min(100, (
                    1 - current_speed / free_flow_speed
                ) * 100)
            )
        else:
            congestion = None

        if road_closed:
            category = "Closed"
        elif congestion is None:
            category = "Unavailable"
        elif congestion < 40:
            category = "Low"
        elif congestion < 70:
            category = "Medium"
        else:
            category = "High"

        return {
            "latitude": latitude,
            "longitude": longitude,
            "current_speed": current_speed,
            "free_flow_speed": free_flow_speed,
            "current_travel_time": data["currentTravelTime"],
            "free_flow_travel_time": data["freeFlowTravelTime"],
            "delay_seconds": (
                data["currentTravelTime"]
                - data["freeFlowTravelTime"]
            ),
            "congestion": (
                round(congestion, 2)
                if congestion is not None else None
            ),
            "traffic_category": category,
            "confidence": data["confidence"],
            "road_closed": road_closed,
            "source": "TomTom Live Traffic API"
        }

    except requests.exceptions.RequestException:
        return {"error": "Connection failed"}

    except (KeyError, ValueError):
        return {"error": "Traffic data unavailable"}
