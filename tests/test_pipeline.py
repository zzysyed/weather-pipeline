# tests/test_pipeline.py
# Responsibility: Unit tests for core pipeline functions

import sys
import os
import unittest

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.etl_pipeline import transform
from src.alerts import check_thresholds


class TestTransform(unittest.TestCase):

    def test_valid_record_passes(self):
        """A complete valid record should pass transformation."""
        data = [{
            "city": "Mumbai",
            "timestamp": "2026-03-24 10:00:00",
            "temperature_c": 29.5,
            "humidity": 70,
            "pressure_hpa": 1012.0,
            "wind_speed_mps": 3.5,
            "weather_condition": "clear sky"
        }]
        result = transform(data)
        self.assertEqual(len(result), 1)

    def test_missing_temperature_skipped(self):
        """A record missing temperature should be skipped."""
        data = [{
            "city": "Delhi",
            "timestamp": "2026-03-24 10:00:00",
            "temperature_c": None,
            "humidity": 60,
            "pressure_hpa": 1010.0,
            "wind_speed_mps": 2.0,
            "weather_condition": "haze"
        }]
        result = transform(data)
        self.assertEqual(len(result), 0)

    def test_missing_humidity_skipped(self):
        """A record missing humidity should be skipped."""
        data = [{
            "city": "Chennai",
            "timestamp": "2026-03-24 10:00:00",
            "temperature_c": 30.0,
            "humidity": None,
            "pressure_hpa": 1008.0,
            "wind_speed_mps": 4.0,
            "weather_condition": "sunny"
        }]
        result = transform(data)
        self.assertEqual(len(result), 0)

    def test_values_are_rounded(self):
        """Transformed values should be rounded to 2 decimal places."""
        data = [{
            "city": "Pune",
            "timestamp": "2026-03-24 10:00:00",
            "temperature_c": 27.8567,
            "humidity": 31,
            "pressure_hpa": 1011.1234,
            "wind_speed_mps": 2.1567,
            "weather_condition": "broken clouds"
        }]
        result = transform(data)
        self.assertEqual(result[0]["temperature_c"], 27.86)
        self.assertEqual(result[0]["wind_speed_mps"], 2.16)


class TestAlerts(unittest.TestCase):

    def test_high_temperature_alert(self):
        """Should trigger HIGH_TEMP alert when temp exceeds threshold."""
        record = {
            "temperature_c": 40.0,
            "humidity": 50,
            "wind_speed_mps": 5.0
        }
        alerts = check_thresholds(record, city_id=1)
        alert_types = [a["alert_type"] for a in alerts]
        self.assertIn("HIGH_TEMP", alert_types)

    def test_high_humidity_alert(self):
        """Should trigger HIGH_HUMIDITY alert when humidity exceeds threshold."""
        record = {
            "temperature_c": 25.0,
            "humidity": 90,
            "wind_speed_mps": 5.0
        }
        alerts = check_thresholds(record, city_id=1)
        alert_types = [a["alert_type"] for a in alerts]
        self.assertIn("HIGH_HUMIDITY", alert_types)

    def test_no_alerts_for_normal_data(self):
        """Should trigger no alerts for normal weather data."""
        record = {
            "temperature_c": 25.0,
            "humidity": 60,
            "wind_speed_mps": 5.0
        }
        alerts = check_thresholds(record, city_id=1)
        self.assertEqual(len(alerts), 0)

    def test_low_temperature_alert(self):
        """Should trigger LOW_TEMP alert when temp is below threshold."""
        record = {
            "temperature_c": 5.0,
            "humidity": 50,
            "wind_speed_mps": 3.0
        }
        alerts = check_thresholds(record, city_id=1)
        alert_types = [a["alert_type"] for a in alerts]
        self.assertIn("LOW_TEMP", alert_types)

    def test_multiple_alerts_triggered(self):
        """Should trigger multiple alerts when multiple thresholds breached."""
        record = {
            "temperature_c": 40.0,
            "humidity": 90,
            "wind_speed_mps": 20.0
        }
        alerts = check_thresholds(record, city_id=1)
        self.assertGreaterEqual(len(alerts), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)