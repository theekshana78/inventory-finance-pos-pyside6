import sys
from PySide6.QtWidgets import QApplication
from database.init_db import initialize_database
from database.connection import backup_database
from ui.main_window import MainWindow

def main():
    initialize_database()
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    exit_code = app.exec()
    backup_database()
    sys.exit(exit_code)

if __name__ == "__main__":
    main()