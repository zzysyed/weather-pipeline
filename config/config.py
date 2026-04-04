# config/config.py
# Responsibility: Central place for all project settings

import os

# --- API Settings ---
API_KEY = os.environ.get("OPENWEATHER_API_KEY", "")
BASE_URL = "http://api.openweathermap.org/data/2.5/weather"

# --- Cities to Track ---
CITIES = [
    "Mumbai",
    "Delhi",
    "Bangalore",
    "Chennai",
    "Kolkata",
    "Hyderabad",
    "Pune"
]

# --- Alert Thresholds ---
THRESHOLDS = {
    "max_temperature_c": 35,
    "min_temperature_c": 10,
    "max_humidity": 85,
    "max_wind_speed_mps": 15
}

# --- Scheduler Settings ---
FETCH_INTERVAL_MINUTES = 60

# --- Paths ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(BASE_DIR, "logs")
REPORT_DIR = os.path.join(BASE_DIR, "reports")