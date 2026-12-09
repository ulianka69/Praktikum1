from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QComboBox,
    QPushButton, QTableWidget, QTableWidgetItem, QMessageBox, QInputDialog,
    QTabWidget, QLabel, QDialog, QFormLayout, QDialogButtonBox, QHeaderView,
    QFileDialog, QApplication
)
import services
import reports
from db import list_users, add_user_with_employee
from services import STATUS_LABELS
from ui.inventory_tab import InventoryTab

class AddEquipmentDialog(QDialog):
    def __init__(self, parent=None, prefill_inv=""):
        super().__init__(parent)
        self.setWindowTitle("Добавить технику")
        self.setFixedWidth(350)
        form = QFormLayout(self)
        self.inv = QLineEdit(prefill_inv)
        self.model = QLineEdit()
        self.serial = QLineEdit()
        self.location = QLineEdit()
        self.category = QComboBox()
        for c in services.list_categories():
            self.category.addItem(c["name"], c["id"])
        form.addRow("Инв. номер*", self.inv)
        form.addRow("Модель*", self.model)
        form.addRow("Серийный номер", self.serial)
        form.addRow("Категория", self.category)
        form.addRow("Место хранения", self.location)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    def data(self):
        return dict(
            inventory_no=self.inv.text().strip(),
            model=self.model.text().strip(),
            serial_no=self.serial.text().strip(),
            category_id=self.category.currentData(),
            location=self.location.text().strip(),
        )

