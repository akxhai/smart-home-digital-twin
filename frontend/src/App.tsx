import { useEffect, useState } from 'react'
import {
  Brush,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
  Legend,
  PieChart,
  Pie,
  Cell
} from 'recharts'

import { apiRequest } from './api'
import { scenarioComparisonToCsv, type ScenarioExportItem } from './scenarioExport'
import './App.css'

type ApiStatus = 'Checking...' | 'Connected' | 'Disconnected'

interface DailyEnergy {
  date: string
  energy_kwh: number
}
interface ApplianceEnergy {
  appliance: string
  energy_kwh: number
}

const applianceShareColors = [
  '#536b79',
  '#758b72',
  '#b77c5d',
  '#a8a06a',
  '#8d7f91',
  '#7192a1',
  '#9c7864',
  '#82927e',
  '#977c6f',
]
interface ApplianceDailyTrend {
  date: string
  energy_kwh: number
}
interface ApplianceDetails {
  appliance: string
  total_energy_kwh: number
  energy_contribution_pct: number
  operating_hours: number
  average_daily_energy_kwh: number
  power_rating_w: number | null
  daily_trend: ApplianceDailyTrend[]
}
interface ApplianceDetailsResponse {
  simulation_days: number
  appliances: ApplianceDetails[]
}
interface SimulationSummary {
  total_energy_kwh: number
  ac_energy_kwh: number
  water_heater_energy_kwh: number
  peak_demand_kw: number
  average_indoor_temperature_c: number
  minimum_indoor_temperature_c: number
  maximum_indoor_temperature_c: number
  estimated_cost: number
}
interface ACSetpointScenarioResponse {
  simulation_only: boolean
  selected_setpoint_c: number
  baseline: SimulationSummary
  selected: SimulationSummary
  comparison: {
    energy_savings_pct: number
    energy_change_kwh: number
    cost_change: number
    average_temperature_change_c: number
  }
}
interface WaterHeaterScenarioResponse {
  simulation_only: boolean
  selected_schedule: {
    morning_start_hour: number
    morning_end_hour: number
    evening_start_hour: number
    evening_end_hour: number
  }
  baseline: SimulationSummary
  selected: SimulationSummary
  comparison: {
    total_energy_change_kwh: number
    water_heater_energy_change_kwh: number
    peak_demand_change_kw: number
    cost_change: number
  }
}
type ScenarioComparisonItem = SimulationSummary & ScenarioExportItem
interface ScenarioComparisonResponse {
  simulation_only: boolean
  scenarios: ScenarioComparisonItem[]
}
interface TemperatureData {
  timestamp: string;
  indoor_temp: number;
  outdoor_temp: number;
}
interface DashboardSummary {
  total_energy_kwh: number
  estimated_cost: number
  peak_demand_kw: number
  average_indoor_temperature: number
  simulation_days: number
  appliance_count: number
}
interface HourlyUsage {
  hour: string;
  average_power_kw: number;
}
interface DailyAnomaly {
  date: string;
  energy_kwh: number;
}

interface AnomalyResponse {
  total_days: number;
  average_energy_kwh: number;
  standard_deviation_kwh: number;
  threshold_kwh: number;
  detection_method: string;
  baseline_sample_count: number;
  anomaly_count: number;
  anomalies: DailyAnomaly[];
}
interface ApplianceAnomaly {
  appliance: string;
  date: string;
  energy_kwh: number;
  threshold_kwh: number;
  baseline_days: number;
  average_energy_kwh: number;
  standard_deviation_kwh: number;
}

interface ApplianceAnomalyResponse {
  total_appliance_anomalies: number;
  detection_method: string;
  anomalies: ApplianceAnomaly[];
}

interface HourlyApplianceAnomaly {
  appliance: string;
  date: string;
  hour: string;
  energy_kwh: number;
  threshold_kwh: number;
}

interface HourlyAnomalyResponse {
  total_hourly_anomalies: number;
  detection_method: string;
  anomalies: HourlyApplianceAnomaly[];
}

interface SensorReading {
  device_id: string;
  entity: string;
  metric: string;
  value: number;
  unit: string;
  timestamp: string;
  source_topic: string;
}

interface SensorReadingsResponse {
  source: 'live_sensors';
  measurement_type: 'actual sensor readings';
  total_readings: number;
  readings: SensorReading[];
}

