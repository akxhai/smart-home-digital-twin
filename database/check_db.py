
from database.db import get_connection

conn = get_connection()
cursor = conn.cursor()

print("\nDATABASE VERIFICATION")
print("=====================")

# 1. Total records
cursor.execute("SELECT COUNT(*) FROM readings")
print("\nTotal records:", cursor.fetchone()[0])

# 2. Records grouped by entity
print("\nRecords by entity:")

cursor.execute("""
    SELECT entity, COUNT(*)
    FROM readings
    GROUP BY entity
    ORDER BY entity
""")

for row in cursor.fetchall():
    print(row)

# 3. Records grouped by metric
print("\nRecords by metric:")

cursor.execute("""
    SELECT metric, COUNT(*)
    FROM readings
    GROUP BY metric
    ORDER BY metric
""")

for row in cursor.fetchall():
    print(row)

# 4. First 10 records
print("\nSample records:")

cursor.execute("""
    SELECT timestamp, entity, metric, value
    FROM readings
    ORDER BY timestamp, id
    LIMIT 10
""")

for row in cursor.fetchall():
    print(row)

# 5. Date range
cursor.execute("""
    SELECT MIN(timestamp), MAX(timestamp)
    FROM readings
""")

print("\nDate range:", cursor.fetchone())

conn.close()
