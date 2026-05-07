from __future__ import annotations
import datetime
from pathlib import Path

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QBrush, QColor, QDesktopServices
from PyQt6.QtWidgets import (
    QAbstractItemView, QHeaderView, QLabel, QMenu, QTreeWidget,
    QTreeWidgetItem, QVBoxLayout, QWidget,
)

from app.models.folder_result import FolderPairResult
from app.models.file_record import FileRecord

_GREEN = QBrush(QColor("#c8f7c5"))
_RED   = QBrush(QColor("#f7c5c5"))
_BLUE  = QBrush(QColor("#c5d9f7"))


def _fmt_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


class FolderTreeView(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self._count_label = QLabel("No results yet")
        self._tree = QTreeWidget()
        self._tree.setColumnCount(4)
        self._tree.setHeaderLabels(["Folder / File", "Match", "Size", "Path"])
        self._tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self._tree.header().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self._tree.setAlternatingRowColors(True)
        self._tree.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._tree.customContextMenuRequested.connect(self._context_menu)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._count_label)
        layout.addWidget(self._tree)

        self._pair_count = 0

    def clear(self) -> None:
        self._tree.clear()
        self._pair_count = 0
        self._count_label.setText("No results yet")

    def add_pair(self, result: FolderPairResult) -> None:
        self._pair_count += 1
        pct = f"{result.similarity_score * 100:.1f}%"
        top = QTreeWidgetItem(self._tree)
        top.setText(0, f"{result.folder_a.name}  ↔  {result.folder_b.name}")
        top.setText(1, pct)
        top.setText(3, f"{result.folder_a}  ↔  {result.folder_b}")
        top.setExpanded(False)

        for a_rec, b_rec in result.files_in_both:
            self._add_file_row(top, a_rec, "Both", _GREEN)
            self._add_file_row(top, b_rec, "Both", _GREEN)

        for r in result.files_in_a_only:
            self._add_file_row(top, r, "A only", _RED)

        for r in result.files_in_b_only:
            self._add_file_row(top, r, "B only", _BLUE)

        self._count_label.setText(f"{self._pair_count} folder pair(s) found")

    def _add_file_row(
        self,
        parent: QTreeWidgetItem,
        record: FileRecord,
        label: str,
        brush: QBrush,
    ) -> None:
        child = QTreeWidgetItem(parent)
        child.setText(0, record.path.name)
        child.setText(1, label)
        child.setText(2, _fmt_size(record.effective_size()))
        child.setText(3, str(record.path))
        child.setData(0, Qt.ItemDataRole.UserRole, str(record.path))
        for col in range(4):
            child.setBackground(col, brush)

    def _context_menu(self, pos) -> None:
        item = self._tree.itemAt(pos)
        if item is None or item.data(0, Qt.ItemDataRole.UserRole) is None:
            return
        path = Path(item.data(0, Qt.ItemDataRole.UserRole))
        menu = QMenu(self)
        menu.addAction("Open File", lambda: QDesktopServices.openUrl(
            QUrl.fromLocalFile(str(path))))
        menu.addAction("Open Containing Folder", lambda: QDesktopServices.openUrl(
            QUrl.fromLocalFile(str(path.parent))))
        if path.parent.parent != path.parent:
            menu.addAction("Open Parent of Folder", lambda: QDesktopServices.openUrl(
                QUrl.fromLocalFile(str(path.parent.parent))))
        menu.exec(self._tree.viewport().mapToGlobal(pos))
