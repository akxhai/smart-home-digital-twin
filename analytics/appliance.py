
import pandas as pd
import matplotlib.pyplot as plt

from database.db import get_connection


def get_appliance_energy():

    conn = get_connection()

    query = """
        SELECT
            entity,
            SUM(value * 0.25 / 1000.0) AS energy_kwh

        FROM readings

        WHERE metric = 'power_w'

        GROUP BY entity

        ORDER BY energy_kwh DESC
    """

    df = pd.read_sql_query(query, conn)

    conn.close()

    return df


def main():

    df = get_appliance_energy()

    print("\nAPPLIANCE ENERGY ANALYSIS")
    print("=========================")

    print(df.round(2).to_string(index=False))

    # Calculate percentage contribution
    total = df["energy_kwh"].sum()

    df["percentage"] = (
        df["energy_kwh"] / total
    ) * 100

    print("\nENERGY CONTRIBUTION (%)")

    print(
        df[["entity", "percentage"]]
        .round(2)
        .to_string(index=False)
    )

    # Plot horizontal bar chart
    plt.figure(figsize=(10, 6))

    plt.barh(
        df["entity"],
        df["energy_kwh"]
    )

    plt.xlabel("Energy Consumption (kWh)")
    plt.ylabel("Appliance")
    plt.title("30-Day Appliance Energy Consumption")

    plt.gca().invert_yaxis()

    plt.tight_layout()

    plt.savefig(
        "data/appliance_comparison.png",
        dpi=300
    )

    plt.show()


if __name__ == "__main__":
    main()
