
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/ac_setpoint_comparison.csv")

# Plot AC energy consumption
plt.figure(figsize=(9, 5))

plt.bar(
    df["AC Setpoint"].astype(str) + "°C",
    df["AC Energy (kWh)"]
)

plt.title("AC Energy Consumption at Different Setpoints")
plt.xlabel("AC Temperature Setpoint")
plt.ylabel("Energy Consumption (kWh)")
plt.grid(axis="y", alpha=0.3)

plt.tight_layout()
plt.savefig("data/ac_energy_comparison.png", dpi=300)
plt.show()


# Plot average indoor temperature
plt.figure(figsize=(9, 5))

plt.plot(
    df["AC Setpoint"],
    df["Average Indoor Temp (°C)"],
    marker="o"
)

plt.title("AC Setpoint vs Average Indoor Temperature")
plt.xlabel("AC Setpoint (°C)")
plt.ylabel("Average Indoor Temperature (°C)")
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig("data/ac_temperature_comparison.png", dpi=300)
plt.show()


# Plot total household energy
plt.figure(figsize=(9, 5))

plt.bar(
    df["AC Setpoint"].astype(str) + "°C",
    df["Total Energy (kWh)"]
)

plt.title("Total Household Energy at Different AC Setpoints")
plt.xlabel("AC Temperature Setpoint")
plt.ylabel("Total Energy (kWh)")
plt.grid(axis="y", alpha=0.3)

plt.tight_layout()
plt.savefig("data/total_energy_comparison.png", dpi=300)
plt.show()

print("Comparison graphs saved successfully!")
