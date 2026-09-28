# FareCast

Automated rideshare demand risk predictor for a real daily commute between Kalamazoo and East Lansing, MI.

> **Project status:** Paused. FareCast ran as an automated pipeline for the duration of my internship commute. The scheduled collection is now disabled and the database is paused, so the live dashboard no longer loads data. The code in this repo is complete and can be restored.

(Unavailable) Live dashboard: https://rafiaauthoi.github.io/farecast/

## Why this exists

I don't have a car. Once every week, in the morning and evening I book a rideshare for my commute, and I got tired of guessing whether I was booking at a good time or a bad one. Rideshare companies restrict direct access to their pricing data, so instead of predicting price directly, FareCast predicts demand risk using signals that correlate with it: weather, traffic congestion, and local college game days.

## How it works

1. Three independent collectors pull live data on a schedule:
   - Weather conditions at both endpoints (OpenWeatherMap)
   - Drive time and congestion ratio against a baseline (OpenRouteService)
   - Home game detection for MSU and WMU football (ESPN public API)
2. A rule-based scoring engine combines these signals into a 0 to 100 demand risk score with a plain-language explanation of what drove the score.
3. GitHub Actions runs the whole pipeline automatically twice a day, once for the morning commute window and once for the evening window, with no manual triggering required.
4. Results are stored in a Supabase Postgres database.
5. A public dashboard (hosted via GitHub Pages) displays live score history, a trend chart, and current stats, pulling directly from the database.

## Stack

- Python (data collection and scoring)
- Supabase (Postgres database and public read API)
- GitHub Actions (scheduling and automation)
- HTML, Chart.js, and the Supabase JS client (dashboard)
- GitHub Pages (hosting)

## Project structure

```
farecast/
├── .github/workflows/ # Scheduled automation
├── src/
│ ├── collectors/ # weather.py, traffic.py, events.py
│ ├── scoring.py # Rule-based scoring engine
│ └── db.py # Supabase read/write
├── docs/ # Live dashboard (index.html)
├── config.py # Routes and commute windows
└── requirements.txt
```

## Status

v1 uses rule-based scoring with hand-set weights. As more historical data accumulates, the plan is to move toward a trained model that can validate and refine those weights against real outcomes.

## Notes

This project is built around one specific commute and dataset, not a general-purpose tool. The scoring logic, routes, and windows are hardcoded to my own use case in `config.py`.
