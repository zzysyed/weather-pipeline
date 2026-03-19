# src/api_client.py
# Responsibility: Handle all communication with the OpenWeatherMap API

import requests
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.config import API_KEY, BASE_URL


def fetch_weather(city):
    """Fetches current weather data for a single city.
    Returns a clean dictionary or None if the request fails."""

    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"
    }

    try:
        response = requests.get(BASE_URL, params=params, timeout=10)
        response.raise_for_status()
        return parse_response(city, response.json())

    except requests.exceptions.ConnectionError:
        print(f"❌ Connection error for {city}. Check your internet.")
    except requests.exceptions.Timeout:
        print(f"⏱️ Request timed out for {city}.")
    except requests.exceptions.HTTPError as e:
        print(f"⚠️ HTTP error for {city}: {e}")
    except Exception as e:
        print(f"❌ Unexpected error for {city}: {e}")

    return None


def parse_response(city, data):
    """Extracts only the fields we need from the raw API response."""
    return {
        "city": city,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "temperature_c": data["main"]["temp"],
        "humidity": data["main"]["humidity"],
        "pressure_hpa": data["main"]["pressure"],
        "wind_speed_mps": data["wind"]["speed"],
        "weather_condition": data["weather"][0]["description"]
    }


def fetch_all_cities(cities):
    """Fetches weather data for a list of cities.
    Returns a list of results, skipping any failed fetches."""
    results = []

    for city in cities:
        data = fetch_weather(city)
        if data:
            results.append(data)
            print(f"✅ Fetched: {city}")
        else:
            print(f"⚠️ Skipped: {city}")

    return results


if __name__ == "__main__":
    from config.config import CITIES
    results = fetch_all_cities(CITIES)
    print(f"\n📦 Total fetched: {len(results)} cities")