function App() {
  const [apiStatus, setApiStatus] = useState<ApiStatus>('Checking...')
  const [apiMessage, setApiMessage] = useState('')

  const [summary, setSummary] = useState<DashboardSummary | null>(null)
  const [summaryError, setSummaryError] = useState('')

  const [anomalyData, setAnomalyData] = useState<AnomalyResponse | null>(null);
  const [anomalyLoading, setAnomalyLoading] = useState(true);
  const [anomalyError, setAnomalyError] = useState('')
  useEffect(() => {
    const controller = new AbortController()
    apiRequest<AnomalyResponse>('/api/anomalies/daily', {
      signal: controller.signal,
    })
      .then((data) => {
        setAnomalyData(data);
      })
      .catch((error: unknown) => {
        if (controller.signal.aborted) return
        console.error('Error fetching daily anomalies:', error)
        setAnomalyError(
          error instanceof Error ? error.message : 'Unable to load daily anomalies.',
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) setAnomalyLoading(false)
      })
    return () => controller.abort()
  }, [])

  const [temperatureData, setTemperatureData] = useState<TemperatureData[]>([]);
  const [temperatureLoading, setTemperatureLoading] = useState(true);
  const [temperatureError, setTemperatureError] = useState('')
  useEffect(() => {
    const controller = new AbortController()
    apiRequest<{ temperature_data: TemperatureData[] }>('/api/temperature', {
      signal: controller.signal,
    })
      .then((data) => {
        setTemperatureData(data.temperature_data);
      })
      .catch((error: unknown) => {
        if (controller.signal.aborted) return
        console.error('Error fetching temperature data:', error)
        setTemperatureError(
          error instanceof Error ? error.message : 'Unable to load temperature data.',
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) setTemperatureLoading(false)
      })
    return () => controller.abort()
  }, [])

  const [hourlyUsage, setHourlyUsage] = useState<HourlyUsage[]>([]);
  const [hourlyLoading, setHourlyLoading] = useState(true);
  const [hourlyUsageError, setHourlyUsageError] = useState('')
  useEffect(() => {
    const controller = new AbortController()
    apiRequest<{ hourly_usage: HourlyUsage[] }>('/api/hourly-usage', {
      signal: controller.signal,
    })
      .then((data) => {
        setHourlyUsage(data.hourly_usage);
      })
      .catch((error: unknown) => {
        if (controller.signal.aborted) return
        console.error('Error fetching hourly usage:', error)
        setHourlyUsageError(
          error instanceof Error ? error.message : 'Unable to load hourly usage.',
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) setHourlyLoading(false)
      })
    return () => controller.abort()
  }, [])

  const [dailyEnergy, setDailyEnergy] = useState<DailyEnergy[]>([])
  const [chartLoading, setChartLoading] = useState(true)
  const [chartError, setChartError] = useState('')

  const [applianceEnergy, setApplianceEnergy] =
    useState<ApplianceEnergy[]>([])
  const [applianceEnergyLoading, setApplianceEnergyLoading] = useState(true)
  const [applianceEnergyError, setApplianceEnergyError] = useState('')
  const [applianceDetails, setApplianceDetails] = useState<ApplianceDetails[]>([])
  const [applianceSimulationDays, setApplianceSimulationDays] = useState(0)
  const [selectedAppliance, setSelectedAppliance] = useState('')
  const [applianceDetailsLoading, setApplianceDetailsLoading] = useState(true)
  const [applianceDetailsError, setApplianceDetailsError] = useState('')
  const [acSetpoint, setAcSetpoint] = useState(24)
  const [acScenario, setAcScenario] =
    useState<ACSetpointScenarioResponse | null>(null)
  const [acScenarioLoading, setAcScenarioLoading] = useState(false)
  const [acScenarioError, setAcScenarioError] = useState('')
  const [morningStartTime, setMorningStartTime] = useState('06:00')
  const [morningEndTime, setMorningEndTime] = useState('08:00')
  const [eveningStartTime, setEveningStartTime] = useState('19:00')
  const [eveningEndTime, setEveningEndTime] = useState('21:00')
  const [waterHeaterScenario, setWaterHeaterScenario] =
    useState<WaterHeaterScenarioResponse | null>(null)
  const [waterHeaterScenarioLoading, setWaterHeaterScenarioLoading] =
    useState(false)
  const [waterHeaterScenarioError, setWaterHeaterScenarioError] = useState('')
  const [scenarioComparison, setScenarioComparison] =
    useState<ScenarioComparisonResponse | null>(null)
  const [scenarioComparisonLoading, setScenarioComparisonLoading] =
    useState(false)
  const [scenarioComparisonError, setScenarioComparisonError] = useState('')
  const [activeSection, setActiveSection] = useState('dashboard')

  useEffect(() => {
    const controller = new AbortController()
    apiRequest<{ appliance_energy: ApplianceEnergy[] }>('/api/appliance-energy', {
      signal: controller.signal,
    })
      .then((data) => {
        setApplianceEnergy(data.appliance_energy)
      })
      .catch((error: unknown) => {
        if (controller.signal.aborted) return
        console.error('Appliance energy error:', error)
        setApplianceEnergyError(
          error instanceof Error ? error.message : 'Unable to load appliance energy.',
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) setApplianceEnergyLoading(false)
      })
    return () => controller.abort()
  }, [])

  useEffect(() => {
    const controller = new AbortController()

    apiRequest<ApplianceDetailsResponse>('/api/appliance-details', {
      signal: controller.signal,
    })
        .then((data) => {
          setApplianceDetails(data.appliances)
          setApplianceSimulationDays(data.simulation_days)
          setSelectedAppliance(data.appliances[0]?.appliance ?? '')
        })
        .catch((error: unknown) => {
          if (controller.signal.aborted) {
            return
          }

          console.error('Appliance details error:', error)
          setApplianceDetailsError(
            error instanceof Error ? error.message : 'Unable to load appliance details.',
          )
        })
        .finally(() => {
          if (!controller.signal.aborted) {
            setApplianceDetailsLoading(false)
          }
        })

    return () => controller.abort()
  }, [])
  const [applianceAnomalyData, setApplianceAnomalyData] =
  useState<ApplianceAnomalyResponse | null>(null);
  const [applianceAnomalyLoading, setApplianceAnomalyLoading] =
  useState(true);
  const [applianceAnomalyError, setApplianceAnomalyError] = useState('')
  const [hourlyAnomalyData, setHourlyAnomalyData] =
    useState<HourlyAnomalyResponse | null>(null)
  const [hourlyAnomalyLoading, setHourlyAnomalyLoading] = useState(true)
  const [hourlyAnomalyError, setHourlyAnomalyError] = useState('')
  const [sensorReadings, setSensorReadings] =
    useState<SensorReadingsResponse | null>(null)
  const [sensorReadingsLoading, setSensorReadingsLoading] = useState(true)
  const [sensorReadingsError, setSensorReadingsError] = useState('')

  useEffect(() => {
    const controller = new AbortController()

    apiRequest<ApplianceAnomalyResponse>('/api/anomalies/appliance', {
      signal: controller.signal,
    })
      .then((data) => {
        setApplianceAnomalyData(data);
      })
      .catch((error: unknown) => {
        if (controller.signal.aborted) {
          return
        }

        console.error("Error fetching appliance anomalies:", error);
        setApplianceAnomalyError(
          error instanceof Error ? error.message : 'Unable to load appliance anomalies.',
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setApplianceAnomalyLoading(false)
        }
      })

    return () => controller.abort()
  }, []);

  useEffect(() => {
    const controller = new AbortController()

    apiRequest<SensorReadingsResponse>('/api/sensors/readings?limit=20', {
      signal: controller.signal,
    })
      .then((data) => {
        setSensorReadings(data)
      })
      .catch((error: unknown) => {
        if (controller.signal.aborted) {
          return
        }

        console.error('Error fetching sensor readings:', error)
        setSensorReadingsError(
          error instanceof Error ? error.message : 'Unable to load sensor readings.',
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setSensorReadingsLoading(false)
        }
      })

    return () => controller.abort()
  }, [])

  useEffect(() => {
    const controller = new AbortController()

    apiRequest<HourlyAnomalyResponse>('/api/anomalies/hourly', {
      signal: controller.signal,
    })
      .then((data) => {
        setHourlyAnomalyData(data)
      })
      .catch((error: unknown) => {
        if (controller.signal.aborted) {
          return
        }

        console.error('Error fetching hourly anomalies:', error)
        setHourlyAnomalyError(
          error instanceof Error ? error.message : 'Unable to load hourly anomalies.',
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setHourlyAnomalyLoading(false)
        }
      })

    return () => controller.abort()
  }, []);

  useEffect(() => {
    const controller = new AbortController()
    apiRequest<{ daily_energy: DailyEnergy[] }>('/api/daily-energy', {
      signal: controller.signal,
    })
      .then((data) => {
        setDailyEnergy(data.daily_energy)
      })
      .catch((error: unknown) => {
        if (controller.signal.aborted) return
        console.error('Daily energy error:', error)
        setChartError(
          error instanceof Error ? error.message : 'Unable to load energy data.',
        )
      })
      .finally(() => {
        if (!controller.signal.aborted) setChartLoading(false)
      })
    return () => controller.abort()
  }, [])

  useEffect(() => {
    const controller = new AbortController()

    apiRequest<{ message: string }>('/api/test', { signal: controller.signal })
      .then((data) => {
        setApiStatus('Connected')
        setApiMessage(data.message)
      })
      .catch((error: unknown) => {
        if (controller.signal.aborted) {
          return
        }
        console.error('Backend connection check failed:', error)
        setApiStatus('Disconnected')
        setApiMessage(
          error instanceof Error ? error.message : 'Cannot connect to backend.',
        )
      })

    return () => controller.abort()
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    apiRequest<DashboardSummary>('/api/summary', { signal: controller.signal })
      .then((data) => setSummary(data))
      .catch((error: unknown) => {
        if (controller.signal.aborted) return
        console.error('Dashboard summary error:', error)
        setSummaryError(
          error instanceof Error ? error.message : 'Unable to load dashboard data.',
        )
      })
    return () => controller.abort()
  }, [])

  const runAcSetpointScenario = async () => {
    setAcScenarioLoading(true)
    setAcScenarioError('')

    try {
      const data = await apiRequest<ACSetpointScenarioResponse>(
        '/api/scenarios/ac-setpoint',
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ setpoint_c: acSetpoint }),
        },
      )
      setAcScenario(data)
    } catch (error: unknown) {
      console.error('AC setpoint simulation error:', error)
      setAcScenarioError(
        error instanceof Error ? error.message : 'Unable to run the AC simulation.',
      )
    } finally {
      setAcScenarioLoading(false)
    }
  }

  const runWaterHeaterScenario = async () => {
    const morningStartHour = Number(morningStartTime.slice(0, 2))
    const morningEndHour = Number(morningEndTime.slice(0, 2))
    const eveningStartHour = Number(eveningStartTime.slice(0, 2))
    const eveningEndHour = Number(eveningEndTime.slice(0, 2))

    if (morningStartHour >= morningEndHour || eveningStartHour >= eveningEndHour) {
      setWaterHeaterScenarioError('Each end time must be later than its start time.')
      return
    }

    setWaterHeaterScenarioLoading(true)
    setWaterHeaterScenarioError('')

    try {
      const data = await apiRequest<WaterHeaterScenarioResponse>(
        '/api/scenarios/water-heater-schedule',
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            morning_start_hour: morningStartHour,
            morning_end_hour: morningEndHour,
            evening_start_hour: eveningStartHour,
            evening_end_hour: eveningEndHour,
          }),
        },
      )
      setWaterHeaterScenario(data)
    } catch (error: unknown) {
      console.error('Water heater schedule simulation error:', error)
      setWaterHeaterScenarioError(
        error instanceof Error
          ? error.message
          : 'Unable to run the water heater simulation.',
      )
    } finally {
      setWaterHeaterScenarioLoading(false)
    }
  }

  const runScenarioComparison = async () => {
    setScenarioComparisonLoading(true)
    setScenarioComparisonError('')

    try {
      const data = await apiRequest<ScenarioComparisonResponse>(
        '/api/scenarios/comparison',
        { method: 'POST' },
      )
      setScenarioComparison(data)
    } catch (error: unknown) {
      console.error('Scenario comparison error:', error)
      setScenarioComparisonError(
        error instanceof Error ? error.message : 'Unable to compare scenarios.',
      )
    } finally {
      setScenarioComparisonLoading(false)
    }
  }

  const exportScenarioComparison = () => {
    if (!scenarioComparison) return

    const csv = scenarioComparisonToCsv(scenarioComparison.scenarios)
    const file = new Blob([csv], { type: 'text/csv;charset=utf-8' })
    const downloadUrl = URL.createObjectURL(file)
    const link = document.createElement('a')
    link.href = downloadUrl
    link.download = 'smart-home-scenario-comparison.csv'
    link.click()
    window.setTimeout(() => URL.revokeObjectURL(downloadUrl), 0)
  }

  const statusClass =
    apiStatus === 'Connected'
      ? 'connected'
      : apiStatus === 'Disconnected'
        ? 'disconnected'
        : 'checking'
  const selectedApplianceDetails =
    applianceDetails.find((item) => item.appliance === selectedAppliance) ??
    applianceDetails[0] ??
    null
  const totalApplianceEnergy = applianceEnergy.reduce(
    (total, appliance) => total + appliance.energy_kwh,
    0,
  )
  const applianceEnergyShare =
    totalApplianceEnergy > 0
      ? applianceEnergy.map((appliance) => ({
          ...appliance,
          share_pct: (appliance.energy_kwh / totalApplianceEnergy) * 100,
        }))
      : []
  const bestComparisonScenario =
    scenarioComparison?.scenarios.reduce<ScenarioComparisonItem | null>(
      (best, scenario) =>
        !best || scenario.total_energy_kwh < best.total_energy_kwh
          ? scenario
          : best,
      null,
    ) ?? null
  const baselineComparisonScenario =
    scenarioComparison?.scenarios.find((scenario) => scenario.is_baseline) ?? null

  return (
    <div className="dashboard">

      {/* Sidebar */}
      <aside className="sidebar">
        <h2>
          <img src="/logo.svg" alt="EnerDome Logo" className="logo" />
          EnerDome
        </h2>
        <p className="subtitle">Digital Home</p>

        <nav aria-label="Dashboard sections">
          <a
            href="#dashboard"
            className={activeSection === 'dashboard' ? 'active' : ''}
            onClick={() => setActiveSection('dashboard')}
          >
            EnerDome
          </a>
          <a
            href="#energy-analytics"
            className={activeSection === 'energy-analytics' ? 'active' : ''}
            onClick={() => setActiveSection('energy-analytics')}
          >
            Energy Analytics
          </a>
          <a
            href="#appliances"
            className={activeSection === 'appliances' ? 'active' : ''}
            onClick={() => setActiveSection('appliances')}
          >
            Appliances
          </a>
          <a
            href="#temperature"
            className={activeSection === 'temperature' ? 'active' : ''}
            onClick={() => setActiveSection('temperature')}
          >
            Temperature
          </a>
          <a
            href="#sensor-readings"
            className={activeSection === 'sensor-readings' ? 'active' : ''}
            onClick={() => setActiveSection('sensor-readings')}
          >
            Live Sensors
          </a>
          <a
            href="#anomaly-detection"
            className={activeSection === 'anomaly-detection' ? 'active' : ''}
            onClick={() => setActiveSection('anomaly-detection')}
          >
            Anomaly Detection
          </a>
          <a
            href="#scenarios"
            className={activeSection === 'scenarios' ? 'active' : ''}
            onClick={() => setActiveSection('scenarios')}
          >
            Scenarios
          </a>
        </nav>
      </aside>

      {/* Main Content */}
      <main className="main-content" id="dashboard">

        <header className="topbar">
          <div>
            <h1>EnerDome</h1>
            <p>Smart Home Energy Monitoring System</p>
          </div>

                    <div className="status" role="status" aria-live="polite">
                      <span className={`status-dot ${statusClass}`}></span>
                      Backend {apiStatus}
                    </div>
        </header>

        {/* KPI Cards */}

        <section className="kpi-grid">

          <div className="card">
            <p>Total Energy</p>
            <h2>
              {summary ? `${summary.total_energy_kwh} kWh` : 'Loading...'}
            </h2>
            <span>Last 30 days</span>
          </div>

          <div className="card">
            <p>Electricity Cost</p>
            <h2>
              {summary
                ? `₹${summary.estimated_cost.toLocaleString('en-IN')}`
                : 'Loading...'}
            </h2>
            <span>Estimated cost</span>
          </div>

          <div className="card">
            <p>Peak Demand</p>
            <h2>
              {summary ? `${summary.peak_demand_kw} kW` : 'Loading...'}
            </h2>
            <span>Maximum power</span>
          </div>

          <div className="card">
            <p>Indoor Temperature</p>
            <h2>
              {summary
                ? `${summary.average_indoor_temperature} °C`
                : 'Loading...'}
            </h2>
            <span>Average temperature</span>
          </div>

        </section>

        {summaryError && (
          <p className="api-message">{summaryError}</p>
        )}


        {/* Dashboard Sections */}
        <section className="content-grid">

          <div className="panel" id="energy-analytics">
            <h3>Energy Consumption</h3>
            <p>Daily household energy consumption</p>

          <div className="daily-energy-chart">

            {chartLoading ? (
              <p>Loading energy data...</p>
            ) : chartError ? (
              <p className="chart-state error" role="alert">{chartError}</p>
            ) : dailyEnergy.length > 0 ? (

              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={dailyEnergy}>

                  <CartesianGrid strokeDasharray="3 3" />

                  <XAxis
                    dataKey="date"
                    tickFormatter={(date) => date.slice(5)}
                    tick={{ fontSize: 11 }}
                  />

                  <YAxis
                    tick={{ fontSize: 11 }}
                    label={{
                      value: 'Energy (kWh)',
                      angle: -90,
                      position: 'insideLeft'
                    }}
                  />

                  <Tooltip
                    formatter={(value) => [`${value} kWh`, 'Energy']}
                    labelFormatter={(date) => `Date: ${date}`}
                  />

                  <Line
                    type="monotone"
                    dataKey="energy_kwh"
                    stroke="#536b79"
                    strokeWidth={2.5}
                    dot={false}
                    activeDot={{ r: 5 }}
                  />

                </LineChart>
              </ResponsiveContainer>

            ) : (
              <p>No energy data available.</p>
            )}

          </div>

          </div>

          <div className="panel" id="appliances">
            <h3>Hourly Power Consumption</h3>
            <p>Average household load across the day</p>

            <div className="hourly-power-chart">
              {hourlyLoading ? (
                <p>Loading hourly data...</p>
              ) : hourlyUsageError ? (
                <p className="chart-state error" role="alert">{hourlyUsageError}</p>
              ) : hourlyUsage.length === 0 ? (
                <p className="chart-state">No hourly usage data is available.</p>
              ) : (
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart
                    data={hourlyUsage}
                    margin={{ top: 8, right: 12, bottom: 8, left: 12 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" />

                    <XAxis
                      dataKey="hour"
                      tick={{ fontSize: 11 }}
                      height={44}
                      label={{
                        value: 'Hour',
                        position: 'insideBottom',
                        offset: -8,
                        style: { fill: '#68747b', fontSize: 12 },
                      }}
                    />

                    <YAxis
                      tick={{ fontSize: 11 }}
                      width={62}
                      label={{
                        value: 'Average power (kW)',
                        angle: -90,
                        position: 'insideLeft',
                        offset: 8,
                        style: { fill: '#68747b', fontSize: 12 },
                      }}
                    />

                    <Tooltip />

                    <Line
                      type="monotone"
                      dataKey="average_power_kw"
                      name="Average Power"
                      stroke="#687b62"
                      strokeWidth={2}
                      dot={true}
                    />
                  </LineChart>
                </ResponsiveContainer>
              )}
            </div>
          </div>

          <div className="panel">
            <h3>Appliance Overview</h3>
            <p>Energy consumption by appliance</p>

            <div className="appliance-overview-chart">

              {applianceEnergyLoading ? (
                <p className="chart-state">Loading appliance data...</p>
              ) : applianceEnergyError ? (
                <p className="chart-state error" role="alert">{applianceEnergyError}</p>
              ) : applianceEnergy.length > 0 ? (

                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={applianceEnergy}
                    layout="vertical"
                    margin={{ left: 15, right: 25 }}
                  >

                    <CartesianGrid strokeDasharray="3 3" />

                    <XAxis
                      type="number"
                      tick={{ fontSize: 11 }}
                    />

                    <YAxis
                      type="category"
                      dataKey="appliance"
                      width={125}
                      tick={{ fontSize: 11 }}
                    />

                    <Tooltip
                      formatter={(value) => [`${value} kWh`, 'Energy']}
                    />

                    <Legend />

                    <Bar
                      dataKey="energy_kwh"
                      name="Energy Consumption"
                      fill="#718596"
                      radius={[0, 5, 5, 0]}
                    />

                  </BarChart>
                </ResponsiveContainer>

              ) : (
                <p className="chart-state">No appliance energy data is available.</p>
              )}

            </div>

          </div>

          <div className="panel appliance-share-panel">
            <h3>Appliance Energy Share</h3>
            <p>Contribution to total household energy</p>

            <div className="appliance-share-chart">
              {applianceEnergyLoading ? (
                <p className="chart-state">Loading appliance data...</p>
              ) : applianceEnergyError ? (
                <p className="chart-state error" role="alert">{applianceEnergyError}</p>
              ) : applianceEnergyShare.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={applianceEnergyShare}
                      dataKey="share_pct"
                      nameKey="appliance"
                      cx="50%"
                      cy="42%"
                      outerRadius={88}
                      paddingAngle={1}
                    >
                      {applianceEnergyShare.map((appliance, index) => (
                        <Cell
                          key={appliance.appliance}
                          fill={applianceShareColors[index % applianceShareColors.length]}
                        />
                      ))}
                    </Pie>
                    <Tooltip
                      formatter={(value) => [
                        `${Number(value).toFixed(1)}%`,
                        'Energy share',
                      ]}
                    />
                    <Legend
                      layout="horizontal"
                      verticalAlign="bottom"
                      align="center"
                      wrapperStyle={{ fontSize: 11 }}
                    />
                  </PieChart>
                </ResponsiveContainer>
              ) : (
                <p className="chart-state">No appliance energy data is available.</p>
              )}
            </div>
          </div>

          <div className="panel appliance-details-panel">
            <div className="appliance-details-heading">
              <div>
                <h3>Appliance Details</h3>
                <p>Energy, operating time, rating and daily trend</p>
              </div>
              {!applianceDetailsLoading && applianceDetails.length > 0 && (
                <label className="appliance-select-label" htmlFor="appliance-select">
                  Select appliance
                  <select
                    id="appliance-select"
                    value={selectedAppliance}
                    onChange={(event) => setSelectedAppliance(event.target.value)}
                  >
                    {applianceDetails.map((appliance) => (
                      <option key={appliance.appliance} value={appliance.appliance}>
                        {appliance.appliance}
                      </option>
                    ))}
                  </select>
                </label>
              )}
            </div>

            {applianceDetailsLoading ? (
              <p className="appliance-details-state">Loading appliance details...</p>
            ) : applianceDetailsError ? (
              <p className="appliance-details-state error" role="alert">
                {applianceDetailsError}
              </p>
            ) : applianceDetails.length === 0 ? (
              <p className="appliance-details-state">
                No appliance readings are available.
              </p>
            ) : selectedApplianceDetails ? (
              <>
                <p className="appliance-data-note">
                  Simulated data across {applianceSimulationDays} recorded days.
                </p>

                <div className="appliance-detail-metrics">
                  <div>
                    <span>Total energy</span>
                    <strong>{selectedApplianceDetails.total_energy_kwh.toFixed(2)} kWh</strong>
                  </div>
                  <div>
                    <span>Energy contribution</span>
                    <strong>{selectedApplianceDetails.energy_contribution_pct.toFixed(2)}%</strong>
                  </div>
                  <div>
                    <span>Operating hours</span>
                    <strong>{selectedApplianceDetails.operating_hours.toFixed(2)} h</strong>
                  </div>
                  <div>
                    <span>Average daily energy</span>
                    <strong>{selectedApplianceDetails.average_daily_energy_kwh.toFixed(2)} kWh</strong>
                  </div>
                  <div>
                    <span>Power rating</span>
                    <strong>
                      {selectedApplianceDetails.power_rating_w === null
                        ? 'Not configured'
                        : `${selectedApplianceDetails.power_rating_w} W`}
                    </strong>
                  </div>
                </div>

                <h4 className="appliance-trend-title">Daily energy trend</h4>
                <div className="appliance-trend-chart">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={selectedApplianceDetails.daily_trend}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis
                        dataKey="date"
                        tickFormatter={(date) => date.slice(5)}
                        tick={{ fontSize: 11 }}
                      />
                      <YAxis
                        tick={{ fontSize: 11 }}
                        label={{
                          value: 'Energy (kWh)',
                          angle: -90,
                          position: 'insideLeft',
                        }}
                      />
                      <Tooltip
                        formatter={(value) => [`${value} kWh`, 'Energy']}
                        labelFormatter={(date) => `Date: ${date}`}
                      />
                      <Line
                        type="monotone"
                        dataKey="energy_kwh"
                        name="Daily Energy"
                        stroke="#536b79"
                        strokeWidth={2}
                        dot={false}
                      />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </>
            ) : null}
          </div>

          <div className="panel ac-control-panel" id="scenarios">
            <h3>Interactive AC Setpoint</h3>
            <p>Run a digital twin simulation to compare setpoints with the 24°C baseline.</p>
            <p className="scenario-simulation-note">
              Results are simulated, not actual sensor measurements. The baseline database is not changed.
            </p>

            <div className="ac-setpoint-control">
              <label htmlFor="ac-setpoint">
                AC setpoint: <strong>{acSetpoint}°C</strong>
              </label>
              <input
                id="ac-setpoint"
                type="range"
                min="18"
                max="30"
                step="1"
                value={acSetpoint}
                onChange={(event) => setAcSetpoint(Number(event.target.value))}
              />
              <div className="ac-setpoint-range">
                <span>18°C</span>
                <span>30°C</span>
              </div>
              <button
                className="scenario-run-button"
                type="button"
                onClick={runAcSetpointScenario}
                disabled={acScenarioLoading}
              >
                {acScenarioLoading ? 'Running simulation...' : 'Run simulation'}
              </button>
            </div>

            {acScenarioError && (
              <p className="scenario-error" role="alert">
                {acScenarioError}
              </p>
            )}

            {acScenario && (
              <>
                <div className="ac-scenario-comparison">
                  <div className="scenario-summary-card">
                    <h4>Baseline · 24°C</h4>
                    <dl className="scenario-metrics">
                      <div><dt>Total energy</dt><dd>{acScenario.baseline.total_energy_kwh.toFixed(2)} kWh</dd></div>
                      <div><dt>AC energy</dt><dd>{acScenario.baseline.ac_energy_kwh.toFixed(2)} kWh</dd></div>
                      <div><dt>Estimated cost</dt><dd>₹{acScenario.baseline.estimated_cost.toFixed(2)}</dd></div>
                      <div><dt>Average indoor temperature</dt><dd>{acScenario.baseline.average_indoor_temperature_c.toFixed(2)}°C</dd></div>
                    </dl>
                  </div>

                  <div className="scenario-summary-card selected">
                    <h4>Selected · {acScenario.selected_setpoint_c}°C</h4>
                    <dl className="scenario-metrics">
                      <div><dt>Total energy</dt><dd>{acScenario.selected.total_energy_kwh.toFixed(2)} kWh</dd></div>
                      <div><dt>AC energy</dt><dd>{acScenario.selected.ac_energy_kwh.toFixed(2)} kWh</dd></div>
                      <div><dt>Estimated cost</dt><dd>₹{acScenario.selected.estimated_cost.toFixed(2)}</dd></div>
                      <div><dt>Average indoor temperature</dt><dd>{acScenario.selected.average_indoor_temperature_c.toFixed(2)}°C</dd></div>
                    </dl>
                  </div>
                </div>

                <div className="scenario-difference">
                  <strong>
                    {acScenario.comparison.energy_savings_pct >= 0
                      ? `${acScenario.comparison.energy_savings_pct.toFixed(2)}% energy savings`
                      : `${Math.abs(acScenario.comparison.energy_savings_pct).toFixed(2)}% energy increase`}
                  </strong>
                  <span>
                    Energy change: {acScenario.comparison.energy_change_kwh > 0 ? '+' : ''}
                    {acScenario.comparison.energy_change_kwh.toFixed(2)} kWh
                  </span>
                  <span>
                    Cost change: {acScenario.comparison.cost_change > 0
                      ? '+'
                      : acScenario.comparison.cost_change < 0
                        ? '-'
                        : ''}
                    ₹{Math.abs(acScenario.comparison.cost_change).toFixed(2)}
                  </span>
                  <span>
                    Average temperature change: {acScenario.comparison.average_temperature_change_c > 0 ? '+' : ''}
                    {acScenario.comparison.average_temperature_change_c.toFixed(2)}°C
                  </span>
                </div>
              </>
            )}
          </div>

          <div className="panel water-heater-schedule-panel">
            <h3>Water Heater Schedule Experiment</h3>
            <p>Compare a proposed schedule with the baseline simulation.</p>
            <p className="scenario-simulation-note">
              Simulated results only; the database and baseline readings remain unchanged.
              Schedule controls use whole-hour intervals.
            </p>

            <div className="water-heater-schedule-controls">
              <label>
                Morning start
                <input
                  type="time"
                  step="3600"
                  value={morningStartTime}
                  onChange={(event) => setMorningStartTime(event.target.value)}
                />
              </label>
              <label>
                Morning end
                <input
                  type="time"
                  step="3600"
                  value={morningEndTime}
                  onChange={(event) => setMorningEndTime(event.target.value)}
                />
              </label>
              <label>
                Evening start
                <input
                  type="time"
                  step="3600"
                  value={eveningStartTime}
                  onChange={(event) => setEveningStartTime(event.target.value)}
                />
              </label>
              <label>
                Evening end
                <input
                  type="time"
                  step="3600"
                  value={eveningEndTime}
                  onChange={(event) => setEveningEndTime(event.target.value)}
                />
              </label>
              <button
                className="scenario-run-button"
                type="button"
                onClick={runWaterHeaterScenario}
                disabled={waterHeaterScenarioLoading}
              >
                {waterHeaterScenarioLoading ? 'Running simulation...' : 'Compare schedule'}
              </button>
            </div>

            {waterHeaterScenarioError && (
              <p className="scenario-error" role="alert">
                {waterHeaterScenarioError}
              </p>
            )}

            {waterHeaterScenario && (
              <>
                <div className="ac-scenario-comparison">
                  <div className="scenario-summary-card">
                    <h4>Baseline · 06:00–08:00 and 19:00–21:00</h4>
                    <dl className="scenario-metrics">
                      <div><dt>Total energy</dt><dd>{waterHeaterScenario.baseline.total_energy_kwh.toFixed(2)} kWh</dd></div>
                      <div><dt>Water heater energy</dt><dd>{waterHeaterScenario.baseline.water_heater_energy_kwh.toFixed(2)} kWh</dd></div>
                      <div><dt>Peak demand</dt><dd>{waterHeaterScenario.baseline.peak_demand_kw.toFixed(2)} kW</dd></div>
                      <div><dt>Estimated cost</dt><dd>₹{waterHeaterScenario.baseline.estimated_cost.toFixed(2)}</dd></div>
                    </dl>
                  </div>

                  <div className="scenario-summary-card selected">
                    <h4>
                      Selected · {morningStartTime}–{morningEndTime} and {eveningStartTime}–{eveningEndTime}
                    </h4>
                    <dl className="scenario-metrics">
                      <div><dt>Total energy</dt><dd>{waterHeaterScenario.selected.total_energy_kwh.toFixed(2)} kWh</dd></div>
                      <div><dt>Water heater energy</dt><dd>{waterHeaterScenario.selected.water_heater_energy_kwh.toFixed(2)} kWh</dd></div>
                      <div><dt>Peak demand</dt><dd>{waterHeaterScenario.selected.peak_demand_kw.toFixed(2)} kW</dd></div>
                      <div><dt>Estimated cost</dt><dd>₹{waterHeaterScenario.selected.estimated_cost.toFixed(2)}</dd></div>
                    </dl>
                  </div>
                </div>

                <div className="scenario-difference">
                  <span>
                    Water heater energy change: {waterHeaterScenario.comparison.water_heater_energy_change_kwh > 0 ? '+' : ''}
                    {waterHeaterScenario.comparison.water_heater_energy_change_kwh.toFixed(2)} kWh
                  </span>
                  <span>
                    Peak demand change: {waterHeaterScenario.comparison.peak_demand_change_kw > 0 ? '+' : ''}
                    {waterHeaterScenario.comparison.peak_demand_change_kw.toFixed(2)} kW
                  </span>
                  <span>
                    Cost change: {waterHeaterScenario.comparison.cost_change > 0
                      ? '+'
                      : waterHeaterScenario.comparison.cost_change < 0
                        ? '-'
                        : ''}
                    ₹{Math.abs(waterHeaterScenario.comparison.cost_change).toFixed(2)}
                  </span>
                </div>
              </>
            )}
          </div>

          <div className="panel scenario-comparison-panel">
            <h3>Scenario Comparison Dashboard</h3>
            <p>Compare the baseline with AC setpoints and water heater schedules.</p>
            <p className="scenario-simulation-note">
              All results are generated simulations; saved baseline readings are not modified.
            </p>

            <div className="scenario-actions">
              <button
                className="scenario-run-button comparison-run-button"
                type="button"
                onClick={runScenarioComparison}
                disabled={scenarioComparisonLoading}
              >
                {scenarioComparisonLoading ? 'Comparing scenarios...' : 'Run comparison'}
              </button>
              {scenarioComparison && scenarioComparison.scenarios.length > 0 && (
                <button
                  className="scenario-export-button"
                  type="button"
                  onClick={exportScenarioComparison}
                >
                  Export CSV
                </button>
              )}
            </div>

            {scenarioComparisonError && (
              <p className="scenario-error" role="alert">
                {scenarioComparisonError}
              </p>
            )}

            {scenarioComparisonLoading && (
              <p className="appliance-details-state" role="status">
                Running five simulations. This may take a few seconds...
              </p>
            )}

            {scenarioComparison && scenarioComparison.scenarios.length === 0 && (
              <p className="appliance-details-state">
                No scenario results are available.
              </p>
            )}

            {scenarioComparison && scenarioComparison.scenarios.length > 0 && (
              <>
                <div className="scenario-comparison-kpis">
                  <div>
                    <span>Scenarios compared</span>
                    <strong>{scenarioComparison.scenarios.length}</strong>
                  </div>
                  <div>
                    <span>Baseline energy</span>
                    <strong>
                      {baselineComparisonScenario?.total_energy_kwh.toFixed(2) ?? '—'} kWh
                    </strong>
                  </div>
                  <div>
                    <span>Lowest-energy scenario</span>
                    <strong>{bestComparisonScenario?.name ?? '—'}</strong>
                  </div>
                  <div>
                    <span>Energy savings vs baseline</span>
                    <strong>
                      {bestComparisonScenario?.energy_savings_pct.toFixed(2) ?? '—'}%
                    </strong>
                  </div>
                </div>

                <h4 className="scenario-comparison-title">Total energy by scenario</h4>
                <div className="scenario-comparison-chart">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={scenarioComparison.scenarios}
                      layout="vertical"
                      margin={{ top: 10, right: 20, left: 10, bottom: 10 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis
                        type="number"
                        label={{
                          value: 'Energy (kWh)',
                          position: 'insideBottom',
                          offset: -5,
                        }}
                      />
                      <YAxis
                        type="category"
                        dataKey="name"
                        width={145}
                        tick={{ fontSize: 10 }}
                      />
                      <Tooltip
                        formatter={(value) => [`${value} kWh`, 'Total energy']}
                      />
                      <Bar
                        dataKey="total_energy_kwh"
                        name="Total energy"
                        fill="#64748b"
                        radius={[5, 5, 0, 0]}
                      />
                    </BarChart>
                  </ResponsiveContainer>
                </div>

                <h4 className="scenario-comparison-title">Scenario metrics</h4>
                <div className="scenario-table-wrapper">
                  <table className="scenario-table">
                    <thead>
                      <tr>
                        <th>Scenario</th>
                        <th>AC setpoint</th>
                        <th>Water heater schedule</th>
                        <th>Total energy</th>
                        <th>AC energy</th>
                        <th>Heater energy</th>
                        <th>Peak demand</th>
                        <th>Avg. indoor temp</th>
                        <th>Estimated cost</th>
                        <th>Savings</th>
                      </tr>
                    </thead>
                    <tbody>
                      {scenarioComparison.scenarios.map((scenario) => (
                        <tr key={scenario.name}>
                          <th scope="row">
                            {scenario.name}
                            {scenario.is_baseline ? ' (baseline)' : ''}
                          </th>
                          <td>{scenario.ac_setpoint_c}°C</td>
                          <td>{scenario.water_heater_schedule}</td>
                          <td>{scenario.total_energy_kwh.toFixed(2)} kWh</td>
                          <td>{scenario.ac_energy_kwh.toFixed(2)} kWh</td>
                          <td>{scenario.water_heater_energy_kwh.toFixed(2)} kWh</td>
                          <td>{scenario.peak_demand_kw.toFixed(2)} kW</td>
                          <td>{scenario.average_indoor_temperature_c.toFixed(2)}°C</td>
                          <td>₹{scenario.estimated_cost.toFixed(2)}</td>
                          <td>{scenario.energy_savings_pct.toFixed(2)}%</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </>
            )}
          </div>

          <div className="panel temperature-panel" id="temperature">
            <h3>Temperature Monitoring</h3>
            <p>Indoor and outdoor readings. Drag the selector below to focus on a date range.</p>
            <div className="chart-container">
              {temperatureLoading ? (
                <p>Loading temperature data...</p>
              ) : temperatureError ? (
                <p className="chart-state error" role="alert">{temperatureError}</p>
              ) : temperatureData.length === 0 ? (
                <p className="chart-state">No temperature data is available.</p>
              ) : (
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={temperatureData}>
                    <CartesianGrid strokeDasharray="3 3" />

                    <XAxis
                      dataKey="timestamp"
                      tickFormatter={(value) => value.slice(5, 16).replace('T', ' ')}
                      interval="preserveStartEnd"
                      minTickGap={32}
                    />

                    <YAxis
                      domain={["auto", "auto"]}
                      label={{
                        value: "Temperature (°C)",
                        angle: -90,
                        position: "insideLeft",
                      }}
                    />

                    <Tooltip />

                    <Legend />

                    <Line
                      type="monotone"
                      dataKey="indoor_temp"
                      name="Indoor Temperature"
                      stroke="#536b79"
                      dot={false}
                      strokeWidth={2}
                    />

                    <Line
                      type="monotone"
                      dataKey="outdoor_temp"
                      name="Outdoor Temperature"
                      stroke="#b77c5d"
                      dot={false}
                      strokeWidth={2}
                    />
                    <Brush
                      dataKey="timestamp"
                      height={22}
                      travellerWidth={10}
                      stroke="#536b79"
                      fill="#edf1f2"
                    />
                  </LineChart>
                </ResponsiveContainer>
              )}
            </div>
          </div>

          <section
            className="panel sensor-readings-panel"
            id="sensor-readings"
            aria-labelledby="sensor-readings-heading"
          >
            <h3 id="sensor-readings-heading">Live Sensor Readings</h3>
            <p>
              Actual MQTT measurements are shown separately from simulated
              baseline data.
            </p>

            {sensorReadingsLoading ? (
              <p className="sensor-readings-state" role="status">
                Loading sensor readings...
              </p>
            ) : sensorReadingsError ? (
              <p className="sensor-readings-state error" role="alert">
                {sensorReadingsError}
              </p>
            ) : sensorReadings === null ? (
              <p className="sensor-readings-state error" role="alert">
                Sensor readings are unavailable.
              </p>
            ) : sensorReadings.readings.length === 0 ? (
              <p className="sensor-readings-state" role="status">
                No live sensor readings received yet. The MQTT collector is
                optional and does not change the simulation baseline.
              </p>
            ) : (
              <>
                <p className="sensor-readings-count">
                  {sensorReadings.total_readings}{' '}
                  {sensorReadings.total_readings === 1 ? 'reading' : 'readings'}{' '}
                  stored; showing the latest {sensorReadings.readings.length}.
                </p>
                <div className="sensor-readings-table-wrapper">
                  <table className="sensor-readings-table">
                    <caption>Latest readings received from MQTT devices</caption>
                    <thead>
                      <tr>
                        <th scope="col">Device</th>
                        <th scope="col">Appliance / entity</th>
                        <th scope="col">Measurement</th>
                        <th scope="col">Value</th>
                        <th scope="col">Received timestamp</th>
                        <th scope="col">MQTT topic</th>
                      </tr>
                    </thead>
                    <tbody>
                      {sensorReadings.readings.map((reading) => (
                        <tr
                          key={`${reading.device_id}-${reading.metric}-${reading.timestamp}`}
                        >
                          <td>{reading.device_id}</td>
                          <td>{reading.entity}</td>
                          <td>{reading.metric}</td>
                          <td>
                            {reading.value.toLocaleString(undefined, {
                              maximumFractionDigits: 3,
                            })}{' '}
                            {reading.unit}
                          </td>
                          <td>
                            <time dateTime={reading.timestamp}>
                              {new Date(reading.timestamp).toLocaleString()}
                            </time>
                          </td>
                          <td>{reading.source_topic}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </>
            )}
          </section>

          <div className="chart-panel anomaly-panel" id="anomaly-detection">
            <h2>Daily Anomaly Alerts</h2>

            {anomalyLoading ? (
              <p>Checking for anomalies...</p>
            ) : anomalyError ? (
              <p className="anomaly-state error" role="alert">{anomalyError}</p>
            ) : anomalyData === null ? (
              <p>Unable to load anomaly data.</p>
            ) : (
              <>
                <div className="anomaly-summary">
                  <h3>{anomalyData.anomaly_count} Anomalies Detected</h3>
                  <p>
                    Average Daily Energy: {anomalyData.average_energy_kwh} kWh
                  </p>
                  <p>
                    Detection Threshold: {anomalyData.threshold_kwh} kWh
                  </p>
                  <p>
                    Rule: {anomalyData.detection_method}; based on{' '}
                    {anomalyData.baseline_sample_count} daily readings.
                  </p>
                </div>

                {anomalyData.anomalies.length === 0 ? (
                  <p>No unusual energy consumption detected.</p>
                ) : (
                  anomalyData.anomalies.map((anomaly) => (
                    <div className="anomaly-item" key={anomaly.date}>
                      <div>
                        <strong>High Energy Consumption</strong>
                        <p>{anomaly.date}</p>
                      </div>
                      <span>{anomaly.energy_kwh} kWh</span>
                    </div>
                  ))
                )}
              </>
            )}
          </div>

          <div className="panel appliance-anomaly-panel">
            <h3>Appliance Anomaly Alerts</h3>
            <p>Appliances with unusually high daily energy consumption</p>

            {applianceAnomalyLoading ? (
              <p className="anomaly-state">Loading appliance anomalies...</p>
            ) : applianceAnomalyError ? (
              <p className="anomaly-state error" role="alert">
                {applianceAnomalyError}
              </p>
            ) : applianceAnomalyData === null ? (
              <p className="anomaly-state error" role="alert">
                Appliance anomaly data is unavailable.
              </p>
            ) : (
              <>
                <p className="anomaly-method-note">
                  Statistical outliers using {applianceAnomalyData.detection_method}.
                  Alerts indicate unusual usage, not confirmed equipment faults.
                </p>
                <div className="appliance-anomaly-summary">
                  <strong>{applianceAnomalyData.total_appliance_anomalies}</strong>
                  <span>
                    {applianceAnomalyData.total_appliance_anomalies === 1
                      ? ' anomaly detected'
                      : ' anomalies detected'}
                  </span>
                </div>

                {applianceAnomalyData.anomalies.length === 0 ? (
                  <p className="anomaly-state">
                    No unusual appliance consumption detected.
                  </p>
                ) : (
                  <div className="appliance-anomaly-list">
                    {applianceAnomalyData.anomalies.map((anomaly) => (
                      <div
                        className="appliance-anomaly-item"
                        key={`${anomaly.appliance}-${anomaly.date}`}
                      >
                        <div>
                          <strong>{anomaly.appliance}</strong>
                          <p>{anomaly.date}</p>
                        </div>
                        <div className="appliance-anomaly-values">
                          <span>{anomaly.energy_kwh.toFixed(2)} kWh</span>
                          <small>
                            Threshold: {anomaly.threshold_kwh.toFixed(2)} kWh
                          </small>
                          <small>
                            {anomaly.baseline_days}-day appliance baseline
                          </small>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </>
            )}
          </div>

          <div className="panel hourly-anomaly-panel">
            <h3>Hourly Anomaly Alerts</h3>
            <p>Unusual appliance energy use in simulated readings</p>

            {hourlyAnomalyLoading ? (
              <p className="anomaly-state">Checking for hourly anomalies...</p>
            ) : hourlyAnomalyError ? (
              <p className="anomaly-state error" role="alert">
                {hourlyAnomalyError}
              </p>
            ) : hourlyAnomalyData === null ? (
              <p className="anomaly-state error" role="alert">
                Hourly anomaly data is unavailable.
              </p>
            ) : (
              <>
                <p className="anomaly-method-note">
                  Rule: {hourlyAnomalyData.detection_method}. Alerts are statistical
                  flags, not fault confirmations.
                </p>
                <div className="hourly-anomaly-summary">
                  <strong>{hourlyAnomalyData.total_hourly_anomalies}</strong>
                  <span>
                    {hourlyAnomalyData.total_hourly_anomalies === 1
                      ? ' hourly anomaly detected'
                      : ' hourly anomalies detected'}
                  </span>
                </div>

                {hourlyAnomalyData.anomalies.length === 0 ? (
                  <p className="anomaly-state">
                    No unusual hourly appliance consumption detected.
                  </p>
                ) : (
                  <div className="hourly-anomaly-list">
                    {hourlyAnomalyData.anomalies.map((anomaly) => (
                      <div
                        className="hourly-anomaly-item"
                        key={`${anomaly.appliance}-${anomaly.date}-${anomaly.hour}`}
                      >
                        <div>
                          <strong>{anomaly.appliance}</strong>
                          <p>
                            {anomaly.date} at {anomaly.hour}
                          </p>
                        </div>
                        <div className="hourly-anomaly-values">
                          <span>{anomaly.energy_kwh.toFixed(3)} kWh</span>
                          <small>
                            Threshold: {anomaly.threshold_kwh.toFixed(3)} kWh
                          </small>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </>
            )}
          </div>

          <div className="panel">
            <h3>System Status</h3>
            <p>Digital twin monitoring</p>

            <div className="system-item">
              <span>Backend API</span>
              <strong>{apiStatus}</strong>
            </div>
            <p className="api-message">{apiMessage}</p>

            <div className="system-item">
              <span>Database</span>
              <strong>SQLite</strong>
            </div>

            <div className="system-item">
              <span>Simulation</span>
              <strong>{summary ? `${summary.simulation_days} Days` : 'Loading...'}</strong>
            </div>

            <div className="system-item">
              <span>Appliances</span>
              <strong>{summary ? summary.appliance_count : 'Loading...'}</strong>
            </div>
          </div>

        </section>

      </main>
    </div>
  )
}

export default App
