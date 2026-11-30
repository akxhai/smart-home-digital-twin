from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import logging
import pandas as pd
import sqlite3

from config.settings import CORS_ORIGINS, DATABASE_PATH, load_house_config
from analytics.anomaly import calculate_upper_threshold, detect_hourly_anomalies
from backend.sensor_store import read_sensor_readings
from simulator.simulation import run_simulation


logger = logging.getLogger(__name__)

app = FastAPI(
    title="Smart Home Digital Twin API",
    description="Backend API for the Smart Home Digital Twin Dashboard",
    version="1.0.0"
)

DB_PATH = DATABASE_PATH

TARIFF_PER_KWH = float(load_house_config()["electricity"]["tariff_per_kwh"])


def connect_database() -> sqlite3.Connection:
    if not DB_PATH.is_file():
        raise HTTPException(
            status_code=503,
            detail="The baseline database is unavailable.",
        )

    try:
        return sqlite3.connect(DB_PATH, timeout=5)
    except sqlite3.Error as error:
        logger.exception("Unable to open the baseline database.")
        raise HTTPException(
            status_code=503,
            detail="The baseline database is unavailable.",
        ) from error


class ACSetpointRequest(BaseModel):
    setpoint_c: float = Field(ge=18, le=30)


class WaterHeaterScheduleRequest(BaseModel):
    morning_start_hour: int = Field(ge=0, le=24)
    morning_end_hour: int = Field(ge=0, le=24)
    evening_start_hour: int = Field(ge=0, le=24)
    evening_end_hour: int = Field(ge=0, le=24)


def summarize_simulation(
    power_data: pd.DataFrame,
    temperature_data: pd.DataFrame,
) -> dict[str, float]:
    interval_hours = 0.25
    appliance_energy = (
        power_data.groupby("entity")["value"].sum()
        * interval_hours
        / 1000
    )
    total_energy_kwh = float(appliance_energy.sum())
    indoor_temperatures = temperature_data["indoor_temp_c"]
    household_power = power_data.groupby("timestamp")["value"].sum()

    return {
        "total_energy_kwh": round(total_energy_kwh, 2),
        "ac_energy_kwh": round(float(appliance_energy.get("Air Conditioner", 0)), 2),
        "water_heater_energy_kwh": round(
            float(appliance_energy.get("Water Heater", 0)), 2
        ),
        "peak_demand_kw": round(float(household_power.max()) / 1000, 2),
        "average_indoor_temperature_c": round(
            float(indoor_temperatures.mean()), 2
        ),
        "minimum_indoor_temperature_c": round(
            float(indoor_temperatures.min()), 2
        ),
        "maximum_indoor_temperature_c": round(
            float(indoor_temperatures.max()), 2
        ),
        "estimated_cost": round(total_energy_kwh * TARIFF_PER_KWH, 2),
    }


# Allow communication with React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(CORS_ORIGINS),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Smart Home Digital Twin API is running!",
        "status": "success"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/api/test")
def test_connection():
    return {
        "message": "React frontend connected successfully!",
        "status": "success"
    }


@app.get("/api/sensors/readings")
def get_sensor_readings(limit: int = Query(default=20, ge=1, le=500)):
    try:
        total_readings, readings = read_sensor_readings(limit)
    except (OSError, sqlite3.Error) as error:
        logger.exception("Unable to read the sensor readings database.")
        raise HTTPException(
            status_code=503,
            detail="The sensor readings store is unavailable.",
        ) from error

    return {
        "source": "live_sensors",
        "measurement_type": "actual sensor readings",
        "total_readings": total_readings,
        "readings": readings,
    }

