import os, sqlite3

db_path = os.path.abspath("timely.db")
print(f"📂 Checking database at: {db_path}")

if not os.path.exists("timely.db"):
    print("❌ Database not found!")
else:
    conn = sqlite3.connect("timely.db")
    cursor = conn.cursor()

    # Check if users table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
    if cursor.fetchone():
        print("\n✅ Users table found. Listing users:\n")
        for row in cursor.execute("SELECT id, username, password FROM users"):
            print(row)
    else:
        print("⚠️ No 'users' table found.")
    conn.close()
