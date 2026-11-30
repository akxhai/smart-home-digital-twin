
import pandas as pd

df = pd.read_csv("data/simulated_power.csv")

# Count ON and OFF intervals for each appliance
activity = df.groupby("entity").agg(
    ON_Intervals=("value", lambda x: (x > 0).sum()),
    OFF_Intervals=("value", lambda x: (x == 0).sum()),
    Average_Power=("value", "mean"),
    Maximum_Power=("value", "max")
)

# Calculate operating hours
activity["Operating_Hours"] = (
    activity["ON_Intervals"] * 15 / 60
)

print("\nAPPLIANCE ACTIVITY ANALYSIS")
print("===========================")
print(activity.round(2))

# Check washing machine
print("\nWASHING MACHINE CHECK")
print("=====================")

washing = df[df["entity"] == "Washing Machine"]

print("Total ON intervals:", (washing["value"] > 0).sum())
print("Total energy (kWh):",
      washing["value"].sum() * 0.25 / 1000)


# Check air conditioner
# Extract AC records
ac = df[df["entity"] == "Air Conditioner"].copy()

# Calculate ON and OFF intervals
on_intervals = (ac["value"] > 0).sum()
off_intervals = (ac["value"] == 0).sum()

# Calculate operating hours
operating_hours = on_intervals * 15 / 60

# Calculate AC energy
energy = ac["value"].sum() * 0.25 / 1000

# Calculate operating percentage
total_hours = len(ac) * 0.25
operating_percentage = (
    operating_hours / total_hours
) * 100

print("\nAIR CONDITIONER ANALYSIS")
print("========================")
print("Total intervals:", len(ac))
print("ON intervals:", on_intervals)
print("OFF intervals:", off_intervals)
print("Operating hours:", round(operating_hours, 2))
print("Operating percentage:", round(operating_percentage, 2), "%")
print("Energy consumption:", round(energy, 2), "kWh")

# Daily AC energy consumption
ac["date"] = pd.to_datetime(ac["timestamp"]).dt.date

daily_energy = (
    ac.groupby("date")["value"].sum() * 0.25 / 1000
)

print("\nDAILY AC ENERGY")
print("================")
print(daily_energy.describe().round(2))
