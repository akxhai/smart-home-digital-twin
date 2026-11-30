
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/daily_thermal.csv")

plt.figure(figsize=(12, 5))

plt.plot(
    df["hour"] + (df.index % 4) * 0.25,
    df["indoor_temp"],
    label="Indoor Temperature"
)

plt.plot(
    df["hour"] + (df.index % 4) * 0.25,
    df["outdoor_temp"],
    label="Outdoor Temperature",
    linestyle="--"
)

plt.axhline(
    y=24,
    linestyle=":",
    label="AC Setpoint (24°C)"
)

plt.xlabel("Time (Hours)")
plt.ylabel("Temperature (°C)")
plt.title("24-Hour Smart Home Thermal Simulation")

plt.xticks(range(0, 25, 2))
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig("data/thermal_graph.png")
plt.show()

print("Graph saved: data/thermal_graph.png")
