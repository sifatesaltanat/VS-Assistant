import sqlite3
from pathlib import Path

DB_PATH = Path("database/viridiscan.db")
DB_PATH.parent.mkdir(exist_ok=True)

def create_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 🔥 Performance Boost for SQLite
    cursor.execute("PRAGMA foreign_keys = ON;")
    cursor.execute("PRAGMA journal_mode = WAL;")   # Better concurrency
    cursor.execute("PRAGMA synchronous = NORMAL;") # Faster writes
    cursor.execute("PRAGMA temp_store = MEMORY;")
    cursor.execute("PRAGMA cache_size = -64000;")  # ~64MB cache

    # =========================
    # PLANTS TABLE
    # =========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS plants (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL UNIQUE,
        icon TEXT
    )
    """)

    # =========================
    # DISEASES TABLE
    # =========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS diseases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plant_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        cause TEXT,
        symptoms TEXT,
        treatment TEXT,
        prevention TEXT,
        severity TEXT,
        disease_type TEXT,
        UNIQUE(plant_id, name),
        FOREIGN KEY (plant_id) REFERENCES plants(id) ON DELETE CASCADE
    )
    """)

    # =========================
    # MEDICINES TABLE
    # =========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS medicines (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        disease_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        active_ingredient TEXT,
        category TEXT,
        dosage TEXT,
        frequency TEXT,
        application TEXT,
        safety_interval TEXT,
        UNIQUE(disease_id, name),
        FOREIGN KEY (disease_id) REFERENCES diseases(id) ON DELETE CASCADE
    )
    """)

    # =========================
    # SCAN HISTORY TABLE
    # =========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS scan_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plant_name TEXT NOT NULL,
        disease_name TEXT NOT NULL,
        confidence REAL NOT NULL,
        image_path TEXT,
        date_scanned TEXT NOT NULL
    )
    """)

    # =========================
    # INDEXES (CRITICAL FOR SPEED)
    # =========================
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_plant_name ON plants(name);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_disease_name ON diseases(name);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_disease_plant ON diseases(plant_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_medicine_disease ON medicines(disease_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_scan_date ON scan_history(date_scanned);")

    conn.commit()
    conn.close()

    print("✅ Optimized ViridiScan database created successfully.")

if __name__ == "__main__":
    create_database()