
import random
import pandas as pd

from datetime import datetime, timedelta
from config.settings import load_house_config

from simulator.appliance import (
    simulate_refrigerator,
    simulate_air_conditioner,
    simulate_water_heater,
    simulate_lighting,
    simulate_television,
    simulate_washing_machine,
    simulate_ceiling_fan
)

from simulator.thermal_model import simulate_house_temperature


def get_occupants(timestamp, occupancy_schedule):
    """Find the number of occupants at a given time."""

    current_time = timestamp.strftime("%H:%M")

    for period in occupancy_schedule:
        if period["start"] <= current_time < period["end"]:
            return period["people"]

    return 0


def get_outdoor_temperature(hour):
    """Return the assumed outdoor temperature for each time period."""

    if 6 <= hour < 12:
        return 32.0
    elif 12 <= hour < 18:
        return 35.0
    elif 18 <= hour < 22:
        return 30.0
    else:
        return 27.0


def run_simulation(
    ac_setpoint=24,
    save_files=True,
    water_heater_morning_start=6,
    water_heater_morning_end=8,
    water_heater_evening_start=19,
    water_heater_evening_end=21
):

    config = load_house_config()

    random.seed(config["simulation"]["random_seed"])

    duration_days = config["simulation"]["duration_days"]
    interval_minutes = config["simulation"]["interval_minutes"]

    appliances = config["appliances"]
    occupancy_schedule = config["occupancy"]["weekday"]

    # Simulation settings
    start_time = datetime(2026, 1, 1)

    total_intervals = (
        duration_days * 24 * 60 // interval_minutes
    )

    interval_hours = interval_minutes / 60

    # Initial indoor temperature
    indoor_temp = 28.0

    # Maintain AC state
    ac_is_on = False

    # Store simulation records
    power_records = []
    temperature_records = []

    for step in range(total_intervals):

        timestamp = start_time + timedelta(
            minutes=step * interval_minutes
        )

        hour = timestamp.hour
        day = (timestamp - start_time).days

        # Get environmental conditions
        occupants = get_occupants(
            timestamp,
            occupancy_schedule
        )

        outdoor_temp = get_outdoor_temperature(hour)

        household_power = 0
        ac_power_w = 0

        # Simulate all appliances
        for appliance in appliances:

            name = appliance["name"]
            room = appliance["room"]
            rated_power = appliance["rated_power_w"]
            appliance_type = appliance["type"]

            power = 0

            if appliance_type == "cycling":

                power = simulate_refrigerator(rated_power)

            elif appliance_type == "temperature_controlled":

                # Use actual simulated indoor temperature
                power, ac_is_on = simulate_air_conditioner(
                indoor_temperature=indoor_temp,
                is_on=ac_is_on,
                rated_power_w=rated_power,
                setpoint=ac_setpoint
                )

                ac_power_w = power

            elif name == "Water Heater":

                power = simulate_water_heater(
                hour=hour,
                occupants=occupants,
                rated_power_w=rated_power,
                morning_start=water_heater_morning_start,
                morning_end=water_heater_morning_end,
                evening_start=water_heater_evening_start,
                evening_end=water_heater_evening_end
                )

            elif "Lights" in name:

                power = simulate_lighting(
                    hour=hour,
                    occupants=occupants,
                    room=room,
                    rated_power_w=rated_power
                )

            elif name == "Television":

                power = simulate_television(
                    hour=hour,
                    occupants=occupants,
                    rated_power_w=rated_power
                )

            elif name == "Washing Machine":

                power = simulate_washing_machine(
                    hour=hour,
                    day=day,
                    occupants=occupants,
                    rated_power_w=rated_power
                )

            elif name == "Ceiling Fans":

                power = simulate_ceiling_fan(
                    hour=hour,
                    occupants=occupants,
                    rated_power_w=rated_power
                )

            household_power += power

            power_records.append({
                "timestamp": timestamp,
                "entity": name,
                "metric": "power_w",
                "value": power
            })

        # Exclude AC electrical power from indoor appliance heat.
        # The AC's condenser releases heat outside the cooled room.
        non_ac_power = household_power - ac_power_w

        # Update indoor temperature
        indoor_temp = simulate_house_temperature(
            indoor_temp=indoor_temp,
            outdoor_temp=outdoor_temp,
            occupants=occupants,
            appliance_power_w=non_ac_power,
            ac_power_w=ac_power_w,
            interval_hours=interval_hours
        )

        # Store temperature information
        temperature_records.append({
            "timestamp": timestamp,
            "outdoor_temp_c": outdoor_temp,
            "indoor_temp_c": indoor_temp,
            "occupants": occupants,
            "ac_power_w": ac_power_w
        })

    # Convert records into DataFrames
    power_df = pd.DataFrame(power_records)
    temperature_df = pd.DataFrame(temperature_records)

    # Save simulation data only when requested
    if save_files:

        power_df.to_csv(
            "data/simulated_power.csv",
            index=False
        )

        temperature_df.to_csv(
            "data/simulated_temperature.csv",
            index=False
        )

    # Calculate appliance energy consumption
    appliance_energy = (
        power_df.groupby("entity")["value"].sum()
        * interval_hours / 1000
    )

    print("\nSMART HOME DIGITAL TWIN")
    print("=======================")

    print("Simulation duration:", duration_days, "days")
    print("Interval:", interval_minutes, "minutes")
    print("Total power records:", len(power_df))
    print("Total temperature records:", len(temperature_df))

    print("\nAppliance Energy Consumption:")
    print(appliance_energy.round(2))

    print(
        "\nTotal simulated energy:",
        round(appliance_energy.sum(), 2),
        "kWh"
    )

    print("\nTEMPERATURE SUMMARY")
    print("===================")

    print(
        "Final indoor temperature:",
        round(indoor_temp, 2), "°C"
    )

    print(
        "Average indoor temperature:",
        round(temperature_df["indoor_temp_c"].mean(), 2), "°C"
    )

    print(
        "Maximum indoor temperature:",
        round(temperature_df["indoor_temp_c"].max(), 2), "°C"
    )

    print(
        "Minimum indoor temperature:",
        round(temperature_df["indoor_temp_c"].min(), 2), "°C"
    )

    if save_files:
        print("\nCSV files saved:")
        print("data/simulated_power.csv")
        print("data/simulated_temperature.csv")
    else:
        print("\nSimulation outputs were not saved.")

    return power_df, temperature_df

if __name__ == "__main__":
    run_simulation()
