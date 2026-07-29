"""
Traffic collector for FareCast.
Pulls current drive time between home and work using the
OpenRouteService Directions API, and compares it against a stored
baseline to detect congestion.
"""

import os
import sys
import requests

# Allows this file to import config.py from the project root
sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))
from config import HOME_COORDS, WORK_COORDS

API_KEY = os.environ.get("ORS_API_KEY")
BASE_URL = "https://api.openrouteservice.org/v2/directions/driving-car"

# Baseline drive time in minutes with no traffic, used to calculate
# how much slower the current estimate is. Update this after your
# first few runs once you know your route's normal free-flow time.
BASELINE_MINUTES = 90


def fetch_drive_time(start_coords, end_coords):
    """Fetch estimated drive duration between two coordinate pairs."""
    if not API_KEY:
        raise ValueError(
            "ORS_API_KEY is not set. Add it as an environment "
            "variable or GitHub Actions secret before running this script."
        )

    headers = {
        "Authorization": API_KEY,
    }

    params = {
        "start": f"{start_coords['lon']},{start_coords['lat']}",
        "end": f"{end_coords['lon']},{end_coords['lat']}",
    }

    response = requests.get(BASE_URL, headers=headers, params=params, timeout=15)
    response.raise_for_status()
    data = response.json()

    duration_seconds = data["features"][0]["properties"]["segments"][0]["duration"]
    duration_minutes = round(duration_seconds / 60, 1)

    return duration_minutes


def get_traffic_data():
    """Fetch drive time from home to work and calculate congestion ratio."""
    duration_minutes = fetch_drive_time(HOME_COORDS, WORK_COORDS)
    congestion_ratio = round(duration_minutes / BASELINE_MINUTES, 2)

    return {
        "duration_minutes": duration_minutes,
        "baseline_minutes": BASELINE_MINUTES,
        "congestion_ratio": congestion_ratio,
    }


if __name__ == "__main__":
    result = get_traffic_data()
    print("Drive time:", result["duration_minutes"], "minutes")
    print("Baseline:", result["baseline_minutes"], "minutes")
    print("Congestion ratio:", result["congestion_ratio"])