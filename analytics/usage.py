import pandas as pd
import sqlite3
import matplotlib.pyplot as plt

def load_appliance_data():
    connection = sqlite3.connect("data/digital_twin.db")

    query = """
        SELECT timestamp, entity, value
        FROM readings
        WHERE metric = 'power_w'
    """

    df = pd.read_sql_query(query, connection)
    connection.close()

    df["timestamp"] = pd.to_datetime(df["timestamp"])

    return df

def calculate_appliance_energy(df):

    # Calculate energy consumed by each 15-minute record
    df["energy_kwh"] = df["value"] * 0.25 / 1000

    # Calculate total energy consumed by each appliance
    appliance_energy = (
        df.groupby("entity")["energy_kwh"]
        .sum()
        .sort_values(ascending=False)
    )

    print("\nAPPLIANCE ENERGY CONSUMPTION")
    print("==============================")
    print(appliance_energy.round(2))

    print("\nTotal Household Energy:",
          round(appliance_energy.sum(), 2), "kWh")

    return appliance_energy

def calculate_energy_percentage(appliance_energy):

    total_energy = appliance_energy.sum()

    energy_percentage = (
        appliance_energy / total_energy
    ) * 100

    energy_percentage = energy_percentage.sort_values(
        ascending=False
    )

    print("\nAPPLIANCE ENERGY CONTRIBUTION")
    print("==============================")

    for appliance, percentage in energy_percentage.items():
        print(f"{appliance:<22} {percentage:>6.2f}%")

    print("\nTotal Contribution:",
          round(energy_percentage.sum(), 2), "%")

    return energy_percentage

def calculate_operating_hours(df):

    # Count intervals where appliance power is greater than zero
    operating_intervals = (
        df[df["value"] > 0]
        .groupby("entity")
        .size()
    )

    # Convert 15-minute intervals into hours
    operating_hours = operating_intervals * 0.25

    operating_hours = operating_hours.sort_values(
        ascending=False
    )

    print("\nAPPLIANCE OPERATING HOURS")
    print("==============================")

    for appliance, hours in operating_hours.items():
        print(f"{appliance:<22} {hours:>7.2f} hours")

    return operating_hours

def calculate_daily_usage(df):

    # Calculate energy for each record
    df["energy_kwh"] = df["value"] * 0.25 / 1000

    # Extract date from timestamp
    df["date"] = df["timestamp"].dt.date

    # Group energy by appliance and date
    daily_usage = (
        df.groupby(["date", "entity"])["energy_kwh"]
        .sum()
        .reset_index()
    )

    print("\nDAILY APPLIANCE USAGE")
    print("==============================")

    print("\nFirst 15 records:")
    print(daily_usage.head(15).round(3))

    return daily_usage

def calculate_hourly_usage(df):

    # Calculate energy consumed per record
    df["energy_kwh"] = df["value"] * 0.25 / 1000

    # Extract hour from timestamp
    df["hour"] = df["timestamp"].dt.hour

    # Group energy by appliance and hour
    hourly_usage = (
        df.groupby(["entity", "hour"])["energy_kwh"]
        .mean()
        .reset_index()
    )

    print("\nHOURLY APPLIANCE USAGE")
    print("==============================")

    # Display average hourly consumption
    for appliance in hourly_usage["entity"].unique():

        appliance_data = hourly_usage[
            hourly_usage["entity"] == appliance
        ]

        peak_hour = appliance_data.loc[
            appliance_data["energy_kwh"].idxmax()
        ]

        print(
            f"{appliance:<22} "
            f"Peak hour: {int(peak_hour['hour']):02d}:00 | "
            f"Average energy: {peak_hour['energy_kwh']:.3f} kWh"
        )

    return hourly_usage

def plot_appliance_energy(appliance_energy):

    plt.figure(figsize=(11, 6))

    appliance_energy.sort_values().plot(
        kind="barh",
        title="Appliance Energy Consumption (30 Days)",
        xlabel="Energy Consumption (kWh)",
        ylabel="Appliance"
    )

    plt.tight_layout()

    plt.savefig("data/appliance_energy_comparison.png")

    plt.show()

def plot_energy_percentage(energy_percentage):

    plt.figure(figsize=(9, 7))

    plt.pie(
        energy_percentage,
        labels=energy_percentage.index,
        autopct="%1.1f%%",
        startangle=140
    )

    plt.title("Appliance Energy Contribution (30 Days)")
    plt.tight_layout()

    plt.savefig("data/appliance_energy_percentage.png")

    plt.show()

def plot_daily_usage(daily_usage):

    # Calculate total energy consumed each day
    daily_total = (
        daily_usage.groupby("date")["energy_kwh"]
        .sum()
    )

    plt.figure(figsize=(12, 6))

    plt.plot(
        daily_total.index,
        daily_total.values,
        marker="o",
        linewidth=2
    )

    plt.title("Daily Household Energy Consumption")
    plt.xlabel("Date")
    plt.ylabel("Energy Consumption (kWh)")
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)

    plt.tight_layout()

    plt.savefig("data/daily_appliance_usage.png")

    plt.show()

def plot_hourly_usage(hourly_usage):

    # Combine the average interval energy of all appliances
    hourly_total = (
        hourly_usage.groupby("hour")["energy_kwh"]
        .sum()
    )

    # Convert average 15-minute energy into average power (kW)
    hourly_power = hourly_total * 4

    plt.figure(figsize=(12, 6))

    plt.plot(
        hourly_power.index,
        hourly_power.values,
        marker="o",
        linewidth=2
    )

    plt.title("Average Household Power Demand by Hour")
    plt.xlabel("Hour of Day")
    plt.ylabel("Average Power Demand (kW)")
    plt.xticks(range(24))
    plt.grid(True, alpha=0.3)

    plt.tight_layout()

    plt.savefig("data/hourly_household_usage.png")

    plt.show()

    print("\nPEAK HOUSEHOLD USAGE")
    print("==============================")
    print("Peak hour:", hourly_power.idxmax(), ":00")
    print("Average demand:",
          round(hourly_power.max(), 2), "kW")

if __name__ == "__main__":
    df = load_appliance_data()

    print("APPLIANCE DATA")
    print("==============================")
    print("Dataset shape:", df.shape)
    print("\nFirst 5 records:")
    print(df.head())

    print("\nAppliances:")
    print(df["entity"].unique())

    appliance_energy = calculate_appliance_energy(df)

    energy_percentage = calculate_energy_percentage(
        appliance_energy
    )
    operating_hours = calculate_operating_hours(df)
    daily_usage = calculate_daily_usage(df)
    hourly_usage = calculate_hourly_usage(df)
    plot_appliance_energy(appliance_energy)
    plot_energy_percentage(energy_percentage)
    plot_daily_usage(daily_usage)
    plot_hourly_usage(hourly_usage)