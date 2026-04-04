# 📡 API Documentation

## OpenWeatherMap API

**Base URL:** `http://api.openweathermap.org/data/2.5/weather`

---

## Endpoint Used

### GET /weather

Fetches current weather data for a single city.

**Full URL:**

GET http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric

**Parameters:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| q | string | Yes | City name (e.g. "Mumbai") |
| appid | string | Yes | Your OpenWeatherMap API key |
| units | string | Yes | Unit format — we use `metric` for Celsius |

**Example Request:**

GET http://api.openweathermap.org/data/2.5/weather?q=Mumbai&appid=YOUR_KEY&units=metric

**Example Response:**
```json
{
  "main": {
    "temp": 29.99,
    "humidity": 48,
    "pressure": 1012
  },
  "wind": {
    "speed": 3.09
  },
  "weather": [
    {
      "description": "smoke"
    }
  ]
}
```

**Fields We Extract:**

| Field | Description |
|---|---|
| main.temp | Temperature in Celsius |
| main.humidity | Humidity percentage |
| main.pressure | Atmospheric pressure in hPa |
| wind.speed | Wind speed in m/s |
| weather[0].description | Weather condition description |

**Error Handling:**

| Error | Cause | How We Handle It |
|---|---|---|
| 401 Unauthorized | Invalid API key | Prints error, skips city |
| Timeout | Slow connection | 10 second timeout, skips city |
| Connection Error | No internet | Prints error, skips city |

---

## How We Call the API

In `src/api_client.py`:
```python
def fetch_weather(city):
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"
    }
    response = requests.get(BASE_URL, params=params, timeout=10)
    response.raise_for_status()
    return parse_response(city, response.json())
```

**Rate Limits:**
- Free tier allows 60 calls/minute and 1,000,000 calls/month
- Our scheduler runs every 60 minutes for 7 cities = 7 calls per run
- Well within free tier limits

