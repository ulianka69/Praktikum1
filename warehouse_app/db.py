import sqlite3
from pathlib import Path
import hashlib

DB_PATH = Path(__file__).with_name("warehouse.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    department TEXT,
    position TEXT
);
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS equipment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    inventory_no TEXT UNIQUE NOT NULL,
    serial_no TEXT,
    model TEXT NOT NULL,
    category_id INTEGER REFERENCES categories(id),
    status TEXT NOT NULL DEFAULT 'on_stock',
    location TEXT,
    assigned_to INTEGER REFERENCES employees(id),
    purchase_date TEXT,
    warranty_until TEXT,
    notes TEXT
);
CREATE TABLE IF NOT EXISTS operations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    equipment_id INTEGER NOT NULL REFERENCES equipment(id),
    op_type TEXT NOT NULL,
    employee_id INTEGER REFERENCES employees(id),
    location TEXT,
    op_date TEXT NOT NULL,
    comment TEXT
);
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER UNIQUE REFERENCES employees(id),
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'storekeeper'
);
CREATE INDEX IF NOT EXISTS idx_equipment_status ON equipment(status);
"""

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_conn() as conn:
        conn.executescript(SCHEMA)
        for name in ("Ноутбук", "Монитор", "Принтер", "Сетевое оборудование", "Периферия"):
            conn.execute("INSERT OR IGNORE INTO categories(name) VALUES (?)", (name,))
        
        cursor = conn.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            cur_emp = conn.execute(
                "INSERT INTO employees (full_name, department, position) VALUES (?, ?, ?)",
                ("Главный Администратор", "IT", "Системный администратор")
            )
            emp_id = cur_emp.lastrowid
            pwd_hash = hashlib.sha256("admin".encode()).hexdigest()
            conn.execute(
                "INSERT INTO users (employee_id, username, password_hash, role) VALUES (?, ?, ?, ?)",
                (emp_id, "admin", pwd_hash, "admin")
            )

def list_users():
    with get_conn() as conn:
        sql = """
        SELECT u.id, u.username, u.role, e.full_name, e.department, e.position
        FROM users u
        LEFT JOIN employees e ON e.id = u.employee_id
        ORDER BY u.id
        """
        return [dict(r) for r in conn.execute(sql)]

def add_user_with_employee(username, password, role, full_name, department, position):
    pwd_hash = hashlib.sha256(password.encode()).hexdigest()
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO employees (full_name, department, position) VALUES (?, ?, ?)",
            (full_name, department, position)
        )
        emp_id = cur.lastrowid
        conn.execute(
            "INSERT INTO users (employee_id, username, password_hash, role) VALUES (?, ?, ?, ?)",
            (emp_id, username, pwd_hash, role)
        )