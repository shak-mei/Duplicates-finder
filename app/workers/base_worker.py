from __future__ import annotations
import threading

from PyQt6.QtCore import QThread, pyqtSignal


class BaseWorker(QThread):
    progress = pyqtSignal(int, str)
    result_ready = pyqtSignal(object)
    error_occurred = pyqtSignal(str)
    finished_clean = pyqtSignal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._cancel_event = threading.Event()

    def cancel(self) -> None:
        self._cancel_event.set()

    def run(self) -> None:
        raise NotImplementedError

    def _emit_progress(self, done: int, total: int, message: str = "") -> None:
        pct = int(done * 100 / total) if total > 0 else 0
        self.progress.emit(pct, message)
