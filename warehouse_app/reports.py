import os
import shutil
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font
from db import DB_PATH, get_conn
from services import STATUS_LABELS

def get_summary_by_status():
    with get_conn() as conn:
        rows = conn.execute("SELECT status, COUNT(*) as count FROM equipment GROUP BY status").fetchall()
        return [{"status": STATUS_LABELS.get(r["status"], r["status"]), "count": r["count"]} for r in rows]

def get_issued_equipment():
    with get_conn() as conn:
        sql = """
        SELECT e.inventory_no, e.model, e.serial_no, emp.full_name, emp.department, o.op_date
        FROM equipment e
        JOIN employees emp ON emp.id = e.assigned_to
        LEFT JOIN operations o ON o.equipment_id = e.id AND o.op_type = 'issue'
        WHERE e.status = 'issued'
        ORDER BY o.op_date DESC
        """
        return [dict(r) for r in conn.execute(sql)]

def export_to_excel(filepath):
    wb = Workbook()
    
    ws1 = wb.active
    ws1.title = "Вся техника"
    headers = ["ID", "Инв. №", "Модель", "Серийный", "Категория", "Статус", "Место", "Ответственный"]
    ws1.append(headers)
    for cell in ws1[1]:
        cell.font = Font(bold=True)
    
    with get_conn() as conn:
        rows = conn.execute("""
            SELECT e.id, e.inventory_no, e.model, e.serial_no, c.name as category, 
                   e.status, e.location, emp.full_name as employee
            FROM equipment e
            LEFT JOIN categories c ON c.id = e.category_id
            LEFT JOIN employees emp ON emp.id = e.assigned_to
            ORDER BY e.id
        """).fetchall()
        
        for r in rows:
            ws1.append([
                r["id"], r["inventory_no"], r["model"], r["serial_no"] or "",
                r["category"] or "", STATUS_LABELS.get(r["status"], r["status"]),
                r["location"] or "", r["employee"] or ""
            ])

    ws2 = wb.create_sheet("Выдано сотрудникам")
    ws2.append(["Инв. №", "Модель", "Серийный", "Сотрудник", "Отдел", "Дата выдачи"])
    for cell in ws2[1]:
        cell.font = Font(bold=True)
        
    for r in get_issued_equipment():
        ws2.append([
            r["inventory_no"], r["model"], r["serial_no"] or "",
            r["full_name"], r["department"] or "", r["op_date"] or ""
        ])

    for ws in [ws1, ws2]:
        for col in ws.columns:
            max_length = max(len(str(cell.value or "")) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = max_length + 2

    wb.save(filepath)

def backup_db():
    backup_dir = os.path.join(os.path.dirname(DB_PATH), "backups")
    os.makedirs(backup_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    backup_path = os.path.join(backup_dir, f"warehouse_backup_{timestamp}.db")
    shutil.copy2(DB_PATH, backup_path)
    return backup_path