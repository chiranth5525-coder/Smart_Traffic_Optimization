
import requests


def get_weather_condition(code):

    if code == 0:
        return "Clear"
    elif code in [1, 2, 3]:
        return "Cloudy"
    elif code in [45, 48]:
        return "Fog"
    elif code in [51, 53, 55, 56, 57]:
        return "Drizzle"
    elif code in [61, 63, 65, 66, 67]:
        return "Rain"
    elif code in [71, 73, 75, 77, 85, 86]:
        return "Snow"
    elif code in [80, 81, 82]:
        return "Rain Showers"
    elif code in [95, 96, 99]:
        return "Thunderstorm"
    else:
        return "Unknown"


def get_weather(latitude, longitude):

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "precipitation,"
            "rain,"
            "weather_code,"
            "wind_speed_10m"
        ),
        "timezone": "Asia/Kolkata"
    }

    try:
        response = requests.get(
            url, params=params, timeout=30
        )

        if response.status_code != 200:
            return {
                "error": f"Weather API error: {response.status_code}"
            }

        data = response.json()["current"]

        return {
            "temperature": data["temperature_2m"],
            "humidity": data["relative_humidity_2m"],
            "feels_like": data["apparent_temperature"],
            "precipitation": data["precipitation"],
            "rainfall": data["rain"],
            "wind_speed": data["wind_speed_10m"],
            "weather_code": data["weather_code"],
            "weather_condition": get_weather_condition(
                data["weather_code"]
            ),
            "time": data["time"],
            "source": "Open-Meteo Weather API"
        }

    except requests.exceptions.RequestException:
        return {"error": "Weather connection failed"}

    except (KeyError, ValueError):
        return {"error": "Weather data unavailable"}


if __name__ == "__main__":

    # Whitefield Main Road, Bengaluru
    latitude = 13.000502
    longitude = 77.679613

    weather = get_weather(latitude, longitude)

    if "error" in weather:
        print("Error:", weather["error"])

    else:
        print("===== LIVE WEATHER REPORT =====")
        print("Location: Near Whitefield Main Road")
        print("Temperature:", weather["temperature"], "C")
        print("Feels Like:", weather["feels_like"], "C")
        print("Humidity:", weather["humidity"], "%")
        print("Rainfall:", weather["rainfall"], "mm")
        print("Precipitation:", weather["precipitation"], "mm")
        print("Wind Speed:", weather["wind_speed"], "km/h")
        print("Weather Condition:", weather["weather_condition"])
        print("Weather Code:", weather["weather_code"])
        print("Time:", weather["time"])
        print("Source:", weather["source"])
        print("===== WEATHER API TEST SUCCESSFUL =====")
