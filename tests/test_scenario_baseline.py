from contextlib import redirect_stdout
from io import StringIO
import os
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from api_client import request_api
from backend import main
from simulator.simulation import run_simulation as simulate


class ScenarioBaselineTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_root = Path(self.temp_dir.name)
        self.database_path = self.test_root / "data" / "digital_twin.db"
        self.database_path.parent.mkdir()
        config_directory = self.test_root / "config"
        config_directory.mkdir()
        project_root = Path(__file__).resolve().parents[1]
        shutil.copy2(
            project_root / "config" / "house.yaml",
            config_directory / "house.yaml",
        )
        self.power_csv = self.database_path.parent / "simulated_power.csv"
        self.temperature_csv = self.database_path.parent / "simulated_temperature.csv"
        self.power_csv.write_text("baseline power file\n", encoding="utf-8")
        self.temperature_csv.write_text("baseline temperature file\n", encoding="utf-8")

        connection = sqlite3.connect(self.database_path)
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

        self.baseline_before = self.database_path.read_bytes()
        self.power_csv_before = self.power_csv.read_bytes()
        self.temperature_csv_before = self.temperature_csv.read_bytes()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_scenario_endpoints_do_not_modify_baseline_database(self):
        simulation_calls = []

        def run_and_record(**kwargs):
            simulation_calls.append(kwargs)
            return simulate(**kwargs)

        original_directory = Path.cwd()
        try:
            os.chdir(self.test_root)
            with (
                patch.object(main, "DB_PATH", self.database_path),
                patch.object(main, "run_simulation", side_effect=run_and_record),
                redirect_stdout(StringIO()),
            ):
                ac_response = request_api(
                    main.app,
                    "POST",
                    "/api/scenarios/ac-setpoint",
                    json={"setpoint_c": 25},
                )
                heater_response = request_api(
                    main.app,
                    "POST",
                    "/api/scenarios/water-heater-schedule",
                    json={
                        "morning_start_hour": 7,
                        "morning_end_hour": 9,
                        "evening_start_hour": 20,
                        "evening_end_hour": 22,
                    },
                )
                comparison_response = request_api(
                    main.app,
                    "POST",
                    "/api/scenarios/comparison",
                )
        finally:
            os.chdir(original_directory)

        self.assertEqual(ac_response.status_code, 200)
        self.assertEqual(heater_response.status_code, 200)
        self.assertEqual(comparison_response.status_code, 200)
        ac_result = ac_response.json()
        heater_result = heater_response.json()
        comparison_result = comparison_response.json()
        self.assertTrue(ac_result["simulation_only"])
        self.assertTrue(heater_result["simulation_only"])
        self.assertTrue(comparison_result["simulation_only"])
        self.assertEqual(len(comparison_result["scenarios"]), 5)
        self.assertEqual(len(simulation_calls), 9)
        self.assertTrue(
            all(call["save_files"] is False for call in simulation_calls)
        )
        self.assertEqual(self.database_path.read_bytes(), self.baseline_before)
        self.assertEqual(self.power_csv.read_bytes(), self.power_csv_before)
        self.assertEqual(self.temperature_csv.read_bytes(), self.temperature_csv_before)


if __name__ == "__main__":
    unittest.main()
