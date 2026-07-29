"""
Weather collector for FareCast.
Pulls current conditions for home and work locations using the
OpenWeatherMap API. Run standalone to test, or import get_weather_data()
from other scripts.
"""

import os
import sys
import requests

# Allows this file to import config.py from the project root
sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))
from config import HOME_COORDS, WORK_COORDS

API_KEY = os.environ.get("OPENWEATHER_API_KEY")
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


def fetch_weather(lat, lon):
    """Fetch current weather for a single lat/lon pair."""
    if not API_KEY:
        raise ValueError(
            "OPENWEATHER_API_KEY is not set. Add it as an environment "
            "variable or GitHub Actions secret before running this script."
        )

    params = {
        "lat": lat,
        "lon": lon,
        "appid": API_KEY,
        "units": "imperial",
    }

    response = requests.get(BASE_URL, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    weather_main = data.get("weather", [{}])[0].get("main", "Unknown")
    temp = data.get("main", {}).get("temp")
    snow_1h = data.get("snow", {}).get("1h", 0)
    rain_1h = data.get("rain", {}).get("1h", 0)

    return {
        "condition": weather_main,
        "temp_f": temp,
        "snow_1h_mm": snow_1h,
        "rain_1h_mm": rain_1h,
    }


def get_weather_data():
    """Fetch weather for both home and work locations."""
    home_weather = fetch_weather(HOME_COORDS["lat"], HOME_COORDS["lon"])
    work_weather = fetch_weather(WORK_COORDS["lat"], WORK_COORDS["lon"])

    return {
        "home": home_weather,
        "work": work_weather,
    }


if __name__ == "__main__":
    result = get_weather_data()
    print("Home weather:", result["home"])
    print("Work weather:", result["work"])