from simulator.appliance import simulate_refrigerator
from simulator.appliance import simulate_air_conditioner
from simulator.appliance import simulate_water_heater
from simulator.appliance import simulate_lighting
from simulator.appliance import simulate_television
from simulator.appliance import simulate_washing_machine
from simulator.appliance import simulate_ceiling_fan


power_rating = 180

print("REFRIGERATOR SIMULATION")
print("-----------------------")

total_energy = 0

for interval in range(20):

    power = simulate_refrigerator(power_rating)

    # Each interval represents 15 minutes
    energy = power * 0.25 / 1000

    total_energy += energy

    print(
        f"Interval {interval + 1}: "
        f"Power = {power} W | "
        f"Energy = {energy:.4f} kWh"
    )

print("\nTotal energy consumption:", round(total_energy, 4), "kWh")




# Initial AC state
ac_is_on = False

# Different indoor temperatures
temperatures = [23, 24, 24.5, 25, 26, 25, 24, 23, 22]

total_energy = 0

print("AIR CONDITIONER SIMULATION")
print("--------------------------")

for temperature in temperatures:

    power, ac_is_on = simulate_air_conditioner(
        indoor_temperature=temperature,
        is_on=ac_is_on
    )

    # 15-minute energy calculation
    energy = power * 0.25 / 1000

    total_energy += energy

    status = "ON" if ac_is_on else "OFF"

    print(
        f"Temperature: {temperature}°C | "
        f"AC: {status} | "
        f"Power: {power} W | "
        f"Energy: {energy:.4f} kWh"
    )

print("\nTotal AC energy:", round(total_energy, 4), "kWh")


print("WATER HEATER SIMULATION")
print("-----------------------")

total_energy = 0

for hour in range(24):

    # Assume four occupants at home
    occupants = 4

    power = simulate_water_heater(
        hour=hour,
        occupants=occupants
    )

    # One-hour energy calculation
    energy = power / 1000

    total_energy += energy

    print(
        f"Time: {hour:02d}:00 | "
        f"Power: {power} W | "
        f"Energy: {energy:.2f} kWh"
    )

print("\nTotal daily energy:", round(total_energy, 2), "kWh")


lights = {
    "Living Room": 40,
    "Master Bedroom": 30,
    "Kitchen": 25
}

total_energy = 0

print("LIGHTING SIMULATION")
print("-------------------")

for hour in range(24):

    # Assume four occupants at home
    occupants = 4

    hourly_power = 0

    for room, rated_power in lights.items():

        power = simulate_lighting(
            hour=hour,
            occupants=occupants,
            room=room,
            rated_power_w=rated_power
        )

        hourly_power += power

    # One-hour energy calculation
    energy = hourly_power / 1000

    total_energy += energy

    print(
        f"Time: {hour:02d}:00 | "
        f"Total Power: {hourly_power} W | "
        f"Energy: {energy:.3f} kWh"
    )

print("\nTotal daily lighting energy:",
      round(total_energy, 3), "kWh")


print("TELEVISION SIMULATION")
print("---------------------")

total_energy = 0

for hour in range(24):

    power = simulate_television(
        hour=hour,
        occupants=4
    )

    energy = power / 1000

    total_energy += energy

    print(
        f"Time: {hour:02d}:00 | "
        f"Power: {power} W | "
        f"Energy: {energy:.3f} kWh"
    )

print("\nTotal daily TV energy:",
      round(total_energy, 3), "kWh")


print("WASHING MACHINE SIMULATION")
print("--------------------------")

total_energy = 0

# Test a single day
day = 2

for hour in range(24):

    power = simulate_washing_machine(
        hour=hour,
        day=day,
        occupants=4
    )

    energy = power / 1000

    total_energy += energy

    print(
        f"Time: {hour:02d}:00 | "
        f"Power: {power} W | "
        f"Energy: {energy:.3f} kWh"
    )

print("\nTotal daily washing machine energy:",
      round(total_energy, 3), "kWh")


print("CEILING FAN SIMULATION")
print("----------------------")

total_energy = 0

for hour in range(24):

    power = simulate_ceiling_fan(
        hour=hour,
        occupants=4
    )

    energy = power / 1000

    total_energy += energy

    print(
        f"Time: {hour:02d}:00 | "
        f"Power: {power} W | "
        f"Energy: {energy:.3f} kWh"
    )

print("\nTotal daily fan energy:",
      round(total_energy, 3), "kWh")

from simulator.thermal_model import calculate_indoor_temperature
from simulator.thermal_model import apply_ac_cooling
indoor_temp = 28.0
outdoor_temp = 32.0

new_temp = calculate_indoor_temperature(
    indoor_temp=indoor_temp,
    outdoor_temp=outdoor_temp
)

print("THERMAL MODEL TEST")
print("==================")
print("Initial indoor temperature:", indoor_temp, "°C")
print("Outdoor temperature:", outdoor_temp, "°C")
print("Updated indoor temperature:", round(new_temp, 2), "°C")
cooled_temp = apply_ac_cooling(
    indoor_temp=28.0,
    ac_power_w=1500
)

print("\nAC COOLING TEST")
print("================")
print("Initial temperature: 28.0 °C")
print("AC power: 1500 W")
print("Temperature after cooling:", round(cooled_temp, 4), "°C")
from simulator.thermal_model import update_indoor_temperature

combined_temp = update_indoor_temperature(
    indoor_temp=28.0,
    outdoor_temp=32.0,
    ac_power_w=1500
)

print("\nCOMBINED THERMAL MODEL TEST")
print("===========================")
print("Initial indoor temperature: 28.0 °C")
print("Outdoor temperature: 32.0 °C")
print("AC power: 1500 W")
print("Updated indoor temperature:", round(combined_temp, 4), "°C")
from simulator.thermal_model import calculate_occupant_heat

occupant_heat = calculate_occupant_heat(occupants=4)

print("\nOCCUPANT HEAT TEST")
print("==================")
print("Number of occupants: 4")
print("Heat generated:", occupant_heat, "W")
from simulator.thermal_model import calculate_appliance_heat

appliance_heat = calculate_appliance_heat(appliance_power_w=1000)

print("\nAPPLIANCE HEAT TEST")
print("===================")
print("Appliance power: 1000 W")
print("Heat generated:", appliance_heat, "W")
from simulator.thermal_model import simulate_house_temperature
temperature = simulate_house_temperature(
    indoor_temp=28.0,
    outdoor_temp=32.0,
    occupants=4,
    appliance_power_w=1000,
    ac_power_w=1500
)

print("\nCOMPLETE HOUSE THERMAL MODEL")
print("============================")
print("Initial indoor temperature: 28.0 °C")
print("Outdoor temperature: 32.0 °C")
print("Occupants: 4")
print("Appliance power: 1000 W")
print("AC power: 1500 W")
print("Updated indoor temperature:", round(temperature, 4), "°C")