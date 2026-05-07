from __future__ import annotations

from PyQt6.QtWidgets import QWidget

from app.core.scope_manager import ScopeManager
from app.ui.tabs.base_tab import BaseTab
from app.ui.widgets.file_group_view import FileGroupView
from app.workers.base_worker import BaseWorker
from app.workers.file_scan_worker import FileScanWorker


class FilesTab(BaseTab):
    def __init__(self, scope_manager: ScopeManager, parent=None) -> None:
        super().__init__(scope_manager, parent)

    def _build_content(self) -> QWidget:
        self._view = FileGroupView()
        return self._view

    def _create_worker(self) -> BaseWorker:
        return FileScanWorker(roots=self._sm.get_paths())

    def _on_result(self, data: object) -> None:
        self._view.add_group(data)

    def _clear_results(self) -> None:
        self._view.clear()
