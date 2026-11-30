
import pandas as pd

from simulator.thermal_model import simulate_house_temperature

# Initial conditions
indoor_temp = 28.0
interval_hours = 0.25

records = []

# Simulate 24 hours
for step in range(96):

    hour = step // 4

    # Simple outdoor temperature pattern
    if 6 <= hour < 12:
        outdoor_temp = 32.0
    elif 12 <= hour < 18:
        outdoor_temp = 35.0
    elif 18 <= hour < 22:
        outdoor_temp = 30.0
    else:
        outdoor_temp = 27.0

    # Occupancy
    if 9 <= hour < 18:
        occupants = 0
    else:
        occupants = 4

    # Simple appliance power assumption
    appliance_power = 1000 if occupants > 0 else 200

    # AC operates during evening hours
    ac_power = 1500 if 18 <= hour < 23 else 0

    # Update temperature
    indoor_temp = simulate_house_temperature(
        indoor_temp=indoor_temp,
        outdoor_temp=outdoor_temp,
        occupants=occupants,
        appliance_power_w=appliance_power,
        ac_power_w=ac_power,
        interval_hours=interval_hours
    )

    records.append({
        "hour": hour,
        "outdoor_temp": outdoor_temp,
        "indoor_temp": indoor_temp,
        "occupants": occupants,
        "appliance_power": appliance_power,
        "ac_power": ac_power
    })

# Convert to DataFrame
df = pd.DataFrame(records)

# Save results
df.to_csv("data/daily_thermal.csv", index=False)

print("\n24-HOUR THERMAL SIMULATION")
print("==========================")

print("Initial temperature: 28.0 °C")
print("Final temperature:", round(indoor_temp, 2), "°C")

print("\nTemperature statistics:")
print(df["indoor_temp"].describe().round(2))

print("\nHourly temperature:")
print(
    df.groupby("hour")["indoor_temp"]
    .last()
    .round(2)
)

print("\nCSV saved: data/daily_thermal.csv")