@app.get("/api/summary")
def get_dashboard_summary():

    connection = connect_database()

    try:
        cursor = connection.cursor()

        # Total household energy consumption
        cursor.execute("""
            SELECT SUM(value) * 0.25 / 1000
            FROM readings
            WHERE metric = 'power_w'
        """)

        total_energy = cursor.fetchone()[0] or 0

        # Peak household power demand
        cursor.execute("""
            SELECT MAX(total_power)
            FROM (
                SELECT timestamp, SUM(value) AS total_power
                FROM readings
                WHERE metric = 'power_w'
                GROUP BY timestamp
            )
        """)

        peak_power = cursor.fetchone()[0] or 0

        # Average indoor temperature
        cursor.execute("""
            SELECT AVG(value)
            FROM readings
            WHERE metric = 'indoor_temp_c'
        """)

        avg_temperature = cursor.fetchone()[0] or 0

        # Number of simulation days
        cursor.execute("""
            SELECT COUNT(DISTINCT SUBSTR(timestamp, 1, 10))
            FROM readings
            WHERE metric = 'power_w'
        """)

        simulation_days = cursor.fetchone()[0] or 0

        # Number of appliances
        cursor.execute("""
            SELECT COUNT(DISTINCT entity)
            FROM readings
            WHERE metric = 'power_w'
        """)

        appliance_count = cursor.fetchone()[0] or 0

        return {
            "total_energy_kwh": round(total_energy, 2),
            "estimated_cost": round(total_energy * TARIFF_PER_KWH, 2),
            "peak_demand_kw": round(peak_power / 1000, 2),
            "average_indoor_temperature": round(avg_temperature, 2),
            "simulation_days": simulation_days,
            "appliance_count": appliance_count
        }

    finally:
        connection.close()

@app.get("/api/daily-energy")
def get_daily_energy():

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                SUBSTR(timestamp, 1, 10) AS date,
                ROUND(SUM(value) * 0.25 / 1000, 2) AS energy_kwh
            FROM readings
            WHERE metric = 'power_w'
            GROUP BY SUBSTR(timestamp, 1, 10)
            ORDER BY date
        """)

        rows = cursor.fetchall()

        daily_data = [
            {
                "date": row[0],
                "energy_kwh": row[1]
            }
            for row in rows
        ]

        return {
            "total_days": len(daily_data),
            "daily_energy": daily_data
        }

    finally:
        connection.close()

@app.get("/api/appliance-energy")
def get_appliance_energy():

    connection = connect_database()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                entity,
                ROUND(SUM(value) * 0.25 / 1000, 2) AS energy_kwh
            FROM readings
            WHERE metric = 'power_w'
            GROUP BY entity
            ORDER BY energy_kwh DESC
        """)

        rows = cursor.fetchall()

        appliance_data = [
            {
                "appliance": row[0],
                "energy_kwh": row[1]
            }
            for row in rows
        ]

        return {
            "total_appliances": len(appliance_data),
            "appliance_energy": appliance_data
        }

    finally:
        connection.close()


@app.get("/api/appliance-details")
def get_appliance_details():
    connection = connect_database()

    try:
        rows = connection.execute(
            """
            SELECT
                entity,
                DATE(timestamp) AS date,
                SUM(value) * 0.25 / 1000.0 AS energy_kwh,
                SUM(CASE WHEN value > 0 THEN 1 ELSE 0 END) * 0.25 AS operating_hours
            FROM readings
            WHERE metric = 'power_w'
            GROUP BY entity, DATE(timestamp)
            ORDER BY entity, date
            """
        ).fetchall()
    finally:
        connection.close()

    house_config = load_house_config()

    power_ratings = {
        appliance["name"]: appliance["rated_power_w"]
        for appliance in house_config.get("appliances", [])
    }

    appliance_totals = {}
    dates = set()

    for appliance, date, energy_kwh, operating_hours in rows:
        dates.add(date)
        details = appliance_totals.setdefault(
            appliance,
            {
                "appliance": appliance,
                "total_energy_kwh": 0.0,
                "operating_hours": 0.0,
                "daily_trend": [],
            },
        )
        details["total_energy_kwh"] += energy_kwh
        details["operating_hours"] += operating_hours
        details["daily_trend"].append(
            {
                "date": date,
                "energy_kwh": round(energy_kwh, 2),
            }
        )

    total_energy_kwh = sum(
        details["total_energy_kwh"] for details in appliance_totals.values()
    )
    simulation_days = len(dates)

    appliances = []
    for details in appliance_totals.values():
        appliance_energy_kwh = details["total_energy_kwh"]
        appliances.append(
            {
                "appliance": details["appliance"],
                "total_energy_kwh": round(appliance_energy_kwh, 2),
                "energy_contribution_pct": round(
                    appliance_energy_kwh / total_energy_kwh * 100
                    if total_energy_kwh
                    else 0,
                    2,
                ),
                "operating_hours": round(details["operating_hours"], 2),
                "average_daily_energy_kwh": round(
                    appliance_energy_kwh / simulation_days if simulation_days else 0,
                    2,
                ),
                "power_rating_w": power_ratings.get(details["appliance"]),
                "daily_trend": details["daily_trend"],
            }
        )

    appliances.sort(key=lambda item: item["total_energy_kwh"], reverse=True)

    return {
        "simulation_days": simulation_days,
        "appliances": appliances,
    }


