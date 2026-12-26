
import os
import requests
from pathlib import Path
from dotenv import load_dotenv

# Load API key
load_dotenv(Path(__file__).parent / ".env")

api_key = os.getenv("TOMTOM_API_KEY")

if not api_key:
    print("ERROR: API key not found.")
    exit()

# M.G. Road, Bengaluru
latitude = 12.9756
longitude = 77.6068

url = (
    "https://api.tomtom.com/traffic/services/4/"
    "flowSegmentData/absolute/10/json"
)

params = {
    "key": api_key,
    "point": f"{latitude},{longitude}",
    "unit": "KMPH"
}

try:
    response = requests.get(
        url, params=params, timeout=30
    )

    if response.status_code == 200:

        data = response.json()["flowSegmentData"]

        current_speed = data["currentSpeed"]
        free_flow_speed = data["freeFlowSpeed"]

        if free_flow_speed > 0:
            congestion = max(
                0, min(100, (
                    1 - current_speed / free_flow_speed
                ) * 100)
            )
        else:
            congestion = None

        if congestion is None:
            category = "Unavailable"
        elif congestion < 40:
            category = "Low"
        elif congestion < 70:
            category = "Medium"
        else:
            category = "High"

        print("===== LIVE TRAFFIC DATA =====")
        print("Location: Near M.G. Road, Bengaluru")
        print("Current Speed:", current_speed, "km/h")
        print("Free Flow Speed:", free_flow_speed, "km/h")
        print("Current Travel Time:",
              data["currentTravelTime"], "seconds")
        print("Free Flow Travel Time:",
              data["freeFlowTravelTime"], "seconds")
        print("Confidence:", data["confidence"])
        print("Road Closure:", data["roadClosure"])

        if congestion is not None:
            print("Congestion:", round(congestion, 2), "%")
        else:
            print("Congestion: Unavailable")

        print("Traffic Category:", category)
        print("Source: TomTom Live Traffic API")
        print("===== API TEST SUCCESSFUL =====")

    else:
        print("API Error:", response.status_code)

except requests.exceptions.RequestException:
    print("Connection failed. Check your internet.")

except (KeyError, ValueError):
    print("Unexpected API response.")
