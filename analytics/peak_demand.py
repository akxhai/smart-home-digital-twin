
import pandas as pd

from database.db import get_connection


def get_peak_demand():

    conn = get_connection()

    query = """
        SELECT
            timestamp,
            SUM(value) AS total_power_w

        FROM readings

        WHERE metric = 'power_w'

        GROUP BY timestamp

        ORDER BY total_power_w DESC
    """

    df = pd.read_sql_query(query, conn)

    conn.close()

    return df


def main():

    df = get_peak_demand()

    peak = df.iloc[0]

    print("\nHOUSEHOLD PEAK POWER ANALYSIS")
    print("=============================")

    print(f"\nMaximum power demand: {peak['total_power_w']:.2f} W")

    print(f"Peak occurrence: {peak['timestamp']}")

    print("\nTop 10 peak-demand intervals:")

    print(
        df.head(10).round(2).to_string(index=False)
    )

    print("\nAverage household power:")

    print(f"{df['total_power_w'].mean():.2f} W")


if __name__ == "__main__":
    main()
