
from street_search import search_street
from traffic_service import get_live_traffic
from weather_service import get_weather


def main():

    print("===== SMART TRAFFIC MONITORING SYSTEM =====")

    street = input(
        "Enter Bengaluru street name: "
    ).strip()

    if not street:
        print("Please enter a street name.")
        return

    # Search for matching roads
    results = search_street(street)

    if not results:
        print("No matching streets found.")
        return

    print("\n===== SELECT YOUR ROAD =====")

    for i, result in enumerate(results, start=1):
        address = result.get("address", {})
        print(f"{i}. {address.get('freeformAddress')}")

    try:
        choice = int(input("\nEnter road number: "))

        if choice < 1 or choice > len(results):
            print("Invalid road selection.")
            return

    except ValueError:
        print("Please enter a valid number.")
        return

    # Extract selected road details
    selected = results[choice - 1]

    address = selected["address"]["freeformAddress"]
    latitude = selected["position"]["lat"]
    longitude = selected["position"]["lon"]

    print("\nFetching traffic and weather data...")

    # Retrieve live information
    traffic = get_live_traffic(latitude, longitude)
    weather = get_weather(latitude, longitude)

    print("\n===== SELECTED LOCATION =====")
    print("Road:", address)
    print("Latitude:", latitude)
    print("Longitude:", longitude)

    # Display traffic information
    print("\n===== LIVE TRAFFIC REPORT =====")

    if "error" in traffic:
        print("Traffic Error:", traffic["error"])

    else:
        print("Current Speed:",
              traffic["current_speed"], "km/h")

        print("Free Flow Speed:",
              traffic["free_flow_speed"], "km/h")

        print("Current Travel Time:",
              traffic["current_travel_time"], "seconds")

        print("Free Flow Travel Time:",
              traffic["free_flow_travel_time"], "seconds")

        print("Traffic Delay:",
              traffic["delay_seconds"], "seconds")

        if traffic["congestion"] is not None:
            print("Congestion:",
                  traffic["congestion"], "%")
        else:
            print("Congestion: Unavailable")

        print("Traffic Category:",
              traffic["traffic_category"])

        print("Confidence:", traffic["confidence"])

        print("Road Status:",
              "Closed" if traffic["road_closed"] else "Open")

        print("Source:", traffic["source"])

    # Display weather information
    print("\n===== LIVE WEATHER REPORT =====")

    if "error" in weather:
        print("Weather Error:", weather["error"])

    else:
        print("Temperature:",
              weather["temperature"], "C")

        print("Feels Like:",
              weather["feels_like"], "C")

        print("Humidity:",
              weather["humidity"], "%")

        print("Rainfall:",
              weather["rainfall"], "mm")

        print("Precipitation:",
              weather["precipitation"], "mm")

        print("Wind Speed:",
              weather["wind_speed"], "km/h")

        print("Weather Condition:",
              weather["weather_condition"])

        print("Weather Time:", weather["time"])
        print("Source:", weather["source"])

    print("\n===== MONITORING REPORT COMPLETED =====")


if __name__ == "__main__":
    main()
