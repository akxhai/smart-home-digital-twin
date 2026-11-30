import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from api_client import request_api
from backend import main, sensor_store
from backend.mqtt_ingest import ingest_mqtt_message, run_mqtt_ingestion


class SensorIngestTests(unittest.TestCase):
    def test_mqtt_readings_are_separate_from_baseline_and_available_via_api(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            baseline_path = root / "digital_twin.db"
            sensor_path = root / "sensor_readings.db"
            connection = sqlite3.connect(baseline_path)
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
                connection.execute(
                    """
                    INSERT INTO readings (timestamp, entity, metric, value)
                    VALUES ('2026-01-01 00:00:00', 'Air Conditioner', 'power_w', 1500)
                    """
                )
                connection.commit()
            finally:
                connection.close()
            baseline_before = baseline_path.read_bytes()

            payload = {
                "device_id": "plug-01",
                "entity": "Air Conditioner",
                "metric": "power_w",
                "value": 1532.5,
                "unit": "W",
                "timestamp": "2026-03-16T08:30:00+05:30",
            }
            topic = "smart-home/plug-01/readings"

            with patch.object(sensor_store, "SENSOR_DATABASE_PATH", sensor_path):
                self.assertTrue(
                    ingest_mqtt_message(topic, json.dumps(payload).encode())
                )
                response = request_api(
                    main.app,
                    "GET",
                    "/api/sensors/readings",
                    params={"limit": 5},
                )
            baseline_after = baseline_path.read_bytes()

        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result["source"], "live_sensors")
        self.assertEqual(result["measurement_type"], "actual sensor readings")
        self.assertEqual(result["total_readings"], 1)
        self.assertEqual(len(result["readings"]), 1)
        self.assertEqual(result["readings"][0]["device_id"], "plug-01")
        self.assertEqual(result["readings"][0]["source_topic"], topic)
        self.assertEqual(
            result["readings"][0]["timestamp"],
            "2026-03-16T03:00:00+00:00",
        )
        self.assertEqual(baseline_after, baseline_before)

    def test_duplicate_and_timezone_free_readings_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            sensor_path = Path(temp_dir) / "sensor_readings.db"
            topic = "smart-home/plug-01/readings"
            valid_payload = {
                "device_id": "plug-01",
                "entity": "Air Conditioner",
                "metric": "power_w",
                "value": 1532.5,
                "unit": "W",
                "timestamp": "2026-03-16T08:30:00Z",
            }
            invalid_payload = {**valid_payload, "timestamp": "2026-03-16T08:30:00"}

            with patch.object(sensor_store, "SENSOR_DATABASE_PATH", sensor_path):
                encoded = json.dumps(valid_payload).encode()
                self.assertTrue(ingest_mqtt_message(topic, encoded))
                self.assertFalse(ingest_mqtt_message(topic, encoded))
                self.assertFalse(
                    ingest_mqtt_message(
                        topic,
                        json.dumps(invalid_payload).encode(),
                    )
                )
                total_readings, readings = sensor_store.read_sensor_readings(20)

        self.assertEqual(total_readings, 1)
        self.assertEqual(len(readings), 1)

    def test_sensor_reading_api_validates_limit(self):
        response = request_api(
            main.app,
            "GET",
            "/api/sensors/readings",
            params={"limit": 0},
        )

        self.assertEqual(response.status_code, 422)

    def test_sensor_readings_api_returns_empty_when_not_configured(self):
        response = request_api(
            main.app,
            "GET",
            "/api/sensors/readings",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total_readings"], 0)
        self.assertEqual(response.json()["readings"], [])

    def test_mqtt_collector_requires_an_explicit_broker_host(self):
        with patch.dict(os.environ, {"DIGITAL_TWIN_MQTT_HOST": ""}):
            with self.assertRaisesRegex(
                ValueError,
                "DIGITAL_TWIN_MQTT_HOST must be configured",
            ):
                run_mqtt_ingestion()


if __name__ == "__main__":
    unittest.main()
