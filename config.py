"""
FareCast configuration.
All other scripts in this project import their route and window
settings from here. Update this file if your commute changes.
"""

# Home and work addresses, used directly with the Google Directions API
HOME_ADDRESS = "231 S Kendall Ave, Apt A, Kalamazoo, MI 49006"
WORK_ADDRESS = "1500 Abbott Road, East Lansing, MI"

# Commute windows, 24 hour format, used to know which hours to score
MORNING_WINDOW = {
    "label": "morning",
    "start": "06:00",
    "end": "06:20",
}

EVENING_WINDOW = {
    "label": "evening",
    "start": "16:40",
    "end": "17:00",
}

# Approximate coordinates, used for the weather API
# Home is Kalamazoo, MI. Work is East Lansing, MI near MSU.
HOME_COORDS = {"lat": 42.2901, "lon": -85.6264}
WORK_COORDS = {"lat": 42.7370, "lon": -84.4839}

# Local event sources relevant to this route
# Used later by the events collector to flag high demand days
LOCAL_EVENT_KEYWORDS = [
    "WMU football",
    "WMU basketball",
    "MSU football",
    "MSU basketball",
    "Kalamazoo concert",
    "East Lansing concert",
]