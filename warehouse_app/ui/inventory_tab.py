from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox
)
from PySide6.QtCore import Qt
import services

class InventoryTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("<b>Инвентаризация:</b> Наведите сканер на технику или введите инв. номер вручную."))

        input_layout = QHBoxLayout()
        self.scan_input = QLineEdit()
        self.scan_input.setPlaceholderText("Инв. номер или штрихкод...")
        self.scan_input.returnPressed.connect(self.add_to_check)
        btn_add = QPushButton("Добавить в список")
        btn_add.clicked.connect(self.add_to_check)
        
        input_layout.addWidget(self.scan_input, 1)
        input_layout.addWidget(btn_add)
        layout.addLayout(input_layout)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Инв. №", "Модель", "Статус в базе", "Результат"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        btn_clear = QPushButton("Очистить список")
        btn_clear.clicked.connect(self.clear_table)
        btn_check = QPushButton("Завершить и сверить")
        btn_check.clicked.connect(self.finish_inventory)
        
        btn_layout.addWidget(btn_clear)
        btn_layout.addWidget(btn_check)
        layout.addLayout(btn_layout)

    def add_to_check(self):
        code = self.scan_input.text().strip()
        self.scan_input.clear()
        if not code:
            return

        rows = services.list_equipment(search=code)
        
        if rows:
            eq = rows[0]
            result = "Найдено"
            inv = eq["inventory_no"]
            model = eq["model"]
            status = services.STATUS_LABELS.get(eq["status"], eq["status"])
        else:
            result = "НЕ НАЙДЕНО В БАЗЕ"
            inv = code
            model = "-"
            status = "-"

        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem(inv))
        self.table.setItem(row, 1, QTableWidgetItem(model))
        self.table.setItem(row, 2, QTableWidgetItem(status))
        
        item_result = QTableWidgetItem(result)
        if result != "Найдено":
            item_result.setForeground(Qt.red)
        self.table.setItem(row, 3, item_result)

    def clear_table(self):
        self.table.setRowCount(0)

    def finish_inventory(self):
        if self.table.rowCount() == 0:
            QMessageBox.information(self, "Инвентаризация", "Список пуст.")
            return

        not_found = 0
        for r in range(self.table.rowCount()):
            if self.table.item(r, 3).text() != "Найдено":
                not_found += 1

        msg = f"Инвентаризация завершена.\nВсего отсканировано: {self.table.rowCount()}\n"
        if not_found > 0:
            msg += f"Не найдено в базе: {not_found} (выделены красным)"
        else:
            msg += "Все единицы техники успешно найдены!"

        QMessageBox.information(self, "Результат", msg)