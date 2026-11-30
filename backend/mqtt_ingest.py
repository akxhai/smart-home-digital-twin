import json
import logging
import os
import sqlite3
import uuid

import paho.mqtt.client as mqtt
from pydantic import ValidationError

from backend.sensor_store import SensorReading, save_sensor_reading


logger = logging.getLogger(__name__)
MAX_MESSAGE_BYTES = 16 * 1024


def ingest_mqtt_message(topic: str, payload: bytes) -> bool:
    if len(payload) > MAX_MESSAGE_BYTES:
        logger.warning("Rejected oversized MQTT reading on topic %s.", topic)
        return False

    try:
        decoded = json.loads(payload)
    except (UnicodeDecodeError, json.JSONDecodeError):
        logger.warning("Rejected invalid JSON on MQTT topic %s.", topic)
        return False

    if not isinstance(decoded, dict):
        logger.warning("Rejected non-object MQTT payload on topic %s.", topic)
        return False

    try:
        reading = SensorReading.model_validate(decoded)
    except ValidationError as error:
        logger.warning("Rejected invalid sensor reading on %s: %s", topic, error)
        return False

    try:
        saved = save_sensor_reading(reading, topic)
    except (OSError, sqlite3.Error, ValueError):
        logger.exception("Could not store sensor reading from %s.", topic)
        return False

    if saved:
        logger.info(
            "Stored sensor reading from device %s on topic %s.",
            reading.device_id,
            topic,
        )
    else:
        logger.debug(
            "Ignored duplicate sensor reading from device %s on topic %s.",
            reading.device_id,
            topic,
        )
    return saved


def _environment_flag(name: str, default: bool = False) -> bool:
    value = os.environ.get(name, str(default)).strip().lower()
    if value in {"1", "true", "yes", "on"}:
        return True
    if value in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"{name} must be a boolean value.")


def run_mqtt_ingestion() -> None:
    host = os.environ.get("DIGITAL_TWIN_MQTT_HOST", "").strip()
    if not host:
        raise ValueError("DIGITAL_TWIN_MQTT_HOST must be configured.")

    port = int(os.environ.get("DIGITAL_TWIN_MQTT_PORT", "1883"))
    if not 1 <= port <= 65535:
        raise ValueError("DIGITAL_TWIN_MQTT_PORT must be between 1 and 65535.")
    topic_filter = os.environ.get(
        "DIGITAL_TWIN_MQTT_TOPIC",
        "smart-home/+/readings",
    ).strip()
    if not topic_filter:
        raise ValueError("DIGITAL_TWIN_MQTT_TOPIC must not be empty.")
    username = os.environ.get("DIGITAL_TWIN_MQTT_USERNAME", "")
    password = os.environ.get("DIGITAL_TWIN_MQTT_PASSWORD", "")
    if bool(username) != bool(password):
        raise ValueError(
            "Configure both DIGITAL_TWIN_MQTT_USERNAME and "
            "DIGITAL_TWIN_MQTT_PASSWORD, or leave both empty."
        )

    client_id = (
        os.environ.get("DIGITAL_TWIN_MQTT_CLIENT_ID", "").strip()
        or f"smart-home-digital-twin-{uuid.uuid4().hex[:8]}"
    )
    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id=client_id,
    )
    if username:
        client.username_pw_set(username, password)
    if _environment_flag("DIGITAL_TWIN_MQTT_TLS"):
        client.tls_set()

    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code.is_failure:
            logger.error("MQTT broker rejected the connection: %s", reason_code)
            return

        result, _ = client.subscribe(topic_filter, qos=1)
        if result != mqtt.MQTT_ERR_SUCCESS:
            logger.error("Could not subscribe to MQTT topic %s.", topic_filter)
            return
        logger.info("Subscribed to MQTT topic filter %s.", topic_filter)

    def on_message(client, userdata, message):
        ingest_mqtt_message(message.topic, message.payload)

    client.on_connect = on_connect
    client.on_message = on_message

    logger.info("Connecting to MQTT broker %s:%s.", host, port)
    client.connect(host, port, keepalive=60)
    client.loop_forever()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    run_mqtt_ingestion()
