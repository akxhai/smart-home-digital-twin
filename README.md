# Smart Home Digital Twin

A simulation-based **Smart Home Digital Twin** built with Python, FastAPI, React, and TypeScript. The project creates a virtual representation of a household to simulate appliance energy consumption, indoor temperature, electricity usage, and operating costs.

It combines simulation, data analytics, anomaly detection, and interactive scenario experimentation to help understand household energy behaviour and evaluate potential improvements before applying them in a real home.

> **Project status:** Core simulation, analytics, anomaly detection, scenario experimentation, REST API, and React dashboard are implemented. The current system uses simulated household data; integration with physical IoT devices is a future extension.

## 🚀 Live Demo

- **Live Dashboard:** https://enerdome-dashboard.onrender.com
- **Backend API:** https://enerdome-backend-m3y5.onrender.com
- **API Documentation:** https://enerdome-backend-m3y5.onrender.com/docs
- **Backend Health:** https://enerdome-backend-m3y5.onrender.com/health

## Overview

The Smart Home Digital Twin models household behaviour using configurable appliances, occupancy patterns, and thermal characteristics.

It generates simulated readings, stores household data in SQLite, analyses energy consumption, and presents the results through an interactive dashboard.

The system also supports *what-if* experiments, allowing users to compare alternative appliance schedules and operating conditions against a baseline simulation.

## Key Features

### 1. Household Simulation
- Configurable household and appliance settings using YAML.
- Appliance power-consumption simulation.
- Indoor temperature modelling using a thermal model.
- Generation of simulated power and temperature readings.
- CSV-based simulation outputs.

### 2. Energy Analytics
- Total household energy consumption.
- Appliance-wise energy breakdown.
- Hourly and daily consumption analysis.
- Peak demand and usage analysis.
- Electricity cost estimation and consumption comparisons.

### 3. Anomaly Detection
- Daily energy anomaly detection.
- Appliance-level abnormal usage identification.
- Unusual hourly consumption detection.
- Statistical alerts to highlight potentially abnormal household behaviour.

*Anomaly alerts indicate unusual patterns and do not necessarily represent confirmed appliance faults.*

### 4. Interactive Dashboard
- Household energy overview.
- Appliance consumption charts.
- Indoor temperature visualisation.
- Energy analytics and anomaly summaries.
- Scenario experimentation and comparison.
- CSV export for scenario results.

### 5. What-if Scenario Experiments

Evaluate changes to household operating conditions without modifying the original baseline data.

Examples include:
- Changing the air-conditioner temperature setpoint.
- Modifying water-heater operating schedules.
- Comparing appliance energy consumption under different conditions.

### 6. IoT Integration Foundation

The project includes an optional MQTT ingestion component and separate sensor-data storage.

This provides a foundation for future integration with real smart meters, sensors, and IoT devices. Physical hardware and live sensor connectivity are not currently part of the verified implementation.

## System Architecture

```text
             HOUSE CONFIGURATION
                  house.yaml
                      |
                      v
             PYTHON SIMULATOR
          +----------------------+
          | Appliance Simulation |
          | Thermal Model        |
          +----------------------+
                      |
                      v
             SIMULATED READINGS
               CSV FILES
                      |
                      v
               SQLITE DATABASE
                      |
                      v
             ANALYTICS ENGINE
          +----------------------+
          | Energy Analytics     |
          | Anomaly Detection    |
          | Scenario Experiments |
          +----------------------+
                      |
                      v
                FASTAPI BACKEND
                      |
                REST API
                      |
                      v
              REACT DASHBOARD
          +----------------------+
          | Charts and KPIs      |
          | Appliance Overview   |
          | Scenario Comparison  |
          +----------------------+

      Optional future data path:
      IoT Sensors → MQTT → Data Collector
```

## Technology Stack

| Component | Technologies |
|---|---|
| Programming Language | Python |
| Backend | FastAPI, Uvicorn |
| Frontend | React, TypeScript, Vite |
| Database | SQLite |
| Data Processing | Pandas |
| Data Visualisation | Recharts, Plotly |
| Simulation | Python-based appliance and thermal models |
| Anomaly Detection | Statistical analysis |
| IoT Foundation | MQTT |
| Testing | Pytest, Vitest |
| Containerisation | Docker, Docker Compose |

## Project Structure

```text
PRJCT-DigitalTwin/
│
├── analytics/
│   ├── anomaly.py
│   ├── appliance.py
│   ├── daily_analysis.py
│   ├── daily_energy.py
│   ├── daily_peak.py
│   ├── peak_breakdown.py
│   ├── peak_demand.py
│   └── usage.py
│
├── backend/
│   ├── main.py
│   ├── mqtt_ingest.py
│   ├── sensor_store.py
│   └── Dockerfile
│
├── config/
│   ├── house.yaml
│   └── settings.py
│
├── database/
│   ├── db.py
│   ├── import_data.py
│   └── check_db.py
│
├── data/
│   ├── digital_twin.db
│   ├── simulated_power.csv
│   ├── simulated_temperature.csv
│   └── generated charts and experiment results
│
├── deployment/
│   └── nginx.conf
│
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── api.ts
│   │   └── components and tests
│   └── package.json
│
├── scenarios/
│   ├── ac_setpoint_exp.py
│   ├── anomaly_test.py
│   ├── plot_ac_exp.py
│   └── water_heater.py
│
├── simulator/
│   ├── appliance.py
│   ├── simulation.py
│   └── thermal_model.py
│
├── tests/
├── compose.yaml
├── requirements.txt
├── requirements-dev.txt
├── README.md
└── .env.example
```

## Getting Started

### Prerequisites

- Python 3.11 or later
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/akxhai/smart-home-digital-twin.git
cd smart-home-digital-twin
```

### 2. Set up the Python environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Start the backend

From the project root:

```bash
uvicorn backend.main:app --reload
```

The backend will be available at:

- API: http://127.0.0.1:8000
- Interactive API documentation: http://127.0.0.1:8000/docs

### 4. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local development URL displayed by Vite in your terminal.

### 5. Environment configuration

An `.env.example` file is provided for optional MQTT configuration.

Copy it to `.env` if you need to configure the MQTT integration. Do not commit actual credentials or secrets.

## Testing

The project includes backend and frontend tests.

Backend:

```bash
pytest
```

Frontend:

```bash
cd frontend
npm test
```

The frontend also supports linting and production builds through its npm scripts.

## Docker

Docker-related configuration is included through `compose.yaml`, backend and frontend Dockerfiles, and the deployment configuration.

Docker deployment has not yet been verified, so local development remains the recommended way to run the project.

## Data and Simulation Boundaries

The current implementation is simulation-first.

- Household readings are generated by the Python simulator.
- Baseline simulation data is stored separately from scenario experiment results.
- Scenario experiments do not overwrite the original baseline dataset.
- SQLite stores the simulated household readings.
- Optional MQTT ingestion uses separate sensor-data storage.

This separation makes it possible to introduce real sensor data later without confusing it with simulated baseline readings.

## Future Improvements

- Integration with physical IoT sensors and smart meters.
- Real-time MQTT data visualisation.
- Electricity bill import and model calibration.
- Improved anomaly detection and predictive energy analytics.
- Solar generation and battery-storage simulation.
- Verified containerised deployment.
- Extended household optimisation experiments.


## Author

**Akshai Thankachan**

B-Tech Computer Science & Engineering

GitHub: https://github.com/akxhai

---

*Smart Home Digital Twin — Simulate, analyse, and experiment with household energy behaviour.*