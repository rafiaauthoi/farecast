"""
Database connector for FareCast.
Handles saving score results to Supabase.
"""

import os
from supabase import create_client

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")


def get_client():
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError(
            "SUPABASE_URL and SUPABASE_KEY must be set as environment "
            "variables or GitHub Actions secrets before running this script."
        )
    return create_client(SUPABASE_URL, SUPABASE_KEY)


def save_score(result, weather, traffic):
    """Insert a single score result into the farecast_scores table."""
    client = get_client()

    row = {
        "window_label": result["window"],
        "score": result["score"],
        "band": result["band"],
        "reasons": ", ".join(result["reasons"]) if result["reasons"] else None,
        "home_temp_f": weather["home"]["temp_f"],
        "work_temp_f": weather["work"]["temp_f"],
        "home_condition": weather["home"]["condition"],
        "work_condition": weather["work"]["condition"],
        "drive_minutes": traffic["duration_minutes"],
        "congestion_ratio": traffic["congestion_ratio"],
    }

    response = client.table("farecast_scores").insert(row).execute()
    return response