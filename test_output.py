
import pandas as pd

# Load simulation output
df = pd.read_csv("data/simulated_power.csv")

print("DATASET PREVIEW")
print("================")
print(df.head(10))

print("\nDATASET INFORMATION")
print("===================")
print("Shape:", df.shape)
print("Columns:", list(df.columns))

print("\nMISSING VALUES")
print("================")
print(df.isnull().sum())

print("\nUNIQUE APPLIANCES")
print("=================")
print(df["entity"].unique())

print("\nPOWER STATISTICS")
print("================")
print(df["value"].describe())
