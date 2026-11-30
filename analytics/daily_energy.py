
import pandas as pd

from database.db import get_connection


def get_daily_energy():

    conn = get_connection()

    query = """
        SELECT
            DATE(timestamp) AS date,
            entity,
            SUM(value * 0.25 / 1000.0) AS energy_kwh

        FROM readings

        WHERE metric = 'power_w'

        GROUP BY DATE(timestamp), entity

        ORDER BY date, energy_kwh DESC
    """

    df = pd.read_sql_query(query, conn)

    conn.close()

    return df


def main():

    df = get_daily_energy()

    print("\nDAILY ENERGY CONSUMPTION")
    print("========================")

    print("\nFirst 15 records:")
    print(df.head(15).round(2).to_string(index=False))

    print("\nAverage daily energy by appliance:")

    average_energy = (
        df.groupby("entity")["energy_kwh"]
        .mean()
        .sort_values(ascending=False)
    )

    print(average_energy.round(2))

    print("\nTotal household energy:")

    total_energy = df["energy_kwh"].sum()

    print(f"{total_energy:.2f} kWh")

    print("\nAverage daily consumption:")

    print(f"{df.groupby('date')['energy_kwh'].sum().mean():.2f} kWh")

    print("\nEstimated electricity cost:")

    tariff = 6

    print(f"Rs. {total_energy * tariff:.2f}")


if __name__ == "__main__":
    main()
