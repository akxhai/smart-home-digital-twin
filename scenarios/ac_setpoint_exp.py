
import pandas as pd

from simulator.simulation import run_simulation


SETPOINTS = [24, 25, 26]
TARIFF = 6
INTERVAL_HOURS = 0.25


def run_experiment():

    results = []

    print("\nAC SETPOINT EXPERIMENT")
    print("======================")

    for setpoint in SETPOINTS:

        print(f"\nRunning simulation with {setpoint}°C setpoint...")

        power_df, temperature_df = run_simulation(
            ac_setpoint=setpoint,
            save_files=False
        )

        # AC energy consumption
        ac_df = power_df[
            power_df["entity"] == "Air Conditioner"
        ]

        ac_energy = (
            ac_df["value"].sum()
            * INTERVAL_HOURS / 1000
        )

        # AC operating hours
        ac_hours = (
            (ac_df["value"] > 0).sum()
            * INTERVAL_HOURS
        )

        # Total household energy
        total_energy = (
            power_df["value"].sum()
            * INTERVAL_HOURS / 1000
        )

        # Temperature statistics
        # Exclude the first 24 hours (96 intervals)
        steady_temperature = temperature_df.iloc[96:]

        average_temp = steady_temperature[
            "indoor_temp_c"
        ].mean()

        maximum_temp = steady_temperature[
            "indoor_temp_c"
        ].max()

        minimum_temp = steady_temperature[
            "indoor_temp_c"
        ].min()

        # Estimated electricity cost
        electricity_cost = total_energy * TARIFF

        results.append({
            "AC Setpoint": setpoint,
            "AC Energy (kWh)": ac_energy,
            "AC Hours": ac_hours,
            "Total Energy (kWh)": total_energy,
            "Average Indoor Temp (°C)": average_temp,
            "Maximum Indoor Temp (°C)": maximum_temp,
            "Electricity Cost (Rs.)": electricity_cost,
            "Minimum Indoor Temp (°C)": minimum_temp,
        })

    # Create comparison table
    results_df = pd.DataFrame(results)

    print("\n\nAC SETPOINT COMPARISON")
    print("======================")

    print(results_df.round(2).to_string(index=False))

    # Calculate savings relative to 24°C
    baseline_energy = results_df.iloc[0]["Total Energy (kWh)"]

    results_df["Energy Savings (%)"] = (
        (baseline_energy - results_df["Total Energy (kWh)"])
        / baseline_energy
    ) * 100

    print("\nENERGY SAVINGS COMPARED WITH 24°C")

    print(
        results_df[
            ["AC Setpoint", "Energy Savings (%)"]
        ].round(2).to_string(index=False)
    )

    # Save experiment results
    results_df.to_csv(
        "data/ac_setpoint_comparison.csv",
        index=False
    )

    print("\nResults saved to data/ac_setpoint_comparison.csv")


if __name__ == "__main__":
    run_experiment()
