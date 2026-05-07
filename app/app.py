from __future__ import annotations
import sys

from PyQt6.QtWidgets import QApplication

from app.ui.main_window import MainWindow


def run() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("Duplicate Finder")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