@app.post("/api/scenarios/ac-setpoint")
def run_ac_setpoint_scenario(request: ACSetpointRequest):
    if not 18 <= request.setpoint_c <= 30:
        raise HTTPException(
            status_code=422,
            detail="AC setpoint must be between 18°C and 30°C.",
        )

    baseline_power, baseline_temperature = run_simulation(
        ac_setpoint=24,
        save_files=False,
    )
    selected_power, selected_temperature = run_simulation(
        ac_setpoint=request.setpoint_c,
        save_files=False,
    )

    baseline = summarize_simulation(baseline_power, baseline_temperature)
    selected = summarize_simulation(selected_power, selected_temperature)
    energy_savings_pct = (
        (baseline["total_energy_kwh"] - selected["total_energy_kwh"])
        / baseline["total_energy_kwh"]
        * 100
        if baseline["total_energy_kwh"]
        else 0
    )

    return {
        "simulation_only": True,
        "selected_setpoint_c": request.setpoint_c,
        "baseline": baseline,
        "selected": selected,
        "comparison": {
            "energy_savings_pct": round(energy_savings_pct, 2),
            "energy_change_kwh": round(
                selected["total_energy_kwh"] - baseline["total_energy_kwh"], 2
            ),
            "cost_change": round(
                selected["estimated_cost"] - baseline["estimated_cost"], 2
            ),
            "average_temperature_change_c": round(
                selected["average_indoor_temperature_c"]
                - baseline["average_indoor_temperature_c"],
                2,
            ),
        },
    }


@app.post("/api/scenarios/water-heater-schedule")
def run_water_heater_schedule_scenario(
    request: WaterHeaterScheduleRequest,
):
    schedules = (
        (request.morning_start_hour, request.morning_end_hour),
        (request.evening_start_hour, request.evening_end_hour),
    )
    if any(not 0 <= start < end <= 24 for start, end in schedules):
        raise HTTPException(
            status_code=422,
            detail="Each schedule must have a start hour before its end hour (0-24).",
        )

    baseline_power, baseline_temperature = run_simulation(
        ac_setpoint=24,
        save_files=False,
        water_heater_morning_start=6,
        water_heater_morning_end=8,
        water_heater_evening_start=19,
        water_heater_evening_end=21,
    )
    selected_power, selected_temperature = run_simulation(
        ac_setpoint=24,
        save_files=False,
        water_heater_morning_start=request.morning_start_hour,
        water_heater_morning_end=request.morning_end_hour,
        water_heater_evening_start=request.evening_start_hour,
        water_heater_evening_end=request.evening_end_hour,
    )

    baseline = summarize_simulation(baseline_power, baseline_temperature)
    selected = summarize_simulation(selected_power, selected_temperature)

    return {
        "simulation_only": True,
        "selected_schedule": {
            "morning_start_hour": request.morning_start_hour,
            "morning_end_hour": request.morning_end_hour,
            "evening_start_hour": request.evening_start_hour,
            "evening_end_hour": request.evening_end_hour,
        },
        "baseline": baseline,
        "selected": selected,
        "comparison": {
            "total_energy_change_kwh": round(
                selected["total_energy_kwh"] - baseline["total_energy_kwh"], 2
            ),
            "water_heater_energy_change_kwh": round(
                selected["water_heater_energy_kwh"]
                - baseline["water_heater_energy_kwh"],
                2,
            ),
            "peak_demand_change_kw": round(
                selected["peak_demand_kw"] - baseline["peak_demand_kw"],
                2,
            ),
            "cost_change": round(
                selected["estimated_cost"] - baseline["estimated_cost"], 2
            ),
        },
    }


