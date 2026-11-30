
import pandas as pd

df = pd.read_csv("data/simulated_temperature.csv")

print("\nTEMPERATURE DATASET VALIDATION")
print("==============================")

print("Dataset shape:", df.shape)

print("\nMissing values:")
print(df.isnull().sum())

print("\nTemperature statistics:")
print(
    df[["indoor_temp_c", "outdoor_temp_c"]]
    .describe()
    .round(2)
)

print("\nAC operating status:")

print(
    "AC ON intervals:",
    (df["ac_power_w"] > 0).sum()
)

print(
    "AC OFF intervals:",
    (df["ac_power_w"] == 0).sum()
)

print("\nFirst 10 records:")
print(df.head(10))

print("\nLast 10 records:")
print(df.tail(10))
