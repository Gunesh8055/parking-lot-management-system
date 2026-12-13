
import sqlite3
import os

DATABASE = os.path.join("instance", "parking.db")


def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    os.makedirs("instance", exist_ok=True)

    connection = get_db_connection()
    cursor = connection.cursor()

    # Create parking slots table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS parking_slots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slot_number TEXT UNIQUE NOT NULL,
            status TEXT DEFAULT 'Available'
        )
    """)

    # Create vehicle records table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vehicles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            registration_number TEXT NOT NULL,
            vehicle_type TEXT NOT NULL,
            slot_id INTEGER,
            entry_time TEXT NOT NULL,
            exit_time TEXT,
            parking_fee REAL DEFAULT 0,
            status TEXT DEFAULT 'Parked',
            FOREIGN KEY (slot_id) REFERENCES parking_slots(id)
        )
    """)

    # Insert 20 parking slots if they do not already exist
    for number in range(1, 21):
        cursor.execute("""
            INSERT OR IGNORE INTO parking_slots (slot_number)
            VALUES (?)
        """, (f"S{number:02d}",))

    connection.commit()
    connection.close()


if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully!")
