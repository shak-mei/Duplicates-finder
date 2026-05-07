from __future__ import annotations

from PyQt6.QtWidgets import QMainWindow, QTabWidget, QVBoxLayout, QWidget

from app.core.scope_manager import ScopeManager
from app.ui.scope_panel import ScopePanel
from app.ui.tabs.files_tab import FilesTab
from app.ui.tabs.folders_tab import FoldersTab
from app.ui.tabs.photos_tab import PhotosTab
from app.ui.tabs.onedrive_tab import OneDriveTab


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Duplicate Finder")
        self.resize(1100, 750)

        self._sm = ScopeManager()

        self._scope_panel = ScopePanel(self._sm)

        self._tabs = QTabWidget()
        self._tabs.addTab(FilesTab(self._sm),    "File Compare")
        self._tabs.addTab(FoldersTab(self._sm),  "Folders Compare")
        self._tabs.addTab(PhotosTab(self._sm),   "Photos Compare")
        self._tabs.addTab(OneDriveTab(self._sm), "OneDrive Compare")

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.addWidget(self._scope_panel)
        layout.addWidget(self._tabs, stretch=1)

        self.setCentralWidget(central)
