from __future__ import annotations

from PyQt6.QtWidgets import QWidget

from app.core.scope_manager import ScopeManager
from app.ui.tabs.base_tab import BaseTab
from app.ui.widgets.folder_tree_view import FolderTreeView
from app.workers.base_worker import BaseWorker
from app.workers.folder_scan_worker import FolderScanWorker


class FoldersTab(BaseTab):
    def __init__(self, scope_manager: ScopeManager, parent=None) -> None:
        super().__init__(scope_manager, parent)

    def _build_content(self) -> QWidget:
        self._view = FolderTreeView()
        return self._view

    def _create_worker(self) -> BaseWorker | None:
        paths = self._sm.get_paths()
        if len(paths) < 2:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.information(
                self, "Need 2+ folders",
                "Add at least two source folders to compare."
            )
            return None
        return FolderScanWorker(roots=paths)

    def _on_result(self, data: object) -> None:
        self._view.add_pair(data)

    def _clear_results(self) -> None:
        self._view.clear()
