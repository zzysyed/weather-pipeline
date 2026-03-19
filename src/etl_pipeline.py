# src/etl_pipeline.py
# Responsibility: Orchestrate the Extract, Transform, Load workflow

import sys
import os
from src.alerts import process_alerts

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.api_client import fetch_all_cities
from database.schema import get_connection
from config.config import CITIES, THRESHOLDS


# --- EXTRACT ---
def extract():
    """Extracts weather data from the API for all configured cities."""
    print("🔄 Extracting data...")
    return fetch_all_cities(CITIES)


# --- TRANSFORM ---
def transform(raw_data):
    """Cleans and validates the raw data before loading."""
    print("🔄 Transforming data...")
    transformed = []

    for record in raw_data:
        # Skip records with missing critical fields
        if None in (record.get("temperature_c"), record.get("humidity")):
            print(f"⚠️ Skipping incomplete record for {record.get('city')}")
            continue

        # Round values for consistency
        record["temperature_c"] = round(record["temperature_c"], 2)
        record["wind_speed_mps"] = round(record["wind_speed_mps"], 2)
        record["pressure_hpa"] = round(record["pressure_hpa"], 2)

        transformed.append(record)

    print(f"✅ {len(transformed)} records passed transformation.")
    return transformed


# --- LOAD ---
def load(transformed_data):
    """Loads transformed data into the database."""
    print("🔄 Loading data...")
    conn = get_connection()
    cursor = conn.cursor()
    loaded = 0

    for record in transformed_data:
        # Get or create city entry
        city_id = get_or_create_city(cursor, record["city"])

        cursor.execute('''
            INSERT INTO weather_data 
                (city_id, timestamp, temperature_c, humidity, 
                 pressure_hpa, wind_speed_mps, weather_condition)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            city_id,
            record["timestamp"],
            record["temperature_c"],
            record["humidity"],
            record["pressure_hpa"],
            record["wind_speed_mps"],
            record["weather_condition"]
        ))
        loaded += 1

    conn.commit()
    conn.close()
    print(f"✅ {loaded} records loaded into database.")
    return loaded


def get_or_create_city(cursor, city_name):
    """Returns city_id if exists, otherwise inserts and returns new id.
    This avoids duplicate city entries."""
    cursor.execute("SELECT city_id FROM cities WHERE city_name = ?", (city_name,))
    row = cursor.fetchone()

    if row:
        return row["city_id"]

    cursor.execute(
        "INSERT INTO cities (city_name) VALUES (?)", (city_name,)
    )
    return cursor.lastrowid


# --- FULL PIPELINE ---
def run_pipeline():

    """Runs the full ETL pipeline: Extract → Transform → Load → Alert."""

    print("\n🚀 Starting ETL Pipeline...")

    print("=" * 40)

    raw = extract()

    if not raw:

        print("❌ No data extracted. Aborting pipeline.")

        return

    cleaned = transform(raw)

    if not cleaned:

        print("❌ No data passed transformation. Aborting.")

        return

    loaded = load(cleaned)

    process_alerts(cleaned)

    print("=" * 40)

    print(f"✅ Pipeline complete. {loaded} records saved.\n")


if __name__ == "__main__":
    run_pipeline()