# database/schema.py
# Responsibility: Define and create all database tables

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "weather_data.db")


def get_connection():
    """Returns a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us access columns by name
    return conn


def create_tables():
    """Creates all required tables if they don't already exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript('''
        CREATE TABLE IF NOT EXISTS cities (
            city_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            city_name   TEXT NOT NULL,
            country     TEXT,
            latitude    REAL,
            longitude   REAL,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS weather_data (
            record_id         INTEGER PRIMARY KEY AUTOINCREMENT,
            city_id           INTEGER NOT NULL,
            timestamp         TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            temperature_c     REAL,
            humidity          INTEGER,
            pressure_hpa      REAL,
            wind_speed_mps    REAL,
            weather_condition TEXT,
            FOREIGN KEY (city_id) REFERENCES cities(city_id)
        );

        CREATE TABLE IF NOT EXISTS alerts (
            alert_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            city_id     INTEGER NOT NULL,
            alert_type  TEXT NOT NULL,
            message     TEXT,
            triggered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (city_id) REFERENCES cities(city_id)
        );
    ''')

    conn.commit()
    conn.close()
    print("✅ Tables created successfully.")


if __name__ == "__main__":
    create_tables()