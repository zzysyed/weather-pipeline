# src/reporter.py
# Responsibility: Generate weather reports and summaries

import sys
import os
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.schema import get_connection
from src.alerts import get_recent_alerts


def get_latest_weather():
    """Fetches the most recent weather record for each city."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT c.city_name, w.temperature_c, w.humidity, 
               w.wind_speed_mps, w.weather_condition, w.timestamp
        FROM weather_data w
        JOIN cities c ON w.city_id = c.city_id
        WHERE w.timestamp = (
            SELECT MAX(w2.timestamp) 
            FROM weather_data w2 
            WHERE w2.city_id = w.city_id
        )
        ORDER BY c.city_name
    ''')

    rows = cursor.fetchall()
    conn.close()
    return rows


def get_daily_summary():
    """Returns avg, max, min temperature per city for today."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT c.city_name,
               ROUND(AVG(w.temperature_c), 2) AS avg_temp,
               ROUND(MAX(w.temperature_c), 2) AS max_temp,
               ROUND(MIN(w.temperature_c), 2) AS min_temp,
               ROUND(AVG(w.humidity), 2)      AS avg_humidity
        FROM weather_data w
        JOIN cities c ON w.city_id = c.city_id
        WHERE DATE(w.timestamp) = DATE('now')
        GROUP BY c.city_name
        ORDER BY avg_temp DESC
    ''')

    rows = cursor.fetchall()
    conn.close()
    return rows


def get_total_records():
    """Returns total number of weather records in the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as total FROM weather_data")
    row = cursor.fetchone()
    conn.close()
    return row["total"]


def get_total_cities():
    """Returns total number of cities being tracked."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as total FROM cities")
    row = cursor.fetchone()
    conn.close()
    return row["total"]


def print_report():
    """Prints a formatted weather report to the terminal."""
    print("\n" + "=" * 45)
    print("       🌤️  WEATHER DATA PIPELINE REPORT")
    print("=" * 45)
    print(f"📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📊 Total Records: {get_total_records()}")
    print(f"🏙️  Cities Tracked: {get_total_cities()}")

    # Latest snapshot
    print("\n📍 CURRENT WEATHER SNAPSHOT:")
    print("-" * 45)
    latest = get_latest_weather()
    if latest:
        for row in latest:
            print(
                f"  {row['city_name']:<12} "
                f"{row['temperature_c']}°C  "
                f"💧{row['humidity']}%  "
                f"💨{row['wind_speed_mps']} m/s  "
                f"{row['weather_condition']}"
            )
    else:
        print("  No data available yet.")

    # Daily summary
    print("\n📊 TODAY'S SUMMARY (Avg / Max / Min Temp):")
    print("-" * 45)
    summary = get_daily_summary()
    if summary:
        for row in summary:
            print(
                f"  {row['city_name']:<12} "
                f"Avg: {row['avg_temp']}°C  "
                f"Max: {row['max_temp']}°C  "
                f"Min: {row['min_temp']}°C  "
                f"Humidity: {row['avg_humidity']}%"
            )
    else:
        print("  No data for today yet.")

    # Recent alerts
    print("\n🚨 RECENT ALERTS:")
    print("-" * 45)
    alerts = get_recent_alerts(limit=5)
    if alerts:
        for alert in alerts:
            print(f"  [{alert['alert_type']}] {alert['city_name']}: {alert['message']}")
    else:
        print("  ✅ No recent alerts.")

    print("=" * 45 + "\n")


def save_report_to_file():
    """Saves the report as a .txt file in the reports/ folder."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "reports",
        f"report_{timestamp}.txt"
    )

    # Redirect print output to file
    import io
    from contextlib import redirect_stdout

    buffer = io.StringIO()
    with redirect_stdout(buffer):
        print_report()

    with open(filename, "w", encoding="utf-8") as f:
        f.write(buffer.getvalue())

    print(f"📁 Report saved to: {filename}")


if __name__ == "__main__":
    print_report()
    save_report_to_file()