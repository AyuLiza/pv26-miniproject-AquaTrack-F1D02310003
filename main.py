import sys
import os

# biar folder project bisa kebaca
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("AquaTrack - Water Intake Tracker")
    app.setFont(QFont("Segoe UI", 13))  

    # load file QSS buat styling UI
    qss_path = os.path.join(BASE_DIR, "styles", "style.qss")
    try:
        with open(qss_path, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        print(f"Warning: style.qss tidak ditemukan di {qss_path}")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())  


if __name__ == "__main__":
    main()