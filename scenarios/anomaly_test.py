
from analytics.anomaly import (
    load_energy_data,
    detect_hourly_anomalies
)


def inject_multiple_anomalies(df):

    df = df.copy()

    fault_values = {
        "Air Conditioner": 5000,
        "Water Heater": 7000,
        "Refrigerator": 2000
    }

    print("\nCOMBINED FAULT INJECTION")
    print("==============================")

    for appliance, abnormal_power in fault_values.items():

        # Select the first reading of each appliance
        index = df[
            df["entity"] == appliance
        ].index[0]

        original_power = df.loc[index, "value"]

        # Inject abnormal power
        df.loc[index, "value"] = abnormal_power

        print(f"\nAppliance: {appliance}")
        print(f"Original power: {original_power} W")
        print(f"Injected power: {abnormal_power} W")

    print("\nOriginal database remains unchanged.")

    return df


if __name__ == "__main__":

    # Load original readings
    df = load_energy_data()

    # Inject all three faults
    test_df = inject_multiple_anomalies(df)

    # Run hourly anomaly detection
    hourly_data, anomalies = detect_hourly_anomalies(test_df)

    # Show final result
    print("\nCOMBINED TEST SUMMARY")
    print("==============================")
    print("Total detected anomalies:", len(anomalies))
    print("\nDetected appliances:")
    print(anomalies["entity"].value_counts())
