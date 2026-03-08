import sqlite3
from pathlib import Path

DB_PATH = Path("database/viridiscan.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("Updating database schema...")

# Enable foreign keys
cursor.execute("PRAGMA foreign_keys = ON;")

# --------- Add new columns to diseases ---------
disease_columns = {
    "cause": "TEXT",
    "prevention": "TEXT",
    "severity": "TEXT",
    "disease_type": "TEXT"
}

for column, col_type in disease_columns.items():
    try:
        cursor.execute(f"ALTER TABLE diseases ADD COLUMN {column} {col_type}")
        print(f"Added column: diseases.{column}")
    except sqlite3.OperationalError:
        print(f"Column already exists: diseases.{column}")

# --------- Add new columns to medicines ---------
medicine_columns = {
    "frequency": "TEXT"
}

for column, col_type in medicine_columns.items():
    try:
        cursor.execute(f"ALTER TABLE medicines ADD COLUMN {column} {col_type}")
        print(f"Added column: medicines.{column}")
    except sqlite3.OperationalError:
        print(f"Column already exists: medicines.{column}")

conn.commit()
conn.close()

print("Database schema updated successfully.")