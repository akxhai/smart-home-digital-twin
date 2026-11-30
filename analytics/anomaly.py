
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt


def calculate_upper_threshold(values):
    """Return a mean-plus-two-sample-standard-deviations threshold."""
    measurements = pd.Series(values, dtype="float64").dropna()
    if measurements.empty:
        return 0.0, 0.0, 0.0

    mean_energy = float(measurements.mean())
    std_deviation = (
        float(measurements.std(ddof=1))
        if len(measurements) > 1
        else 0.0
    )
    return mean_energy, std_deviation, mean_energy + (2 * std_deviation)


def load_energy_data():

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

def detect_daily_anomalies(df):
    df = df.copy()

    # Calculate energy consumed by each record
    df["energy_kwh"] = df["value"] * 0.25 / 1000

    # Extract date
    df["date"] = df["timestamp"].dt.date

    # Calculate total household energy per day
    daily_energy = (
        df.groupby("date")["energy_kwh"]
        .sum()
    )

    # Calculate statistical values
    mean_energy, std_energy, threshold = calculate_upper_threshold(daily_energy)

    # Identify unusually high-consumption days
    anomalies = daily_energy[daily_energy > threshold]

    print("\nDAILY ENERGY ANOMALY DETECTION")
    print("==============================")

    print(f"Average daily energy: {mean_energy:.2f} kWh")
    print(f"Standard deviation: {std_energy:.2f} kWh")
    print(f"Anomaly threshold: {threshold:.2f} kWh")

    print("\nDetected Anomalies:")

    if anomalies.empty:
        print("No unusual consumption detected.")
    else:
        for date, energy in anomalies.items():
            print(f"{date}: {energy:.2f} kWh")

    print("\nTotal anomalous days:", len(anomalies))

    return daily_energy, anomalies

def detect_appliance_anomalies(df):

    df = df.copy()

    # Calculate energy consumption
    df["energy_kwh"] = df["value"] * 0.25 / 1000

    # Extract date
    df["date"] = df["timestamp"].dt.date

    # Calculate daily energy for each appliance
    daily_appliance = (
        df.groupby(["entity", "date"])["energy_kwh"]
        .sum()
        .reset_index()
    )

    print("\nAPPLIANCE ANOMALY DETECTION")
    print("==============================")

    all_anomalies = []

    # Analyze each appliance independently
    for appliance in daily_appliance["entity"].unique():

        appliance_data = daily_appliance[
            daily_appliance["entity"] == appliance
        ].copy()

        _, _, threshold = calculate_upper_threshold(appliance_data["energy_kwh"])

        anomalies = appliance_data[
            appliance_data["energy_kwh"] > threshold
        ]

        if not anomalies.empty:

            for _, row in anomalies.iterrows():

                all_anomalies.append({
                    "appliance": appliance,
                    "date": row["date"],
                    "energy_kwh": row["energy_kwh"],
                    "threshold": threshold
                })

                print(
                    f"{appliance} | {row['date']} | "
                    f"{row['energy_kwh']:.2f} kWh "
                    f"(Threshold: {threshold:.2f} kWh)"
                )

    print("\nTotal appliance anomalies:", len(all_anomalies))

    return pd.DataFrame(all_anomalies)

def detect_hourly_anomalies(df, verbose=True):

    df = df.copy()

    # Calculate energy per 15-minute interval
    df["energy_kwh"] = df["value"] * 0.25 / 1000

    # Extract date and hour
    df["date"] = df["timestamp"].dt.date
    df["hour"] = df["timestamp"].dt.hour

    # Calculate hourly energy per appliance
    hourly_data = (
        df.groupby(["entity", "date", "hour"])["energy_kwh"]
        .sum()
        .reset_index()
    )

    # Calculate normal usage separately for each appliance and hour
    thresholds = (
        hourly_data.groupby(["entity", "hour"])["energy_kwh"]
        .agg(["mean", "std"])
        .reset_index()
    )

    # Calculate upper anomaly threshold
    thresholds["threshold"] = (
        thresholds["mean"] + 2 * thresholds["std"].fillna(0)
    )

    # Attach thresholds to hourly readings
    hourly_data = hourly_data.merge(
        thresholds[["entity", "hour", "threshold"]],
        on=["entity", "hour"],
        how="left"
    )

    # Add a minimum tolerance to avoid tiny numerical differences
    hourly_data["adjusted_threshold"] = (
        hourly_data["threshold"] + 0.01
    )

    # Identify unusually high consumption
    anomalies = hourly_data[
        (hourly_data["energy_kwh"] > hourly_data["adjusted_threshold"])
        &
        (
            (
                (hourly_data["entity"] == "Air Conditioner")
                & (hourly_data["energy_kwh"] > 1.5)
            )
            |
            (
                (hourly_data["entity"] == "Water Heater")
                & (hourly_data["energy_kwh"] > 0.5)
            )
            |
            (
                ~hourly_data["entity"].isin(
                    ["Air Conditioner", "Water Heater"]
                )
            )
        )
    ]


    if verbose:
        print("\nHOURLY APPLIANCE ANOMALY DETECTION")
        print("==============================")

    if anomalies.empty:
        if verbose:
            print("No hourly anomalies detected.")
    else:
        if verbose:
            for _, row in anomalies.iterrows():
                print(
                    f"{row['entity']} | {row['date']} | "
                    f"{int(row['hour']):02d}:00 | "
                    f"{row['energy_kwh']:.3f} kWh "
                    f"(Threshold: {row['threshold']:.3f} kWh)"
                )

    if verbose:
        print("\nTotal hourly anomalies:", len(anomalies))

    # Display AC hourly consumption statistics

    return hourly_data, anomalies

if __name__ == "__main__":

    df = load_energy_data()

    print("ENERGY DATA LOADED")
    print("==============================")

    print("Dataset shape:", df.shape)

    print("\nFirst 5 records:")
    print(df.head())

    print("\nNumber of appliances:",
          df["entity"].nunique())

    print("\nDate range:")
    print(df["timestamp"].min())
    print(df["timestamp"].max())

    daily_energy, anomalies = detect_daily_anomalies(df)
    appliance_anomalies = detect_appliance_anomalies(df)
    hourly_data, hourly_anomalies = detect_hourly_anomalies(df)