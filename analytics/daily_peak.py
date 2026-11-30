
import pandas as pd
import matplotlib.pyplot as plt

from database.db import get_connection


def get_daily_peak():

    conn = get_connection()

    query = """
        SELECT
            DATE(timestamp) AS date,
            MAX(total_power) AS peak_power_w

        FROM (
            SELECT
                timestamp,
                SUM(value) AS total_power

            FROM readings

            WHERE metric = 'power_w'

            GROUP BY timestamp
        )

        GROUP BY DATE(timestamp)

        ORDER BY date
    """

    df = pd.read_sql_query(query, conn)

    conn.close()

    return df


def main():

    df = get_daily_peak()

    print("\nDAILY PEAK POWER ANALYSIS")
    print("=========================")

    print("\nDaily peak power:")
    print(df.to_string(index=False))

    print("\nPeak demand statistics:")

    print(df["peak_power_w"].describe().round(2))

    # Find highest-demand day
    peak_day = df.loc[df["peak_power_w"].idxmax()]

    print("\nHighest demand day:")
    print(peak_day.to_string())

    # Plot daily peak demand
    plt.figure(figsize=(13, 6))

    plt.plot(
        df["date"],
        df["peak_power_w"],
        marker="o",
        linewidth=1.5
    )

    plt.title("Daily Household Peak Power Demand")
    plt.xlabel("Date")
    plt.ylabel("Peak Power (W)")
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)

    plt.tight_layout()

    plt.savefig(
        "data/daily_peak_demand.png",
        dpi=300
    )

    plt.show()


if __name__ == "__main__":
    main()
