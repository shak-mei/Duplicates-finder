from __future__ import annotations
from pathlib import Path

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QFileDialog, QHBoxLayout, QLabel, QListWidget, QPushButton,
    QVBoxLayout, QWidget,
)

from app.core.scope_manager import ScopeManager


class ScopePanel(QWidget):
    scope_changed = pyqtSignal(list)

    def __init__(self, scope_manager: ScopeManager, parent=None) -> None:
        super().__init__(parent)
        self._sm = scope_manager

        self._list = QListWidget()
        self._list.setMaximumHeight(120)

        add_btn = QPushButton("+ Add Folder")
        add_btn.clicked.connect(self._add_folder)

        remove_btn = QPushButton("Remove Selected")
        remove_btn.clicked.connect(self._remove_selected)

        clear_btn = QPushButton("Clear All")
        clear_btn.clicked.connect(self._clear_all)

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(remove_btn)
        btn_layout.addWidget(clear_btn)
        btn_layout.addStretch()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.addWidget(QLabel("Source Locations:"))
        layout.addWidget(self._list)
        layout.addLayout(btn_layout)

    def _add_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Select Folder")
        if folder:
            p = Path(folder)
            self._sm.add_path(p)
            self._refresh()

    def _remove_selected(self) -> None:
        for item in self._list.selectedItems():
            self._sm.remove_path(Path(item.text()))
        self._refresh()

    def _clear_all(self) -> None:
        self._sm.clear()
        self._refresh()

    def _refresh(self) -> None:
        self._list.clear()
        for p in self._sm.get_paths():
            self._list.addItem(str(p))
        self.scope_changed.emit(self._sm.get_paths())
