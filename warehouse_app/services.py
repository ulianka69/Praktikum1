from datetime import datetime
from db import get_conn

STATUS_LABELS = {
    "on_stock": "На складе",
    "issued": "Выдано",
    "repair": "В ремонте",
    "written_off": "Списано",
}

def list_equipment(search="", status=None):
    sql = """
    SELECT e.*, c.name AS category_name, emp.full_name AS employee_name
    FROM equipment e
    LEFT JOIN categories c ON c.id = e.category_id
    LEFT JOIN employees emp ON emp.id = e.assigned_to
    WHERE 1=1
    """
    params = []
    if search:
        sql += " AND (e.inventory_no LIKE ? OR e.serial_no LIKE ? OR e.model LIKE ?)"
        like = f"%{search}%"
        params += [like, like, like]
    if status:
        sql += " AND e.status = ?"
        params.append(status)
    sql += " ORDER BY e.id DESC"
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(sql, params)]

def add_equipment(inventory_no, model, serial_no="", category_id=None, location="", notes=""):
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO equipment(inventory_no, model, serial_no, category_id, location, notes) "
            "VALUES (?,?,?,?,?,?)",
            (inventory_no, model, serial_no, category_id, location, notes),
        )
        eq_id = cur.lastrowid
        _log_op(conn, eq_id, "receipt", None, location, "Первичный приход")
        return eq_id

def issue_equipment(equipment_id, employee_id, comment=""):
    with get_conn() as conn:
        conn.execute(
            "UPDATE equipment SET status='issued', assigned_to=? WHERE id=?",
            (employee_id, equipment_id),
        )
        _log_op(conn, equipment_id, "issue", employee_id, None, comment)

def return_equipment(equipment_id, location="", comment=""):
    with get_conn() as conn:
        conn.execute(
            "UPDATE equipment SET status='on_stock', assigned_to=NULL, location=? WHERE id=?",
            (location, equipment_id),
        )
        _log_op(conn, equipment_id, "return", None, location, comment)

def _log_op(conn, equipment_id, op_type, employee_id, location, comment):
    conn.execute(
        "INSERT INTO operations(equipment_id, op_type, employee_id, location, op_date, comment) "
        "VALUES (?,?,?,?,?,?)",
        (equipment_id, op_type, employee_id, location,
         datetime.now().isoformat(timespec="seconds"), comment),
    )

def list_employees():
    with get_conn() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM employees ORDER BY full_name")]

def add_employee(full_name, department="", position=""):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO employees(full_name, department, position) VALUES (?,?,?)",
            (full_name, department, position),
        )

def list_categories():
    with get_conn() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM categories ORDER BY name")]

def list_operations(equipment_id=None, limit=500):
    sql = """
    SELECT o.*, e.inventory_no, e.model, emp.full_name AS employee_name
    FROM operations o
    JOIN equipment e ON e.id = o.equipment_id
    LEFT JOIN employees emp ON emp.id = o.employee_id
    """
    params = []
    if equipment_id:
        sql += " WHERE o.equipment_id = ?"
        params.append(equipment_id)
    sql += " ORDER BY o.op_date DESC LIMIT ?"
    params.append(limit)
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(sql, params)]