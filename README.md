# 🌦️ Weather Data Pipeline System

An end-to-end data engineering pipeline that fetches real-time weather data from the OpenWeatherMap API, processes it through a full ETL workflow, stores it in a SQLite database, and provides automated alerts and a live monitoring dashboard.

---

## 📁 Project Structure
```
weather_pipeline/
├── config/
│   └── config.py          # Central settings (cities, thresholds, intervals)
├── database/
│   └── schema.py          # Database setup and connection
├── src/
│   ├── api_client.py      # OpenWeatherMap API integration
│   ├── etl_pipeline.py    # Extract → Transform → Load workflow
│   ├── alerts.py          # Threshold checks and alert storage
│   ├── reporter.py        # Report generation
│   ├── scheduler.py       # Automated pipeline scheduling
│   └── monitor.py         # Live terminal dashboard
├── logs/                  # Pipeline logs
├── reports/               # Generated reports
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup Instructions

### 1. Clone the repository
```bash
git clone https://github.com/zzysyed/weather-pipeline.git
cd weather-pipeline
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Get your API key
- Sign up at [openweathermap.org](https://openweathermap.org/api)
- Go to API Keys and copy your key
- Set it as an environment variable:
```bash
# Windows
set OPENWEATHER_API_KEY=your_api_key_here

# Mac/Linux
export OPENWEATHER_API_KEY=your_api_key_here
```

### 4. Set up the database
```bash
python database/schema.py
```

---

## 🚀 Running the Project

### Run the full ETL pipeline once
```bash
python -m src.etl_pipeline
```

### View the weather report
```bash
python -m src.reporter
```

### Start the live monitoring dashboard
```bash
python -m src.monitor
```

### Start the automated scheduler
```bash
python -m src.scheduler
```

---

## 🗄️ Database Schema

### `cities`
| Column | Type | Description |
|---|---|---|
| city_id | INTEGER | Primary key |
| city_name | TEXT | Name of the city |
| country | TEXT | Country code |
| latitude | REAL | Latitude coordinate |
| longitude | REAL | Longitude coordinate |
| created_at | TIMESTAMP | Record creation time |

### `weather_data`
| Column | Type | Description |
|---|---|---|
| record_id | INTEGER | Primary key |
| city_id | INTEGER | Foreign key → cities |
| timestamp | TIMESTAMP | Time of data collection |
| temperature_c | REAL | Temperature in Celsius |
| humidity | INTEGER | Humidity percentage |
| pressure_hpa | REAL | Atmospheric pressure |
| wind_speed_mps | REAL | Wind speed in m/s |
| weather_condition | TEXT | Weather description |

### `alerts`
| Column | Type | Description |
|---|---|---|
| alert_id | INTEGER | Primary key |
| city_id | INTEGER | Foreign key → cities |
| alert_type | TEXT | Type of alert |
| message | TEXT | Alert description |
| triggered_at | TIMESTAMP | Time alert was triggered |

---

## 🚨 Alert Thresholds

| Alert Type | Condition |
|---|---|
| HIGH_TEMP | Temperature > 35°C |
| LOW_TEMP | Temperature < 10°C |
| HIGH_HUMIDITY | Humidity > 85% |
| HIGH_WIND | Wind speed > 15 m/s |

Thresholds can be customized in `config/config.py`.

---

## 🏙️ Cities Tracked

Mumbai, Delhi, Bangalore, Chennai, Kolkata, Hyderabad, Pune

Easily add or remove cities in `config/config.py`.

---

## 🔄 ETL Workflow
```
OpenWeatherMap API
       ↓
   EXTRACT (api_client.py)
       ↓
  TRANSFORM (etl_pipeline.py)
  - Validate fields
  - Round values
  - Skip incomplete records
       ↓
    LOAD (etl_pipeline.py)
  - Insert into SQLite
  - Get or create city
       ↓
   ALERTS (alerts.py)
  - Check thresholds
  - Save triggered alerts
       ↓
  REPORT / MONITOR
```

---

## 📊 Sample Output
```
=============================================
       🌤️  WEATHER DATA PIPELINE REPORT
=============================================
📅 Generated: 2026-03-24 22:47:29
📊 Total Records: 7
🏙️  Cities Tracked: 7

📍 CURRENT WEATHER SNAPSHOT:
  Mumbai       29.99°C  💧48%  💨3.09 m/s  smoke
  Chennai      27.77°C  💧76%  💨4.12 m/s  few clouds
  ...

🚨 RECENT ALERTS:
  [HIGH_HUMIDITY] Kolkata: Humidity 89% exceeds limit of 85%
  [HIGH_HUMIDITY] Hyderabad: Humidity 94% exceeds limit of 85%
=============================================
```

---

## 📦 Dependencies

- `requests` — API communication
- `pandas` — Data handling
- `sqlite3` — Database (built into Python)

---

## 👤 Author

Syeda Uzma Fathima 
[GitHub](https://github.com/zzysyed)