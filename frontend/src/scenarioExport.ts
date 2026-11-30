export interface ScenarioExportItem {
  name: string
  is_baseline: boolean
  ac_setpoint_c: number
  water_heater_schedule: string
  total_energy_kwh: number
  ac_energy_kwh: number
  water_heater_energy_kwh: number
  peak_demand_kw: number
  average_indoor_temperature_c: number
  minimum_indoor_temperature_c: number
  maximum_indoor_temperature_c: number
  estimated_cost: number
  energy_savings_pct: number
}

const columns: Array<[string, keyof ScenarioExportItem]> = [
  ['Scenario', 'name'],
  ['Baseline', 'is_baseline'],
  ['AC setpoint (°C)', 'ac_setpoint_c'],
  ['Water heater schedule', 'water_heater_schedule'],
  ['Total energy (kWh)', 'total_energy_kwh'],
  ['AC energy (kWh)', 'ac_energy_kwh'],
  ['Water heater energy (kWh)', 'water_heater_energy_kwh'],
  ['Peak demand (kW)', 'peak_demand_kw'],
  ['Average indoor temperature (°C)', 'average_indoor_temperature_c'],
  ['Minimum indoor temperature (°C)', 'minimum_indoor_temperature_c'],
  ['Maximum indoor temperature (°C)', 'maximum_indoor_temperature_c'],
  ['Estimated cost (INR)', 'estimated_cost'],
  ['Energy savings (%)', 'energy_savings_pct'],
]

function escapeCsvCell(value: string | number | boolean): string {
  const text = String(value)
  return `"${text.replaceAll('"', '""')}"`
}

export function scenarioComparisonToCsv(
  scenarios: readonly ScenarioExportItem[],
): string {
  const header = columns.map(([label]) => escapeCsvCell(label)).join(',')
  const rows = scenarios.map((scenario) =>
    columns
      .map(([, key]) => escapeCsvCell(scenario[key]))
      .join(','),
  )

  return [header, ...rows].join('\r\n')
}
