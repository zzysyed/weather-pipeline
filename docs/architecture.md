# 🏗️ System Architecture

## Overview
The Weather Data Pipeline is a modular ETL system that collects real-time weather 
data from the OpenWeatherMap API, processes it, stores it in a SQLite database, 
and provides automated alerts and live monitoring.

---

## 🔄 ETL Flow

OpenWeatherMap API
↓
api_client.py        → Fetches raw weather data for each city
↓
etl_pipeline.py      → Validates and transforms the data
↓
database/schema.py   → Loads clean data into SQLite
↓
alerts.py            → Checks thresholds, saves triggered alerts
↓
reporter.py          → Generates reports and summaries
↓
monitor.py           → Displays live terminal dashboard

---

## 📁 Module Responsibilities

| Module | Responsibility |
|---|---|
| `config/config.py` | Central settings — cities, thresholds, intervals |
| `database/schema.py` | Database connection and table creation |
| `src/api_client.py` | All communication with OpenWeatherMap API |
| `src/etl_pipeline.py` | Orchestrates Extract → Transform → Load |
| `src/alerts.py` | Threshold checks and alert storage |
| `src/reporter.py` | Report generation and file saving |
| `src/scheduler.py` | Automated pipeline scheduling |
| `src/monitor.py` | Live terminal monitoring dashboard |
| `tests/test_pipeline.py` | Unit tests for core functions |

---

## 🗄️ Database Design

### Entity Relationship

cities (1) ──────< weather_data (many)
cities (1) ──────< alerts (many)

### Normalization
- **cities** table stores city metadata once — no duplication
- **weather_data** references city via foreign key
- **alerts** references city via foreign key
- All tables are in 3rd Normal Form (3NF)

---

## 🚨 Alerts System

Alerts are triggered when any of these thresholds are breached:

| Condition | Threshold |
|---|---|
| Temperature too high | > 35°C |
| Temperature too low | < 10°C |
| Humidity too high | > 85% |
| Wind speed too high | > 15 m/s |

All thresholds are configurable in `config/config.py`.

---

## ⏰ Scheduling

The scheduler runs the full ETL pipeline on a fixed interval:
- Default: every 60 minutes
- Configurable via `FETCH_INTERVAL_MINUTES` in `config/config.py`
- Handles errors gracefully — retries after 1 minute on failure
- Can be stopped cleanly with Ctrl+C

---

## 🧪 Testing Strategy

- **Unit tests** cover core transformation and alert logic
- Tests are isolated — no API calls, no database writes
- 9 test cases across 2 test classes
- Run with: `python -m pytest tests/test_pipeline.py -v`

---

## 📸 Screenshots

### ETL Pipeline Running
![ETL Pipeline](Screenshot_etl_pipeline.png)

### Live Monitor Dashboard
![Monitor](Screenshot_monitor.png)

### Tests Passing
![Tests](Screenshot_test_pipeline.png)