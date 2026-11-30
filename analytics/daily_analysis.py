import pandas as pd
import sqlite3
import matplotlib.pyplot as plt

def load_energy_data():

    conn = sqlite3.connect("data/digital_twin.db")

    query = """
    SELECT timestamp, entity, value
    FROM readings
    WHERE metric = 'power_w'
    """

    df = pd.read_sql_query(query, conn)

    conn.close()

    return df

def calculate_daily_energy(df):

    df["timestamp"] = pd.to_datetime(df["timestamp"])

    # Convert power (W) into energy (kWh)
    df["energy_kwh"] = df["value"] * 0.25 / 1000

    # Extract date
    df["date"] = df["timestamp"].dt.date

    # Calculate total daily energy
    daily_energy = df.groupby("date")["energy_kwh"].sum()

    return daily_energy
def analyze_daily_energy(daily_energy):

    highest_day = daily_energy.idxmax()
    lowest_day = daily_energy.idxmin()

    highest_energy = daily_energy.max()
    lowest_energy = daily_energy.min()

    average_energy = daily_energy.mean()

    print("\nDAILY ENERGY ANALYSIS")
    print("=====================")

    print(f"Average Daily Energy: {average_energy:.2f} kWh")

    print(f"Highest Consumption Day: {highest_day}")
    print(f"Highest Energy: {highest_energy:.2f} kWh")

    print(f"Lowest Consumption Day: {lowest_day}")
    print(f"Lowest Energy: {lowest_energy:.2f} kWh")

def calculate_daily_cost(daily_energy, tariff=6):

    # Calculate electricity cost for each day
    daily_cost = daily_energy * tariff

    return daily_cost

def detect_high_consumption_days(daily_energy):

    average = daily_energy.mean()
    std_dev = daily_energy.std()

    threshold = average + std_dev

    high_days = daily_energy[daily_energy > threshold]

    print("\nHIGH ENERGY CONSUMPTION DAYS")
    print("============================")

    print(f"Detection Threshold: {threshold:.2f} kWh")

    if high_days.empty:
        print("No unusually high consumption days found.")

    else:
        for date, energy in high_days.items():
            print(f"{date}: {energy:.2f} kWh")

def plot_daily_energy(daily_energy):

    plt.figure(figsize=(12, 5))

    plt.plot(
        daily_energy.index,
        daily_energy.values,
        marker="o",
        label="Daily Energy"
    )

    plt.axhline(
        daily_energy.mean(),
        linestyle="--",
        label="Average Energy"
    )

    plt.title("Daily Household Energy Consumption")
    plt.xlabel("Date")
    plt.ylabel("Energy Consumption (kWh)")

    plt.xticks(rotation=45)
    plt.legend()
    plt.grid(True)

    plt.tight_layout()

    plt.savefig("data/daily_energy_analysis.png")

    plt.show()

def plot_daily_cost(daily_cost):

    plt.figure(figsize=(12, 5))

    plt.plot(
        daily_cost.index,
        daily_cost.values,
        marker="o",
        label="Daily Electricity Cost"
    )

    plt.axhline(
        daily_cost.mean(),
        linestyle="--",
        label="Average Daily Cost"
    )

    plt.title("Daily Household Electricity Cost")
    plt.xlabel("Date")
    plt.ylabel("Electricity Cost (Rs.)")

    plt.xticks(rotation=45)
    plt.legend()
    plt.grid(True)

    plt.tight_layout()

    plt.savefig("data/daily_cost_analysis.png")

    plt.show()

def main():

    df = load_energy_data()

    print("\nENERGY DATA LOADED")
    print("==================")
    print(df.head())

    print("\nTotal records:", len(df))

    daily_energy = calculate_daily_energy(df)
    daily_cost = calculate_daily_cost(daily_energy)

    print("\nDAILY ELECTRICITY COST")
    print("======================")

    print(daily_cost.round(2).to_string())

    print(f"\nAverage Daily Cost: Rs. {daily_cost.mean():.2f}")
    print(f"Highest Daily Cost: Rs. {daily_cost.max():.2f}")
    print(f"Lowest Daily Cost: Rs. {daily_cost.min():.2f}")

    analyze_daily_energy(daily_energy)

    detect_high_consumption_days(daily_energy)

    plot_daily_energy(daily_energy)
    plot_daily_cost(daily_cost)

if __name__ == "__main__":
    main()