
import pandas as pd

from database.db import get_connection, initialize_database


def import_power_data():
    df = pd.read_csv("data/simulated_power.csv")

    df = df.rename(columns={
        "value": "value"
    })

    df["metric"] = "power_w"

    return df[["timestamp", "entity", "metric", "value"]]


def import_temperature_data():
    df = pd.read_csv("data/simulated_temperature.csv")

    records = []

    for _, row in df.iterrows():

        records.append({
            "timestamp": row["timestamp"],
            "entity": "House",
            "metric": "indoor_temp_c",
            "value": row["indoor_temp_c"]
        })

        records.append({
            "timestamp": row["timestamp"],
            "entity": "House",
            "metric": "outdoor_temp_c",
            "value": row["outdoor_temp_c"]
        })

        records.append({
            "timestamp": row["timestamp"],
            "entity": "House",
            "metric": "occupants",
            "value": row["occupants"]
        })


    return pd.DataFrame(records)


def import_all_data():

    initialize_database()

    power_df = import_power_data()
    temperature_df = import_temperature_data()

    combined_df = pd.concat(
        [power_df, temperature_df],
        ignore_index=True
    )

    conn = get_connection()

    # Clear previous records to prevent duplicate imports
    conn.execute("DELETE FROM readings")

    combined_df.to_sql(
        "readings",
        conn,
        if_exists="append",
        index=False
    )

    conn.close()

    print("\nDATA IMPORT COMPLETED")
    print("=====================")

    print("Power records:", len(power_df))
    print("Temperature records:", len(temperature_df))
    print("Total records imported:", len(combined_df))


if __name__ == "__main__":
    import_all_data()
