import pandas as pd
import matplotlib.pyplot as plt

# Load power dataset
df = pd.read_csv("data/simulated_power.csv")

# Calculate energy in kWh
df["energy_kwh"] = df["value"] * 0.25 / 1000

# Calculate total energy per appliance
appliance_energy = (
    df.groupby("entity")["energy_kwh"]
    .sum()
    .sort_values(ascending=False)
)

print("\nTOTAL ENERGY BY APPLIANCE")
print("=========================")
print(appliance_energy.round(2))

# Create pie chart
plt.figure(figsize=(10, 8))

plt.pie(
    appliance_energy,
    labels=appliance_energy.index,
    autopct="%1.1f%%",
    startangle=140
)

plt.title("30-Day Appliance Energy Contribution")

plt.tight_layout()

plt.savefig(
    "data/appliance_energy_contribution.png",
    dpi=300
)

plt.show()