@app.post("/api/scenarios/comparison")
def get_scenario_comparison():
    scenario_definitions = [
        {
            "name": "Baseline",
            "is_baseline": True,
            "ac_setpoint_c": 24,
            "water_heater_schedule": "Morning 06:00–08:00; evening 19:00–21:00",
            "morning_start": 6,
            "morning_end": 8,
            "evening_start": 19,
            "evening_end": 21,
        },
        {
            "name": "AC setpoint 25°C",
            "is_baseline": False,
            "ac_setpoint_c": 25,
            "water_heater_schedule": "Morning 06:00–08:00; evening 19:00–21:00",
            "morning_start": 6,
            "morning_end": 8,
            "evening_start": 19,
            "evening_end": 21,
        },
        {
            "name": "AC setpoint 26°C",
            "is_baseline": False,
            "ac_setpoint_c": 26,
            "water_heater_schedule": "Morning 06:00–08:00; evening 19:00–21:00",
            "morning_start": 6,
            "morning_end": 8,
            "evening_start": 19,
            "evening_end": 21,
        },
        {
            "name": "Evening heater shift",
            "is_baseline": False,
            "ac_setpoint_c": 24,
            "water_heater_schedule": "Morning 06:00–08:00; evening 20:00–22:00",
            "morning_start": 6,
            "morning_end": 8,
            "evening_start": 20,
            "evening_end": 22,
        },
        {
            "name": "Morning heater shift",
            "is_baseline": False,
            "ac_setpoint_c": 24,
            "water_heater_schedule": "Morning 07:00–09:00; evening 19:00–21:00",
            "morning_start": 7,
            "morning_end": 9,
            "evening_start": 19,
            "evening_end": 21,
        },
    ]

    scenarios = []
    for definition in scenario_definitions:
        power_data, temperature_data = run_simulation(
            ac_setpoint=definition["ac_setpoint_c"],
            save_files=False,
            water_heater_morning_start=definition["morning_start"],
            water_heater_morning_end=definition["morning_end"],
            water_heater_evening_start=definition["evening_start"],
            water_heater_evening_end=definition["evening_end"],
        )
        scenario = {
            key: value
            for key, value in definition.items()
            if key not in {"morning_start", "morning_end", "evening_start", "evening_end"}
        }
        scenario.update(summarize_simulation(power_data, temperature_data))
        scenarios.append(scenario)

    baseline_energy = scenarios[0]["total_energy_kwh"]
    for scenario in scenarios:
        scenario["energy_savings_pct"] = round(
            (baseline_energy - scenario["total_energy_kwh"]) / baseline_energy * 100
            if baseline_energy
            else 0,
            2,
        )

    return {
        "simulation_only": True,
        "scenarios": scenarios,
    }


@app.get("/api/temperature")
def get_temperature():

    connection = connect_database()
    cursor = connection.cursor()

    query = """
        SELECT
            timestamp,
            MAX(CASE WHEN metric = 'indoor_temp_c' THEN value END) AS indoor_temp,
            MAX(CASE WHEN metric = 'outdoor_temp_c' THEN value END) AS outdoor_temp
        FROM readings
        WHERE metric IN ('indoor_temp_c', 'outdoor_temp_c')
        GROUP BY timestamp
        ORDER BY timestamp
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    connection.close()

    temperature_data = []

    for row in rows:
        temperature_data.append({
            "timestamp": row[0],
            "indoor_temp": row[1],
            "outdoor_temp": row[2]
        })

    return {
        "total_records": len(temperature_data),
        "temperature_data": temperature_data
    }
@app.get("/api/hourly-usage")
def get_hourly_usage():

    connection = connect_database()
    cursor = connection.cursor()

    query = """
        SELECT
            hour,
            AVG(total_power_w) / 1000.0 AS average_power_kw
        FROM (
            SELECT
                timestamp,
                SUBSTR(timestamp, 12, 2) AS hour,
                SUM(value) AS total_power_w
            FROM readings
            WHERE metric = 'power_w'
            GROUP BY timestamp
        )
        GROUP BY hour
        ORDER BY hour
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    connection.close()

    hourly_usage = []

    for row in rows:
        hourly_usage.append({
            "hour": f"{int(row[0]):02d}:00",
            "average_power_kw": round(row[1], 3)
        })

    return {
        "total_hours": len(hourly_usage),
        "hourly_usage": hourly_usage
    }
