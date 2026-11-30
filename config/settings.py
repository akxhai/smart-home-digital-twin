import os
from pathlib import Path
from typing import Any

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = Path(
    os.environ.get(
        "DIGITAL_TWIN_DATABASE_PATH",
        str(PROJECT_ROOT / "data" / "digital_twin.db"),
    )
).expanduser().resolve()
HOUSE_CONFIG_PATH = Path(
    os.environ.get(
        "DIGITAL_TWIN_CONFIG_PATH",
        str(PROJECT_ROOT / "config" / "house.yaml"),
    )
).expanduser().resolve()
SENSOR_DATABASE_PATH = Path(
    os.environ.get(
        "DIGITAL_TWIN_SENSOR_DATABASE_PATH",
        str(PROJECT_ROOT / "data" / "sensor_readings.db"),
    )
).expanduser().resolve()

_cors_origins = os.environ.get(
    "DIGITAL_TWIN_CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173",
)
CORS_ORIGINS = tuple(
    origin.strip() for origin in _cors_origins.split(",") if origin.strip()
)


def load_house_config() -> dict[str, Any]:
    try:
        with HOUSE_CONFIG_PATH.open(encoding="utf-8") as config_file:
            config = yaml.safe_load(config_file)
    except OSError as error:
        raise RuntimeError(
            f"Unable to read house configuration at {HOUSE_CONFIG_PATH}"
        ) from error

    if not isinstance(config, dict):
        raise ValueError(f"House configuration at {HOUSE_CONFIG_PATH} must be a mapping.")

    return config
