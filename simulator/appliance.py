
import random


def simulate_refrigerator(rated_power_w):
    """
    Simulates refrigerator compressor behavior.

    The compressor randomly switches ON and OFF.
    """

    # Refrigerator compressor operating probability
    is_on = random.random() < 0.65

    if is_on:
        power = rated_power_w
    else:
        power = 0

    return power


def simulate_air_conditioner(
    indoor_temperature,
    is_on,
    rated_power_w=1500,
    setpoint=24
):
    """
    Simulates AC operation using temperature hysteresis.

    Returns:
        power: Current AC power consumption
        new_state: Updated ON/OFF state
    """

    # Turn ON when temperature reaches 25°C
    if indoor_temperature >= setpoint + 1:
        is_on = True

    # Turn OFF when temperature reaches 23°C
    elif indoor_temperature <= setpoint - 1:
        is_on = False

    # Calculate power consumption
    power = rated_power_w if is_on else 0

    return power, is_on

def simulate_water_heater(
    hour,
    occupants,
    rated_power_w=2000,
    morning_start=6,
    morning_end=8,
    evening_start=19,
    evening_end=21
):
    """
    Simulates water heater operation.

    Morning: Configurable
    Evening: Configurable
    """

    morning_usage = morning_start <= hour < morning_end
    evening_usage = evening_start <= hour < evening_end

    if occupants > 0 and (morning_usage or evening_usage):

        # Random usage variation
        is_on = random.random() < 0.65

        if is_on:
            return rated_power_w

    return 0

def simulate_lighting(hour, occupants, room, rated_power_w):
    """
    Simulates lighting based on occupancy and time.

    Lights operate during morning and evening hours.
    """

    if occupants == 0:
        return 0

    # Living room lighting
    if room == "Living Room":
        is_on = (6 <= hour < 9) or (18 <= hour < 23)

    # Bedroom lighting
    elif room == "Master Bedroom":
        is_on = (6 <= hour < 8) or (20 <= hour < 23)

    # Kitchen lighting
    elif room == "Kitchen":
        is_on = (6 <= hour < 8) or (18 <= hour < 21)

    else:
        is_on = False

    return rated_power_w if is_on else 0


def simulate_television(hour, occupants, rated_power_w=100):
    """
    Simulates television usage.

    Main viewing hours: 6 PM - 11 PM.
    """

    if occupants > 0 and 18 <= hour < 23:

        # Random variation in viewing habits
        is_on = random.random() < 0.80

        if is_on:
            return rated_power_w

    return 0

def simulate_washing_machine(hour, day, occupants, rated_power_w=500):
    """
    Simulate washing machine operation.

    Runs every alternate day from 7 PM to 8 PM.
    """

    if occupants > 0 and day % 2 == 0 and 19 <= hour < 20:
        return rated_power_w

    return 0


def simulate_ceiling_fan(
    hour,
    occupants,
    rated_power_w=75
):
    """
    Simulates ceiling fan usage based on occupancy.

    Fans operate mainly during daytime and evening.
    """

    if occupants == 0:
        return 0

    # Preferred operating hours
    preferred_time = (
        6 <= hour < 9 or
        18 <= hour < 23
    )

    if preferred_time:
        return rated_power_w

    return 0
