import hashlib
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit, QPushButton, 
    QMessageBox, QLabel
)
from PySide6.QtCore import Qt
from db import get_conn
from styles import AUTH_STYLE

class AuthWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Вход в систему")
        self.setFixedSize(400, 280)
        self.setStyleSheet(AUTH_STYLE)
        self.user_role = None
        self.user_name = None
        self.user_login = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        
        title = QLabel("📦 Учёт техники")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        form = QFormLayout()
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("admin")
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("admin")
        
        form.addRow("Логин:", self.username_input)
        form.addRow("Пароль:", self.password_input)
        layout.addLayout(form)

        layout.addSpacing(20)

        btn_login = QPushButton("Войти")
        btn_login.clicked.connect(self.check_login)
        layout.addWidget(btn_login)

        self.password_input.returnPressed.connect(self.check_login)

    def check_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "Ошибка", "Введите логин и пароль.")
            return

        pwd_hash = hashlib.sha256(password.encode()).hexdigest()

        with get_conn() as conn:
            user = conn.execute(
                """
                SELECT u.role, u.username, e.full_name 
                FROM users u
                LEFT JOIN employees e ON e.id = u.employee_id
                WHERE u.username = ? AND u.password_hash = ?
                """,
                (username, pwd_hash)
            ).fetchone()

        if user:
            self.user_role = user["role"]
            self.user_login = user["username"]
            self.user_name = user["full_name"] or user["username"]
            self.accept()
        else:
            QMessageBox.critical(self, "Ошибка", "Неверный логин или пароль.")