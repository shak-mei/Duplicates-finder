from __future__ import annotations
from pathlib import Path

from PyQt6.QtWidgets import (
    QComboBox, QFileDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QVBoxLayout, QWidget,
)

from app.core.scope_manager import ScopeManager
from app.ui.tabs.base_tab import BaseTab
from app.ui.widgets.onedrive_diff_view import OneDriveDiffView
from app.workers.base_worker import BaseWorker
from app.workers.onedrive_scan_worker import OneDriveScanWorker

_SUBMODES = [
    ("In Both (diff view)", "in_both"),
    ("Only on OneDrive",    "cloud_only"),
    ("Only Local",          "local_only"),
]


class OneDriveTab(BaseTab):
    def __init__(self, scope_manager: ScopeManager, parent=None) -> None:
        self._local_edit: QLineEdit | None = None
        self._cloud_edit: QLineEdit | None = None
        self._submode_combo: QComboBox | None = None
        super().__init__(scope_manager, parent)

    def _build_content(self) -> QWidget:
        container = QWidget()
        vbox = QVBoxLayout(container)
        vbox.setContentsMargins(0, 0, 0, 0)

        path_widget = QWidget()
        path_layout = QFormLayout(path_widget)

        self._local_edit = QLineEdit()
        self._local_edit.setPlaceholderText("Local folder path…")
        local_browse = QPushButton("Browse…")
        local_browse.clicked.connect(lambda: self._browse(self._local_edit))
        local_row = QWidget()
        lr = QHBoxLayout(local_row)
        lr.setContentsMargins(0, 0, 0, 0)
        lr.addWidget(self._local_edit)
        lr.addWidget(local_browse)

        self._cloud_edit = QLineEdit()
        self._cloud_edit.setPlaceholderText("OneDrive folder path…")
        cloud_browse = QPushButton("Browse…")
        cloud_browse.clicked.connect(lambda: self._browse(self._cloud_edit))
        cloud_row = QWidget()
        cr = QHBoxLayout(cloud_row)
        cr.setContentsMargins(0, 0, 0, 0)
        cr.addWidget(self._cloud_edit)
        cr.addWidget(cloud_browse)

        self._submode_combo = QComboBox()
        for label, _ in _SUBMODES:
            self._submode_combo.addItem(label)

        path_layout.addRow("Local folder:", local_row)
        path_layout.addRow("OneDrive folder:", cloud_row)
        path_layout.addRow("Sub-mode:", self._submode_combo)

        self._view = OneDriveDiffView()

        vbox.addWidget(path_widget)
        vbox.addWidget(self._view, stretch=1)
        return container

    def _browse(self, edit: QLineEdit) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Select Folder")
        if folder:
            edit.setText(folder)

    def _create_worker(self) -> BaseWorker | None:
        local_text = self._local_edit.text().strip() if self._local_edit else ""
        cloud_text = self._cloud_edit.text().strip() if self._cloud_edit else ""

        if not local_text or not cloud_text:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.information(
                self, "Missing paths",
                "Please set both the local folder and OneDrive folder paths."
            )
            return None

        idx = self._submode_combo.currentIndex() if self._submode_combo else 0
        _, sub_mode = _SUBMODES[idx]

        return OneDriveScanWorker(
            local_root=Path(local_text),
            onedrive_root=Path(cloud_text),
            sub_mode=sub_mode,
        )

    def _on_result(self, data: object) -> None:
        self._view.add_item(data)

    def _clear_results(self) -> None:
        self._view.clear()
