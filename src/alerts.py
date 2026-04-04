# src/alerts.py
# Responsibility: Check weather data against thresholds and trigger alerts

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from database.schema import get_connection
from config.config import THRESHOLDS


def check_thresholds(record, city_id):
    """Checks a single weather record against all thresholds.
    Returns a list of alert dictionaries."""
    alerts = []

    checks = [
        (
            record["temperature_c"] > THRESHOLDS["max_temperature_c"],
            "HIGH_TEMP",
            f"Temperature {record['temperature_c']}°C exceeds limit of {THRESHOLDS['max_temperature_c']}°C"
        ),
        (
            record["temperature_c"] < THRESHOLDS["min_temperature_c"],
            "LOW_TEMP",
            f"Temperature {record['temperature_c']}°C below limit of {THRESHOLDS['min_temperature_c']}°C"
        ),
        (
            record["humidity"] > THRESHOLDS["max_humidity"],
            "HIGH_HUMIDITY",
            f"Humidity {record['humidity']}% exceeds limit of {THRESHOLDS['max_humidity']}%"
        ),
        (
            record["wind_speed_mps"] > THRESHOLDS["max_wind_speed_mps"],
            "HIGH_WIND",
            f"Wind speed {record['wind_speed_mps']} m/s exceeds limit of {THRESHOLDS['max_wind_speed_mps']} m/s"
        ),
    ]

    for condition, alert_type, message in checks:
        if condition:
            alerts.append({
                "city_id": city_id,
                "alert_type": alert_type,
                "message": message
            })

    return alerts


def save_alerts(alerts):
    """Saves a list of alerts to the database."""
    if not alerts:
        return

    conn = get_connection()
    cursor = conn.cursor()

    for alert in alerts:
        cursor.execute('''
            INSERT INTO alerts (city_id, alert_type, message)
            VALUES (?, ?, ?)
        ''', (alert["city_id"], alert["alert_type"], alert["message"]))

    conn.commit()
    conn.close()
    print(f"🚨 {len(alerts)} alert(s) saved.")


def get_city_id(city_name):
    """Fetches city_id from the database by city name."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT city_id FROM cities WHERE city_name = ?", (city_name,))
    row = cursor.fetchone()
    conn.close()
    return row["city_id"] if row else None


def process_alerts(transformed_data):
    """Runs threshold checks for all records and saves any alerts."""
    print("🔍 Checking for alerts...")
    all_alerts = []

    for record in transformed_data:
        city_id = get_city_id(record["city"])
        if not city_id:
            continue

        alerts = check_thresholds(record, city_id)
        all_alerts.extend(alerts)

        for alert in alerts:
            print(f"🚨 {record['city']}: {alert['message']}")

    save_alerts(all_alerts)

    if not all_alerts:
        print("✅ No alerts triggered.")

    return all_alerts


def get_recent_alerts(limit=20):
    """Fetches the most recent alerts from the database."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT a.alert_type, a.message, a.triggered_at, c.city_name
        FROM alerts a
        JOIN cities c ON a.city_id = c.city_id
        ORDER BY a.triggered_at DESC
        LIMIT ?
    ''', (limit,))

    alerts = cursor.fetchall()
    conn.close()
    return alerts