@app.get("/api/anomalies/daily")
def get_daily_anomalies():

    connection = connect_database()
    cursor = connection.cursor()

    query = """
        SELECT
            DATE(timestamp) AS date,
            SUM(value) * 0.25 / 1000.0 AS energy_kwh
        FROM readings
        WHERE metric = 'power_w'
        GROUP BY DATE(timestamp)
        ORDER BY date
    """

    cursor.execute(query)
    rows = cursor.fetchall()
    connection.close()

    daily_data = [
        {
            "date": row[0],
            "energy_kwh": round(row[1], 2)
        }
        for row in rows
    ]

    energy_values = [row["energy_kwh"] for row in daily_data]

    average_energy, std_deviation, threshold = calculate_upper_threshold(
        energy_values
    )

    anomalies = [
        row for row in daily_data
        if row["energy_kwh"] > threshold
    ]

    return {
        "total_days": len(daily_data),
        "average_energy_kwh": round(average_energy, 2),
        "standard_deviation_kwh": round(std_deviation, 2),
        "threshold_kwh": round(threshold, 2),
        "detection_method": "mean + 2 sample standard deviations",
        "baseline_sample_count": len(daily_data),
        "anomaly_count": len(anomalies),
        "anomalies": anomalies
    }
@app.get("/api/anomalies/appliance")
def get_appliance_anomalies():

    connection = connect_database()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            DATE(timestamp) AS date,
            entity,
            SUM(value) * 0.25 / 1000 AS energy_kwh
        FROM readings
        WHERE metric = 'power_w'
        GROUP BY DATE(timestamp), entity
        ORDER BY entity, date
    """)

    rows = cursor.fetchall()
    connection.close()

    appliance_data = {}

    for date, appliance, energy in rows:
        if appliance not in appliance_data:
            appliance_data[appliance] = []

        appliance_data[appliance].append({
            "date": date,
            "energy_kwh": energy
        })

    anomalies = []

    for appliance, daily_records in appliance_data.items():

        energy_values = [
            record["energy_kwh"]
            for record in daily_records
        ]

        average, std_dev, threshold = calculate_upper_threshold(energy_values)

        for record in daily_records:
            if record["energy_kwh"] > threshold:
                anomalies.append({
                    "appliance": appliance,
                    "date": record["date"],
                    "energy_kwh": round(record["energy_kwh"], 2),
                    "threshold_kwh": round(threshold, 2),
                    "baseline_days": len(daily_records),
                    "average_energy_kwh": round(average, 2),
                    "standard_deviation_kwh": round(std_dev, 2),
                })

    return {
        "total_appliance_anomalies": len(anomalies),
        "detection_method": "per-appliance daily mean + 2 sample standard deviations",
        "anomalies": anomalies
    }


@app.get("/api/anomalies/hourly")
def get_hourly_anomalies():
    connection = connect_database()
    detection_method = (
        "per-appliance, per-hour mean + 2 sample standard deviations "
        "with a 0.01 kWh tolerance"
    )

    try:
        readings = pd.read_sql_query(
            """
            SELECT timestamp, entity, value
            FROM readings
            WHERE metric = 'power_w'
            ORDER BY timestamp
            """,
            connection,
        )
    finally:
        connection.close()

    if readings.empty:
        return {
            "total_hourly_anomalies": 0,
            "detection_method": detection_method,
            "anomalies": [],
        }

    readings["timestamp"] = pd.to_datetime(readings["timestamp"])
    _, anomalies = detect_hourly_anomalies(readings, verbose=False)

    anomaly_data = [
        {
            "appliance": row["entity"],
            "date": row["date"].isoformat(),
            "hour": f"{int(row['hour']):02d}:00",
            "energy_kwh": round(float(row["energy_kwh"]), 3),
            "threshold_kwh": round(float(row["threshold"]), 3),
        }
        for _, row in anomalies.iterrows()
    ]

    return {
        "total_hourly_anomalies": len(anomaly_data),
        "detection_method": detection_method,
        "anomalies": anomaly_data,
    }