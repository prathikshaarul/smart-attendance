import sqlite3

db_path = "timely.db"

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("PRAGMA table_info(attendance)")
columns = [col[1] for col in cursor.fetchall()]
print("Existing columns:", columns)

# Add timestamp column (without default)
if "timestamp" not in columns:
    cursor.execute("ALTER TABLE attendance ADD COLUMN timestamp TEXT")
    print("✅ Added 'timestamp' column successfully!")
else:
    print("✅ 'timestamp' column already exists.")

conn.commit()
conn.close()
print("✅ Database fixed successfully.")
