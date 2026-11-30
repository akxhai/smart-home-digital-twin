
from database.db import get_connection


def main():

    conn = get_connection()
    cursor = conn.cursor()

    # Find the peak-demand timestamp
    cursor.execute("""
        SELECT timestamp
        FROM readings
        WHERE metric = 'power_w'
        GROUP BY timestamp
        ORDER BY SUM(value) DESC
        LIMIT 1
    """)

    peak_timestamp = cursor.fetchone()[0]

    # Get individual appliance power at peak time
    cursor.execute("""
        SELECT entity, value
        FROM readings
        WHERE metric = 'power_w'
        AND timestamp = ?
        ORDER BY value DESC
    """, (peak_timestamp,))

    records = cursor.fetchall()

    print("\nPEAK DEMAND APPLIANCE BREAKDOWN")
    print("===============================")

    print("Peak timestamp:", peak_timestamp)

    print("\nAppliance power consumption:")

    total_power = 0

    for entity, power in records:
        print(f"{entity:<25} {power:>8.2f} W")
        total_power += power

    print("-" * 36)
    print(f"{'Total power':<25} {total_power:>8.2f} W")

    conn.close()


if __name__ == "__main__":
    main()
