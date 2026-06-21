import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "my_database.db"


# ===== CREATE =====
def add_employee(name, email, position):
    """Add new employee to database"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute('''
            INSERT INTO employees (name, email, position)
            VALUES (?, ?, ?)
        ''', (name, email, position))
        conn.commit()
        print(f"Added: {name}")
    except sqlite3.IntegrityError:
        print("Error: Email or name already exists!")
    finally:
        conn.close()


# ===== READ =====
def get_all_employees():
    """Get all employees"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees")
    employees = cursor.fetchall()
    conn.close()
    return employees


# ===== UPDATE =====
def update_position(emp_id, new_position):
    """Update employee position"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE employees SET position = ? WHERE id = ?
    ''', (new_position, emp_id))
    conn.commit()
    conn.close()
    print(f"Updated employee {emp_id}")


# ===== DELETE =====
def delete_employee(emp_id):
    """Delete employee"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
    conn.commit()
    conn.close()
    print(f"Deleted employee {emp_id}")


# ===== TEST IT =====
if __name__ == "__main__":
    print("Adding employees...")
    add_employee("Emp1", "Emp1@test.com", "Manager")
    add_employee("Emp2", "Emp2@test.com", "Developer")
    add_employee("Emp3", "Emp3@test.com", "Designer")
    add_employee("Emp4", "Emp4@test.com", "HR Specialist")
    add_employee("Emp5", "Emp5@test.com", "Tester")
    print("\nAll employees:")
    for emp in get_all_employees():
        print(f"  ID: {emp[0]}, Name: {emp[1]}, Email: {emp[2]}, Position: {emp[3]}")

    print("\nUpdating position...")
    update_position(1, "Senior Manager")

    print("\nDeleting employee 3...")
    delete_employee(3)

    print("\nFinal employees:")
    for emp in get_all_employees():
        print(f"  ID: {emp[0]}, Name: {emp[1]}, Email: {emp[2]}, Position: {emp[3]}")
