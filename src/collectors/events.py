"""
Events collector for FareCast.
Checks whether MSU or WMU football has a home game today, which is a
strong proxy for elevated rideshare demand near your route.
No API key required, this uses ESPN's public site API.
"""

import requests
from datetime import datetime

SCHEDULE_URL_TEMPLATE = (
    "https://site.api.espn.com/apis/site/v2/sports/football/"
    "college-football/teams/{team_id}/schedule"
)

# Confirmed ESPN team IDs
TRACKED_TEAMS = {
    "Michigan State Spartans": "127",
    "Western Michigan Broncos": "2711",
}


def has_home_game_today(team_id):
    """Check the team's schedule for a home game matching today's date."""
    url = SCHEDULE_URL_TEMPLATE.format(team_id=team_id)
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    data = response.json()

    today_str = datetime.now().strftime("%Y-%m-%d")

    for event in data.get("events", []):
        event_date = event.get("date", "")[:10]
        if event_date != today_str:
            continue

        for comp in event.get("competitions", []):
            for competitor in comp.get("competitors", []):
                if competitor.get("team", {}).get("id") == team_id:
                    if competitor.get("homeAway") == "home":
                        return True

    return False


def get_events_data():
    """Check all tracked teams for home games today."""
    results = {}

    for team_name, team_id in TRACKED_TEAMS.items():
        home_today = has_home_game_today(team_id)
        results[team_name] = {"home_game_today": home_today}

    return results


if __name__ == "__main__":
    result = get_events_data()
    for team, info in result.items():
        print(f"{team}: {info}")