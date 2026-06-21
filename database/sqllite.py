import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "my_database.db"


def create_database():
    """Create a simple database with employees, leave_types and leaves tables"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Employees table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            position TEXT NOT NULL
        )
    ''')

    # Leave types table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS leave_types (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            max_days INTEGER NOT NULL DEFAULT 0
        )
    ''')

    cursor.executemany(
        "INSERT OR IGNORE INTO leave_types (id, name, max_days) VALUES (?, ?, ?)",
        [
            (1, "Sick Leave", 12),
            (2, "Casual Leave", 10),
            (3, "Earned Leave", 18),
            (4, "Unpaid Leave", 0),
        ],
    )

    # Leaves table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS leaves (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            leave_type_id INTEGER NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            reason TEXT,
            status TEXT DEFAULT 'pending',
            approved_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (employee_id) REFERENCES employees(id),
            FOREIGN KEY (leave_type_id) REFERENCES leave_types(id),
            FOREIGN KEY (approved_by) REFERENCES employees(id)
        )
    ''')

    conn.commit()
    conn.close()
    print(f"Database ready at: {DB_PATH}")


if __name__ == "__main__":
    create_database()
