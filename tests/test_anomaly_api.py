from datetime import datetime, timedelta
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from analytics.anomaly import calculate_upper_threshold
from api_client import request_api
from backend import main


class AnomalyApiTests(unittest.TestCase):
    def test_threshold_handles_empty_and_single_sample_baselines(self):
        self.assertEqual(calculate_upper_threshold([]), (0.0, 0.0, 0.0))
        self.assertEqual(calculate_upper_threshold([3.5]), (3.5, 0.0, 3.5))

    def test_empty_database_returns_empty_anomaly_results(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            database_path = Path(temp_dir) / "readings.db"
            connection = sqlite3.connect(database_path)
            try:
                connection.execute(
                    """
                    CREATE TABLE readings (
                        id INTEGER PRIMARY KEY,
                        timestamp TEXT NOT NULL,
                        entity TEXT NOT NULL,
                        metric TEXT NOT NULL,
                        value REAL NOT NULL
                    )
                    """
                )
                connection.commit()
            finally:
                connection.close()

            with patch.object(main, "DB_PATH", database_path):
                daily = request_api(
                    main.app, "GET", "/api/anomalies/daily"
                ).json()
                appliance = request_api(
                    main.app, "GET", "/api/anomalies/appliance"
                ).json()
                hourly = request_api(
                    main.app, "GET", "/api/anomalies/hourly"
                ).json()

        self.assertEqual(daily["anomaly_count"], 0)
        self.assertEqual(daily["threshold_kwh"], 0)
        self.assertEqual(appliance["anomalies"], [])
        self.assertEqual(hourly["anomalies"], [])
        self.assertIn("detection_method", hourly)

    def test_injected_high_usage_is_flagged_with_appliance_and_hour(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            database_path = Path(temp_dir) / "readings.db"
            connection = sqlite3.connect(database_path)
            try:
                connection.execute(
                    """
                    CREATE TABLE readings (
                        id INTEGER PRIMARY KEY,
                        timestamp TEXT NOT NULL,
                        entity TEXT NOT NULL,
                        metric TEXT NOT NULL,
                        value REAL NOT NULL
                    )
                    """
                )
                readings = []
                first_day = datetime(2026, 1, 1)
                for day in range(11):
                    power_w = 1000 if day == 10 else 500
                    for interval in range(4):
                        timestamp = first_day + timedelta(
                            days=day,
                            hours=7,
                            minutes=15 * interval,
                        )
                        readings.append(
                            (
                                timestamp.isoformat(sep=" "),
                                "Water Heater",
                                "power_w",
                                power_w,
                            )
                        )
                connection.executemany(
                    """
                    INSERT INTO readings (timestamp, entity, metric, value)
                    VALUES (?, ?, ?, ?)
                    """,
                    readings,
                )
                connection.commit()
            finally:
                connection.close()

            with patch.object(main, "DB_PATH", database_path):
                hourly = request_api(
                    main.app, "GET", "/api/anomalies/hourly"
                ).json()

        self.assertEqual(hourly["total_hourly_anomalies"], 1)
        anomaly = hourly["anomalies"][0]
        self.assertEqual(anomaly["appliance"], "Water Heater")
        self.assertEqual(anomaly["date"], "2026-01-11")
        self.assertEqual(anomaly["hour"], "07:00")
        self.assertGreater(anomaly["energy_kwh"], anomaly["threshold_kwh"])
        self.assertIn("mean + 2 sample standard deviations", hourly["detection_method"])

    def test_missing_database_is_reported_as_service_unavailable(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            missing_path = Path(temp_dir) / "missing.db"
            with patch.object(main, "DB_PATH", missing_path):
                response = request_api(main.app, "GET", "/api/summary")

        self.assertEqual(response.status_code, 503)

    def test_scenario_request_models_reject_values_outside_supported_ranges(self):
        ac_response = request_api(
            main.app,
            "POST",
            "/api/scenarios/ac-setpoint",
            json={"setpoint_c": 31},
        )
        heater_response = request_api(
            main.app,
            "POST",
            "/api/scenarios/water-heater-schedule",
            json={
                "morning_start_hour": -1,
                "morning_end_hour": 8,
                "evening_start_hour": 19,
                "evening_end_hour": 21,
            },
        )

        self.assertEqual(ac_response.status_code, 422)
        self.assertEqual(heater_response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
