import pandas as pd
import matplotlib.pyplot as plt

# Load temperature data
df = pd.read_csv("data/simulated_temperature.csv")

# Convert timestamp
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Plot temperatures
plt.figure(figsize=(14, 6))

plt.plot(
    df["timestamp"],
    df["indoor_temp_c"],
    label="Indoor Temperature",
    linewidth=1
)

plt.plot(
    df["timestamp"],
    df["outdoor_temp_c"],
    label="Outdoor Temperature",
    linewidth=1,
    alpha=0.7
)

plt.title("Smart Home Digital Twin - Temperature Analysis")
plt.xlabel("Date")
plt.ylabel("Temperature (°C)")

plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()

plt.savefig("data/temperature_analysis.png", dpi=300)

plt.show()