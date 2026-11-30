import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, field_validator

from config.settings import SENSOR_DATABASE_PATH


class SensorReading(BaseModel):
    model_config = ConfigDict(extra="forbid")

    device_id: str = Field(min_length=1, max_length=128)
    entity: str = Field(min_length=1, max_length=128)
    metric: str = Field(
        min_length=1,
        max_length=64,
        pattern=r"^[a-zA-Z][a-zA-Z0-9_]*$",
    )
    value: float = Field(allow_inf_nan=False)
    unit: str = Field(min_length=1, max_length=20)
    timestamp: datetime

    @field_validator("device_id", "entity", "metric", "unit")
    @classmethod
    def reject_blank_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("This field must not be blank.")
        return value.strip()

    @field_validator("timestamp")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        if value.utcoffset() is None:
            raise ValueError("Timestamp must include a timezone.")
        return value.astimezone(timezone.utc)


def _connect_sensor_database() -> sqlite3.Connection:
    path: Path = SENSOR_DATABASE_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=5)
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS sensor_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                entity TEXT NOT NULL,
                metric TEXT NOT NULL,
                value REAL NOT NULL,
                unit TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                source_topic TEXT NOT NULL,
                received_at TEXT NOT NULL,
                UNIQUE (device_id, metric, timestamp)
            )
            """
        )
        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_sensor_readings_timestamp
            ON sensor_readings (timestamp DESC)
            """
        )
        connection.commit()
        return connection
    except sqlite3.Error:
        connection.close()
        raise


def save_sensor_reading(reading: SensorReading, source_topic: str) -> bool:
    if not source_topic or len(source_topic) > 256:
        raise ValueError("MQTT topic must contain 1 to 256 characters.")

    connection = _connect_sensor_database()
    try:
        cursor = connection.execute(
            """
            INSERT OR IGNORE INTO sensor_readings (
                device_id, entity, metric, value, unit, timestamp,
                source_topic, received_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                reading.device_id,
                reading.entity,
                reading.metric,
                reading.value,
                reading.unit,
                reading.timestamp.isoformat(),
                source_topic,
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        connection.commit()
        return cursor.rowcount == 1
    finally:
        connection.close()


def read_sensor_readings(limit: int) -> tuple[int, list[dict[str, object]]]:
    path: Path = SENSOR_DATABASE_PATH
    try:
        path.stat()
    except FileNotFoundError:
        return 0, []

    connection = sqlite3.connect(path, timeout=5)
    connection.row_factory = sqlite3.Row
    try:
        total_readings = connection.execute(
            "SELECT COUNT(*) FROM sensor_readings"
        ).fetchone()[0]
        rows = connection.execute(
            """
            SELECT device_id, entity, metric, value, unit, timestamp, source_topic
            FROM sensor_readings
            ORDER BY timestamp DESC, id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return total_readings, [dict(row) for row in rows]
    finally:
        connection.close()
