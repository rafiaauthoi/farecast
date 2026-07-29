"""
Scoring engine for FareCast.
Combines weather, traffic, and events data into a single rule-based
demand risk score from 0 to 100. This is v1, intentionally simple and
explainable. Weights can be tuned once real outcomes are observed.
"""

import os
import sys
from datetime import datetime

sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from collectors.weather import get_weather_data
from collectors.traffic import get_traffic_data
from collectors.events import get_events_data
from db import save_score

# All scoring weights live here. Adjust these numbers as you learn
# what actually correlates with higher cost or longer wait times.
WEIGHTS = {
    "snow_active": 30,
    "rain_active": 15,
    "cold_below_20f": 10,
    "traffic_moderate": 25,   # congestion ratio > 1.3
    "traffic_severe": 40,     # congestion ratio > 1.6, replaces moderate
    "home_game": 20,
    "friday_evening": 10,
}

SCORE_BANDS = [
    (25, "low"),
    (50, "moderate"),
    (75, "high"),
    (100, "very high"),
]


def band_for_score(score):
    for threshold, label in SCORE_BANDS:
        if score <= threshold:
            return label
    return "very high"


def compute_score(weather, traffic, events, window_label="morning"):
    """Combine all signals into a single score with a breakdown."""
    score = 0
    reasons = []

    home_condition = weather["home"]["condition"].lower()
    work_condition = weather["work"]["condition"].lower()

    if "snow" in home_condition or "snow" in work_condition:
        score += WEIGHTS["snow_active"]
        reasons.append("Active snow")
    elif "rain" in home_condition or "rain" in work_condition:
        score += WEIGHTS["rain_active"]
        reasons.append("Active rain")

    if weather["home"]["temp_f"] < 20 or weather["work"]["temp_f"] < 20:
        score += WEIGHTS["cold_below_20f"]
        reasons.append("Below 20F")

    ratio = traffic["congestion_ratio"]
    if ratio > 1.6:
        score += WEIGHTS["traffic_severe"]
        reasons.append(f"Severe traffic, {ratio}x baseline")
    elif ratio > 1.3:
        score += WEIGHTS["traffic_moderate"]
        reasons.append(f"Moderate traffic, {ratio}x baseline")

    for team, info in events.items():
        if info.get("home_game_today"):
            score += WEIGHTS["home_game"]
            reasons.append(f"{team} home game today")

    is_friday = datetime.now().weekday() == 4
    if is_friday and window_label == "evening":
        score += WEIGHTS["friday_evening"]
        reasons.append("Friday evening")

    score = min(score, 100)

    return {
        "score": score,
        "band": band_for_score(score),
        "reasons": reasons,
        "window": window_label,
    }


def get_risk_score(window_label="morning"):
    """Fetch all live data, compute today's risk score, and save it."""
    weather = get_weather_data()
    traffic = get_traffic_data()
    events = get_events_data()

    result = compute_score(weather, traffic, events, window_label)
    save_score(result, weather, traffic)

    return result


if __name__ == "__main__":
    window_arg = sys.argv[1] if len(sys.argv) > 1 else "morning"
    result = get_risk_score(window_arg)
    print("Score:", result["score"])
    print("Band:", result["band"])
    print("Reasons:", result["reasons"] if result["reasons"] else "None, conditions are normal")