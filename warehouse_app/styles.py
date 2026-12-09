MAIN_STYLE = """
QMainWindow {
    background-color: #f5f6fa;
}
QWidget {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 14px;
    color: #2f3640;
}
QTabWidget::pane {
    border: 1px solid #dcdde1;
    background-color: #ffffff;
    border-radius: 5px;
}
QTabBar::tab {
    background-color: #f5f6fa;
    border: 1px solid #dcdde1;
    padding: 8px 16px;
    margin-right: 2px;
    border-top-left-radius: 5px;
    border-top-right-radius: 5px;
}
QTabBar::tab:selected {
    background-color: #ffffff;
    border-bottom-color: #ffffff;
    font-weight: bold;
    color: #0097e6;
}
QLineEdit, QComboBox {
    border: 1px solid #dcdde1;
    border-radius: 4px;
    padding: 5px;
    background-color: #ffffff;
}
QLineEdit:focus, QComboBox:focus {
    border: 1px solid #0097e6;
}
QPushButton {
    background-color: #0097e6;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 6px 12px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #00a8ff;
}
QPushButton:pressed {
    background-color: #0084b4;
}
QPushButton#btn_danger {
    background-color: #e84118;
}
QPushButton#btn_danger:hover {
    background-color: #c23616;
}
QTableWidget {
    border: 1px solid #dcdde1;
    border-radius: 4px;
    background-color: #ffffff;
    gridline-color: #f1f2f6;
    alternate-background-color: #f8f9fa;
}
QHeaderView::section {
    background-color: #f1f2f6;
    padding: 6px;
    border: none;
    border-bottom: 1px solid #dcdde1;
    font-weight: bold;
}
"""

AUTH_STYLE = """
QDialog {
    background-color: #ffffff;
}
QLabel#title {
    font-size: 22px;
    font-weight: bold;
    color: #0097e6;
    margin-bottom: 20px;
}
"""