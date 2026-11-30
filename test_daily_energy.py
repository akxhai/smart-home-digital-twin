import pandas as pd
import matplotlib.pyplot as plt

# Load power dataset
df = pd.read_csv("data/simulated_power.csv")

# Convert timestamp
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Convert power (W) into energy (kWh)
df["energy_kwh"] = df["value"] * 0.25 / 1000

# Extract date
df["date"] = df["timestamp"].dt.date

# Calculate daily energy per appliance
daily_energy = (
    df.groupby(["date", "entity"])["energy_kwh"]
    .sum()
    .reset_index()
)

# Calculate total daily energy
total_daily = (
    daily_energy.groupby("date")["energy_kwh"]
    .sum()
)

print("\nDAILY ENERGY ANALYSIS")
print("=====================")

print("\nDaily energy statistics:")
print(total_daily.describe().round(2))

print("\nAverage daily energy by appliance:")
print(
    daily_energy.groupby("entity")["energy_kwh"]
    .mean()
    .sort_values(ascending=False)
    .round(2)
)

# Plot daily energy consumption
plt.figure(figsize=(14, 6))

plt.plot(
    total_daily.index,
    total_daily.values,
    marker="o",
    linewidth=1.5
)

plt.title("Daily Household Energy Consumption")
plt.xlabel("Date")
plt.ylabel("Energy Consumption (kWh)")
plt.xticks(rotation=45)
plt.grid(True, alpha=0.3)
plt.tight_layout()

plt.savefig("data/daily_energy_analysis.png", dpi=300)
plt.show()