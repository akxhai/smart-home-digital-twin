import { describe, expect, it } from 'vitest'
import { scenarioComparisonToCsv, type ScenarioExportItem } from './scenarioExport'

const scenario: ScenarioExportItem = {
  name: 'Evening, heater shift',
  is_baseline: false,
  ac_setpoint_c: 24,
  water_heater_schedule: 'Morning 06:00–08:00; evening "20:00–22:00"',
  total_energy_kwh: 750.25,
  ac_energy_kwh: 460,
  water_heater_energy_kwh: 150,
  peak_demand_kw: 4.1,
  average_indoor_temperature_c: 24.2,
  minimum_indoor_temperature_c: 22.8,
  maximum_indoor_temperature_c: 28.1,
  estimated_cost: 4501.5,
  energy_savings_pct: 1.57,
}

describe('scenarioComparisonToCsv', () => {
  it('exports all scenario metrics with a header row', () => {
    const csv = scenarioComparisonToCsv([scenario])
    const [header, row] = csv.split('\r\n')

    expect(header).toContain('"Total energy (kWh)"')
    expect(header).toContain('"Energy savings (%)"')
    expect(row).toContain('"750.25"')
    expect(row).toContain('"4501.5"')
  })

  it('escapes commas and quotes in scenario text fields', () => {
    const row = scenarioComparisonToCsv([scenario]).split('\r\n')[1]

    expect(row).toContain('"Evening, heater shift"')
    expect(row).toContain('"Morning 06:00–08:00; evening ""20:00–22:00"""')
  })
})
