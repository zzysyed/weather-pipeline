# src/monitor.py
# Responsibility: Display a real-time monitoring dashboard in the terminal

import sys
import os
import time
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.schema import get_connection
from src.reporter import get_latest_weather, get_daily_summary, get_total_records, get_total_cities
from src.alerts import get_recent_alerts
from config.config import FETCH_INTERVAL_MINUTES


def get_pipeline_health():
    """Checks if data is being collected regularly."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT MAX(timestamp) as last_run
        FROM weather_data
    ''')
    row = cursor.fetchone()
    conn.close()

    if not row or not row["last_run"]:
        return "⚠️  NO DATA YET", row["last_run"] if row else None

    last_run = datetime.strptime(row["last_run"], "%Y-%m-%d %H:%M:%S")
    minutes_ago = (datetime.now() - last_run).seconds // 60

    if minutes_ago <= FETCH_INTERVAL_MINUTES + 5:
        status = "✅ HEALTHY"
    elif minutes_ago <= 60:
        status = "⚠️  DELAYED"
    else:
        status = "❌ STALE"

    return status, row["last_run"]


def get_alert_counts():
    """Returns count of each alert type from the database."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT alert_type, COUNT(*) as count
        FROM alerts
        GROUP BY alert_type
        ORDER BY count DESC
    ''')
    rows = cursor.fetchall()
    conn.close()
    return rows


def clear_screen():
    """Clears the terminal screen."""
    os.system("cls" if os.name == "nt" else "clear")


def display_dashboard():
    """Renders the full monitoring dashboard."""
    clear_screen()

    status, last_run = get_pipeline_health()

    print("=" * 55)
    print("       🌦️  WEATHER PIPELINE MONITOR")
    print("=" * 55)
    print(f"  🕐 Dashboard Time : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  📡 Pipeline Status: {status}")
    print(f"  ⏰ Last Data Run  : {last_run or 'Never'}")
    print(f"  📊 Total Records  : {get_total_records()}")
    print(f"  🏙️  Cities Tracked : {get_total_cities()}")

    # Current weather
    print("\n  📍 LIVE WEATHER SNAPSHOT:")
    print("  " + "-" * 51)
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
        print("  No data available.")

    # Daily summary
    print("\n  📊 TODAY'S SUMMARY:")
    print("  " + "-" * 51)
    summary = get_daily_summary()
    if summary:
        for row in summary:
            print(
                f"  {row['city_name']:<12} "
                f"Avg: {row['avg_temp']}°C  "
                f"Max: {row['max_temp']}°C  "
                f"Min: {row['min_temp']}°C"
            )
    else:
        print("  No summary data yet.")

    # Alert counts
    print("\n  🚨 ALERT SUMMARY:")
    print("  " + "-" * 51)
    alert_counts = get_alert_counts()
    if alert_counts:
        for row in alert_counts:
            print(f"  {row['alert_type']:<20} {row['count']} triggered")
    else:
        print("  ✅ No alerts triggered yet.")

    # Recent alerts
    print("\n  🔔 RECENT ALERTS:")
    print("  " + "-" * 51)
    recent = get_recent_alerts(limit=5)
    if recent:
        for alert in recent:
            print(f"  [{alert['alert_type']}] {alert['city_name']}: {alert['message']}")
    else:
        print("  ✅ All clear!")

    print("\n" + "=" * 55)
    print("  Press Ctrl+C to exit | Auto-refreshes every 60s")
    print("=" * 55)


def run_monitor():
    """Runs the dashboard and refreshes every 60 seconds."""
    print("🚀 Starting monitor... Press Ctrl+C to stop.")
    time.sleep(1)

    while True:
        try:
            display_dashboard()
            time.sleep(60)
        except KeyboardInterrupt:
            print("\n\n🛑 Monitor stopped.")
            break
        except Exception as e:
            print(f"\n❌ Dashboard error: {e}")
            time.sleep(10)


if __name__ == "__main__":
    run_monitor()