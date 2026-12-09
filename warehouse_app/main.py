import sys
from PySide6.QtWidgets import QApplication
from db import init_db
from ui.auth_window import AuthWindow
from ui.main_window import MainWindow
from styles import MAIN_STYLE

def main():
    init_db()
    app = QApplication(sys.argv)
    
    # Применяем глобальный стиль
    app.setStyleSheet(MAIN_STYLE)
    
    while True:
        auth = AuthWindow()
        if auth.exec() == AuthWindow.Accepted:
            win = MainWindow(user_role=auth.user_role, user_name=auth.user_name)
            win.show()
            
            exit_code = app.exec()
            
            if exit_code == 100:
                win.hide() 
                continue
            else:
                break
        else:
            break

if __name__ == "__main__":
    main()