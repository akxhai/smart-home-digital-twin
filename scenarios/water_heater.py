
import pandas as pd

from simulator.simulation import run_simulation


def run_experiment():

    schedules = {
        "Original Schedule": (19, 21),
        "Shifted Schedule": (20, 22)
    }

    results = []

    print("\nWATER HEATER SCHEDULE EXPERIMENT")
    print("================================")

    for name, (evening_start, evening_end) in schedules.items():

        print(f"\nRunning: {name}")

        power_df, temperature_df = run_simulation(
            ac_setpoint=24,
            save_files=False,
            water_heater_evening_start=evening_start,
            water_heater_evening_end=evening_end
        )

        # Calculate total household power at each interval
        household_power = (
            power_df.groupby("timestamp")["value"].sum()
        )

        # Water heater energy
        heater_power = power_df[
            power_df["entity"] == "Water Heater"
        ]["value"]

        heater_energy = heater_power.sum() * 0.25 / 1000

        # Total household energy
        total_energy = power_df["value"].sum() * 0.25 / 1000

        # Maximum household demand
        peak_power = household_power.max()

        # Average indoor temperature
        average_temp = temperature_df["indoor_temp_c"].mean()

        results.append({
            "Schedule": name,
            "Water Heater Energy (kWh)": heater_energy,
            "Total Energy (kWh)": total_energy,
            "Peak Demand (W)": peak_power,
            "Average Indoor Temp (°C)": average_temp,
            "Electricity Cost (Rs.)": total_energy * 6
        })

    comparison = pd.DataFrame(results)

    print("\nSCHEDULE COMPARISON")
    print("===================")
    print(comparison.round(2).to_string(index=False))

    comparison.to_csv(
        "data/water_heater_comparison.csv",
        index=False
    )

    print("\nResults saved successfully.")


if __name__ == "__main__":
    run_experiment()
