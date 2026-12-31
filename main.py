import os
import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from database.init_db import initialize_database
from database.connection import backup_database
from ui.main_window import MainWindow


def resource_path(relative_path: str) -> str:
    """PyInstaller .exe එක ඇතුළෙත්, normal run කරද්දීත් icon path එක හරියට ගන්න."""
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)


def main():
    initialize_database()
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(resource_path("app.ico")))
    window = MainWindow()
    window.show()
    exit_code = app.exec()
    backup_database()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()