class MainWindow(QMainWindow):
    def __init__(self, user_role="storekeeper", user_name="unknown"):
        super().__init__()
        self.user_role = user_role
        self.user_name = user_name
        
        role_name = "Администратор" if user_role == "admin" else "Кладовщик"
        self.setWindowTitle("Учёт техники на складе")
        self.resize(1150, 750)

        main_widget = QWidget()
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)

        header_layout = QHBoxLayout()
        title = QLabel("📦 Учёт техники на складе")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2f3640;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        user_info = QLabel(f"👤 {user_name} <span style='color:#7f8fa6;'>({role_name})</span>")
        user_info.setStyleSheet("font-size: 14px;")
        header_layout.addWidget(user_info)
        
        btn_logout = QPushButton("Выйти")
        btn_logout.setObjectName("btn_danger")
        btn_logout.setFixedWidth(80)
        btn_logout.clicked.connect(self.logout)
        header_layout.addWidget(btn_logout)
        
        main_layout.addLayout(header_layout)

        tabs = QTabWidget()
        tabs.addTab(self._build_equipment_tab(), "Техника")
        tabs.addTab(InventoryTab(), "Инвентаризация")
        tabs.addTab(self._build_history_tab(), "История")
        tabs.addTab(self._build_reports_tab(), "Отчёты")
        
        main_layout.addWidget(tabs)
        self.setCentralWidget(main_widget)

    def logout(self):
        reply = QMessageBox.question(
            self, "Выход", "Вы уверены, что хотите выйти?", 
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            QApplication.exit(100)

    def _build_equipment_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(10, 15, 10, 10)

        top = QHBoxLayout()
        
        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍 Поиск или сканирование штрихкода...")
        self.search.textChanged.connect(self.reload_equipment)
        
        self.status_filter = QComboBox()
        self.status_filter.addItem("Все статусы", None)
        for key, label in STATUS_LABELS.items():
            self.status_filter.addItem(label, key)
        self.status_filter.currentIndexChanged.connect(self.reload_equipment)

        top.addWidget(self.search, 3)
        top.addWidget(self.status_filter, 1)
        
        btn_add = QPushButton("+ Добавить")
        btn_add.clicked.connect(self.on_add)
        top.addWidget(btn_add)
        
        if self.user_role == "admin":
            btn_emp = QPushButton("Сотрудники")
            btn_emp.clicked.connect(self.on_employees)
            top.addWidget(btn_emp)
            
        btn_issue = QPushButton("Выдать")
        btn_issue.clicked.connect(self.on_issue)
        top.addWidget(btn_issue)

        btn_return = QPushButton("Вернуть")
        btn_return.setStyleSheet("background-color: #44bd32;")
        btn_return.clicked.connect(self.on_return)
        top.addWidget(btn_return)
        
        layout.addLayout(top)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Инв. №", "Модель", "Категория", "Статус", "Место", "Ответственный"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        self.reload_equipment()
        return w

    def reload_equipment(self):
        rows = services.list_equipment(
            search=self.search.text().strip(),
            status=self.status_filter.currentData(),
        )
        self.table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            values = [
                row["id"], row["inventory_no"], row["model"],
                row["category_name"] or "", STATUS_LABELS.get(row["status"], row["status"]),
                row["location"] or "", row["employee_name"] or "",
            ]
            for c, v in enumerate(values):
                item = QTableWidgetItem(str(v))
                item.setData(Qt.UserRole, row["id"])
                if c == 0:
                    item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(r, c, item)

    def selected_equipment_id(self):
        items = self.table.selectedItems()
        if not items:
            QMessageBox.information(self, "Выбор", "Выберите строку с техникой.")
            return None
        return items[0].data(Qt.UserRole)

    def on_add(self):
        dlg = AddEquipmentDialog(self)
        if dlg.exec() == QDialog.Accepted:
            data = dlg.data()
            if not data["inventory_no"] or not data["model"]:
                QMessageBox.warning(self, "Ошибка", "Инв. номер и модель обязательны.")
                return
            try:
                services.add_equipment(**data)
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", str(e))
                return
            self.reload_equipment()

    def on_issue(self):
        eq_id = self.selected_equipment_id()
        if not eq_id:
            return
        employees = services.list_employees()
        if not employees:
            QMessageBox.information(self, "Нет сотрудников", "Сначала добавьте сотрудников.")
            return
        names = [f'{e["full_name"]} ({e["department"] or "-"})' for e in employees]
        choice, ok = QInputDialog.getItem(self, "Выдать технику", "Сотрудник:", names, 0, False)
        if ok and choice:
            emp = employees[names.index(choice)]
            services.issue_equipment(eq_id, emp["id"])
            self.reload_equipment()

    def on_return(self):
        eq_id = self.selected_equipment_id()
        if not eq_id:
            return
        location, ok = QInputDialog.getText(self, "Возврат", "Место хранения:")
        if ok:
            services.return_equipment(eq_id, location.strip())
            self.reload_equipment()

    def on_employees(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Сотрудники и их учетные записи")
        dlg.resize(700, 450)
        layout = QVBoxLayout(dlg)
        
        table = QTableWidget(0, 5)
        table.setHorizontalHeaderLabels(["ФИО", "Отдел", "Должность", "Логин", "Роль"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.setAlternatingRowColors(True)
        layout.addWidget(table)

        def reload():
            rows = list_users()
            table.setRowCount(len(rows))
            for r, u in enumerate(rows):
                role_str = "Администратор" if u["role"] == "admin" else "Кладовщик"
                table.setItem(r, 0, QTableWidgetItem(u["full_name"] or "-"))
                table.setItem(r, 1, QTableWidgetItem(u["department"] or "-"))
                table.setItem(r, 2, QTableWidgetItem(u["position"] or "-"))
                table.setItem(r, 3, QTableWidgetItem(u["username"]))
                table.setItem(r, 4, QTableWidgetItem(role_str))

        def add():
            form_dlg = QDialog(dlg)
            form_dlg.setWindowTitle("Новый сотрудник")
            f_layout = QVBoxLayout(form_dlg)
            f_form = QFormLayout()
            
            full_name = QLineEdit()
            department = QLineEdit()
            position = QLineEdit()
            username = QLineEdit()
            password = QLineEdit()
            password.setEchoMode(QLineEdit.Password)
            role = QComboBox()
            role.addItem("Кладовщик", "storekeeper")
            role.addItem("Администратор", "admin")
            
            f_form.addRow("ФИО*:", full_name)
            f_form.addRow("Отдел:", department)
            f_form.addRow("Должность:", position)
            f_form.addRow("Логин*:", username)
            f_form.addRow("Пароль*:", password)
            f_form.addRow("Роль:", role)
            f_layout.addLayout(f_form)
            
            btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
            btns.accepted.connect(form_dlg.accept)
            btns.rejected.connect(form_dlg.reject)
            f_layout.addWidget(btns)
            
            if form_dlg.exec() == QDialog.Accepted:
                if not full_name.text().strip() or not username.text().strip() or not password.text().strip():
                    QMessageBox.warning(dlg, "Ошибка", "ФИО, Логин и Пароль обязательны.")
                    return
                try:
                    add_user_with_employee(
                        username.text().strip(),
                        password.text().strip(),
                        role.currentData(),
                        full_name.text().strip(),
                        department.text().strip(),
                        position.text().strip()
                    )
                    reload()
                    QMessageBox.information(dlg, "Успех", "Сотрудник и учетная запись созданы!")
                except Exception as e:
                    QMessageBox.critical(dlg, "Ошибка", str(e))

        btn = QPushButton("+ Добавить сотрудника (создать учетку)")
        btn.clicked.connect(add)
        layout.addWidget(btn)
        reload()
        dlg.exec()

    def _build_history_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(10, 15, 10, 10)
        
        btn = QPushButton("🔄 Обновить историю")
        btn.setFixedWidth(200)
        layout.addWidget(btn)
        
        self.history = QTableWidget(0, 5)
        self.history.setHorizontalHeaderLabels(
            ["Дата", "Инв. №", "Модель", "Операция", "Сотрудник"]
        )
        self.history.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.history.setAlternatingRowColors(True)
        layout.addWidget(self.history)

        def reload():
            rows = services.list_operations()
            self.history.setRowCount(len(rows))
            for r, o in enumerate(rows):
                op_map = {"receipt": "Приход", "issue": "Выдача", "return": "Возврат"}
                op_text = op_map.get(o["op_type"], o["op_type"])
                values = [o["op_date"][:16], o["inventory_no"], o["model"],
                          op_text, o["employee_name"] or ""]
                for c, v in enumerate(values):
                    self.history.setItem(r, c, QTableWidgetItem(str(v)))

        btn.clicked.connect(reload)
        reload()
        return w

    def _build_reports_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(10, 15, 10, 10)

        layout.addWidget(QLabel("<b>Сводка по статусам:</b>"))
        self.summary_table = QTableWidget(0, 2)
        self.summary_table.setHorizontalHeaderLabels(["Статус", "Количество"])
        self.summary_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.summary_table.setMaximumHeight(150)
        self.summary_table.setAlternatingRowColors(True)
        layout.addWidget(self.summary_table)

        layout.addWidget(QLabel("<b>Техника на руках у сотрудников:</b>"))
        self.issued_table = QTableWidget(0, 4)
        self.issued_table.setHorizontalHeaderLabels(["Инв. №", "Модель", "Сотрудник", "Дата выдачи"])
        self.issued_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.issued_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.issued_table.setAlternatingRowColors(True)
        layout.addWidget(self.issued_table)

        btn_layout = QHBoxLayout()
        btn_refresh = QPushButton("🔄 Обновить")
        btn_refresh.clicked.connect(self.refresh_reports)
        
        btn_export = QPushButton("📊 Экспорт в Excel")
        btn_export.clicked.connect(self.on_export_excel)
        
        btn_backup = QPushButton("💾 Резервная копия")
        btn_backup.clicked.connect(self.on_backup_db)

        btn_layout.addWidget(btn_refresh)
        btn_layout.addWidget(btn_export)
        btn_layout.addWidget(btn_backup)
        layout.addLayout(btn_layout)

        self.refresh_reports()
        return w

    def refresh_reports(self):
        summary = reports.get_summary_by_status()
        self.summary_table.setRowCount(len(summary))
        for r, row in enumerate(summary):
            self.summary_table.setItem(r, 0, QTableWidgetItem(row["status"]))
            item_count = QTableWidgetItem(str(row["count"]))
            item_count.setTextAlignment(Qt.AlignCenter)
            self.summary_table.setItem(r, 1, item_count)

        issued = reports.get_issued_equipment()
        self.issued_table.setRowCount(len(issued))
        for r, row in enumerate(issued):
            values = [
                row["inventory_no"], row["model"],
                row["full_name"], (row["op_date"] or "")[:10]
            ]
            for c, v in enumerate(values):
                self.issued_table.setItem(r, c, QTableWidgetItem(str(v)))

    def on_export_excel(self):
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Сохранить отчёт", "Отчёт_по_технике.xlsx", "Excel Files (*.xlsx)"
        )
        if not filepath:
            return
        try:
            reports.export_to_excel(filepath)
            QMessageBox.information(self, "Успех", f"Отчёт сохранён:\n{filepath}")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить:\n{e}")

    def on_backup_db(self):
        try:
            path = reports.backup_db()
            QMessageBox.information(self, "Успех", f"Копия создана:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось создать копию:\n{e}")