# Smart Home Digital Twin

A simulated smart-home monitoring dashboard with a FastAPI API, SQLite baseline
readings, analytics, anomaly alerts, and scenario experiments. Simulated scenario
results are kept separate from the baseline database and CSV exports.

## Run locally

From the project root, install the Python dependencies and start the API:

```powershell
python -m pip install -r requirements-dev.txt
python -m uvicorn backend.main:app --reload
```

In another terminal:

```powershell
Set-Location frontend
npm ci
npm run dev
```

Open the Vite URL shown in the terminal. The Vite development proxy forwards
`/api` and `/health` to the local FastAPI server.

## Tests and checks

From the project root:

```powershell
python -m unittest discover -s tests -v
```

From `frontend/`:

```powershell
npm test
npm run lint
npm run build
```

The backend tests call the API through HTTP and run the actual scenario
simulations. They snapshot a temporary SQLite baseline and sentinel CSV files,
then verify byte-for-byte that scenario requests did not change those files.
The test database and CSVs are temporary; the project's baseline files are not
used by this preservation test.

## Run with Docker Compose

With Docker Desktop running, execute from the project root:

```powershell
docker compose up --build
```

Open `http://localhost:8080`. The frontend container serves the built dashboard
and proxies API requests to the backend container. The API is also available at
`http://localhost:8000`.

The baseline `data/` directory is mounted read-only in the backend container.
This keeps dashboard and scenario operations from modifying the source database.
Sensor data uses a separate named volume.

## Optional MQTT sensor integration

The MQTT collector is disabled unless the `iot` Compose profile is selected.
Copy `.env.example` to `.env`, then set the broker host, port, topic filter, and
credentials. Keep `.env` private, use a broker account restricted to the
readings topic, and enable TLS for a remote broker.

```powershell
Copy-Item .env.example .env
# Edit .env with your MQTT broker settings, then:
docker compose --profile iot up --build
```

By default the collector subscribes to `smart-home/+/readings`. Each message
must be a JSON object with a device ID, entity name, metric, numeric value, unit,
and an ISO-8601 timestamp that includes a timezone:

```json
{
  "device_id": "plug-01",
  "entity": "Air Conditioner",
  "metric": "power_w",
  "value": 1532.5,
  "unit": "W",
  "timestamp": "2026-03-16T08:30:00+05:30"
}
```

The dashboard reads these actual measurements from `/api/sensors/readings` and
labels them separately from simulated results. The collector stores them in a
separate `sensor_readings` SQLite database, deduplicates repeated device/metric/
timestamp records, and does not write to the baseline database. No appliance
control commands are supported.

## Configuration and data boundaries

- `DIGITAL_TWIN_DATABASE_PATH` selects the SQLite baseline database.
- `DIGITAL_TWIN_SENSOR_DATABASE_PATH` selects the separate sensor readings DB.
- `DIGITAL_TWIN_CONFIG_PATH` selects the house YAML configuration.
- `DIGITAL_TWIN_CORS_ORIGINS` is a comma-separated allowlist of browser origins.
- MQTT settings use the `DIGITAL_TWIN_MQTT_*` variables in `.env.example`.
- Existing KPI charts remain based on simulated/baseline data; sensor readings
  have their own labeled dashboard section and are not mixed into those metrics.
