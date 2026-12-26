
from street_search import search_street
from traffic_service import get_live_traffic

print("===== SMART TRAFFIC MONITORING =====")

street = input(
    "Enter Bengaluru street name: "
).strip()

if not street:
    print("Please enter a street name.")
    exit()

results = search_street(street)

if not results:
    print("No matching streets found.")
    exit()

print("\n===== SELECT YOUR ROAD =====")

for i, result in enumerate(results, start=1):

    address = result.get("address", {})

    print(f"{i}. {address.get('freeformAddress')}")

try:
    choice = int(input("\nEnter road number: "))

    if choice < 1 or choice > len(results):
        print("Invalid road selection.")
        exit()

except ValueError:
    print("Please enter a valid number.")
    exit()

selected = results[choice - 1]

address = selected["address"]["freeformAddress"]
latitude = selected["position"]["lat"]
longitude = selected["position"]["lon"]

print("\nFetching live traffic data...")

traffic = get_live_traffic(latitude, longitude)

if "error" in traffic:
    print("Error:", traffic["error"])
    exit()

print("\n===== LIVE TRAFFIC REPORT =====")

print("Selected Road:", address)
print("Latitude:", latitude)
print("Longitude:", longitude)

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
    print("Congestion:", traffic["congestion"], "%")
else:
    print("Congestion: Unavailable")

print("Traffic Category:",
      traffic["traffic_category"])

print("Confidence:", traffic["confidence"])

print("Road Status:",
      "Closed" if traffic["road_closed"] else "Open")

print("Data Source:", traffic["source"])

print("\n===== REPORT COMPLETED =====")
