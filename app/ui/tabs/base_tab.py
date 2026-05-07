from __future__ import annotations

from PyQt6.QtWidgets import (
    QHBoxLayout, QMessageBox, QPushButton, QVBoxLayout, QWidget,
)

from app.core.scope_manager import ScopeManager
from app.ui.widgets.progress_overlay import ProgressOverlay
from app.workers.base_worker import BaseWorker


class BaseTab(QWidget):
    def __init__(self, scope_manager: ScopeManager, parent=None) -> None:
        super().__init__(parent)
        self._sm = scope_manager
        self._worker: BaseWorker | None = None

        self._scan_btn = QPushButton("Scan")
        self._scan_btn.setFixedWidth(90)
        self._scan_btn.clicked.connect(self._start_scan)

        self._progress = ProgressOverlay()
        self._progress.cancel_requested.connect(self._cancel_scan)

        top_bar = QHBoxLayout()
        top_bar.addWidget(self._scan_btn)
        top_bar.addWidget(self._progress, stretch=1)

        self._content = self._build_content()

        layout = QVBoxLayout(self)
        layout.addLayout(top_bar)
        layout.addWidget(self._content, stretch=1)

    def _build_content(self) -> QWidget:
        raise NotImplementedError

    def _create_worker(self) -> BaseWorker | None:
        raise NotImplementedError

    def _on_result(self, data: object) -> None:
        pass

    def _start_scan(self) -> None:
        paths = self._sm.get_paths()
        if not paths:
            QMessageBox.information(self, "No locations", "Add at least one source folder first.")
            return

        self._clear_results()
        self._scan_btn.setEnabled(False)
        self._progress.start()

        self._worker = self._create_worker()
        if self._worker is None:
            self._scan_btn.setEnabled(True)
            self._progress.reset()
            return

        self._worker.progress.connect(self._progress.update)
        self._worker.result_ready.connect(self._on_result)
        self._worker.error_occurred.connect(self._on_error)
        self._worker.finished_clean.connect(self._on_finished)
        self._worker.start()

    def _cancel_scan(self) -> None:
        if self._worker and self._worker.isRunning():
            self._worker.cancel()

    def _on_error(self, message: str) -> None:
        QMessageBox.warning(self, "Scan Error", message)

    def _on_finished(self) -> None:
        self._scan_btn.setEnabled(True)
        last_msg = ""
        if self._worker:
            last_msg = ""
        self._progress.finish("Done")
        self._worker = None

    def _clear_results(self) -> None:
        pass
