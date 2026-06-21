from fastapi import FastAPI, HTTPException, Request
import sqlite3
from pathlib import Path
from datetime import date

app = FastAPI(title="Employee API")
DB_PATH = Path(__file__).parents[2] / "database" / "my_database.db"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

# ===== HOME =====
@app.get("/")
def home():
    return {"message": "Employee API is running!"}

# ===== EMPLOYEE ENDPOINTS =====
@app.get("/employees")
def get_employees():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees")
    employees = cursor.fetchall()
    conn.close()
    return [dict(emp) for emp in employees]

@app.get("/employees/{emp_id}")
def get_employee(emp_id: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees WHERE id = ?", (emp_id,))
    employee = cursor.fetchone()
    conn.close()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return dict(employee)

@app.post("/employees", status_code=201)
async def create_employee(request: Request):
    payload = await request.json()
    name = payload.get("name")
    email = payload.get("email")
    position = payload.get("position")
    if not name or not email or not position:
        raise HTTPException(status_code=400, detail="name, email and position are required")
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO employees (name, email, position) VALUES (?, ?, ?)", (name, email, position))
        conn.commit()
        emp_id = cur.lastrowid
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=400, detail="Email or name already exists")
    conn.close()
    return get_employee(emp_id)

@app.put("/employees/{emp_id}")
async def update_employee(emp_id: int, request: Request):
    payload = await request.json()
    name = payload.get("name")
    email = payload.get("email")
    position = payload.get("position")
    if not name or not email or not position:
        raise HTTPException(status_code=400, detail="name, email and position are required")
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE employees SET name=?, email=?, position=? WHERE id=?", (name, email, position, emp_id))
    conn.commit()
    conn.close()
    return get_employee(emp_id)

@app.delete("/employees/{emp_id}", status_code=204)
def delete_employee(emp_id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
    conn.commit()
    conn.close()

# ===== LEAVES ENDPOINTS =====
@app.get("/leaves")
def list_leaves(employee_id: int = None, status_filter: str = None):
    conn = get_db()
    cur = conn.cursor()
    query = "SELECT * FROM leaves WHERE 1=1"
    params = []
    if employee_id is not None:
        query += " AND employee_id = ?"
        params.append(employee_id)
    if status_filter:
        query += " AND status = ?"
        params.append(status_filter)
    query += " ORDER BY created_at DESC, id DESC"
    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.get("/leaves/{leave_id}")
def get_leave(leave_id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM leaves WHERE id = ?", (leave_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Leave not found")
    return dict(row)

@app.post("/leaves", status_code=201)
async def create_leave(request: Request):
    payload = await request.json()
    employee_id = payload.get("employee_id")
    leave_type_id = payload.get("leave_type_id")
    start_date = payload.get("start_date")
    end_date = payload.get("end_date")
    reason = payload.get("reason", None)
    if not employee_id or not leave_type_id or not start_date or not end_date:
        raise HTTPException(status_code=400, detail="employee_id, leave_type_id, start_date and end_date are required")
    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="Dates must use YYYY-MM-DD format")
    if start > end:
        raise HTTPException(status_code=400, detail="Start date cannot be after end date")
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute('''
            INSERT INTO leaves (employee_id, leave_type_id, start_date, end_date, reason)
            VALUES (?, ?, ?, ?, ?)
        ''', (employee_id, leave_type_id, start_date, end_date, reason))
        conn.commit()
        leave_id = cur.lastrowid
    except sqlite3.IntegrityError as e:
        conn.close()
        raise HTTPException(status_code=400, detail="DB integrity error")
    conn.close()
    return get_leave(leave_id)

@app.put("/leaves/{leave_id}")
async def update_leave(leave_id: int, request: Request):
    payload = await request.json()
    status = payload.get("status")
    approved_by = payload.get("approved_by")
    if status not in {"approved", "rejected"}:
        raise HTTPException(status_code=400, detail="status must be approved or rejected")
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE leaves SET status=?, approved_by=? WHERE id=?", (status, approved_by, leave_id))
    if cur.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Leave not found")
    conn.commit()
    conn.close()
    return get_leave(leave_id)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
