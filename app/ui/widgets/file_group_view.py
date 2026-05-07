from __future__ import annotations
import datetime
from pathlib import Path

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QAbstractItemView, QHeaderView, QLabel, QMenu, QTreeWidget, QTreeWidgetItem,
    QVBoxLayout, QWidget,
)

from app.models.file_record import FileRecord


def _fmt_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} PB"


def _fmt_time(ts: float) -> str:
    return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M")


class FileGroupView(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self._count_label = QLabel("No duplicates found yet")
        self._tree = QTreeWidget()
        self._tree.setColumnCount(4)
        self._tree.setHeaderLabels(["Name", "Size", "Modified", "Path"])
        self._tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self._tree.header().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self._tree.setAlternatingRowColors(True)
        self._tree.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self._tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._tree.customContextMenuRequested.connect(self._context_menu)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._count_label)
        layout.addWidget(self._tree)

        self._group_count = 0
        self._file_count = 0

    def clear(self) -> None:
        self._tree.clear()
        self._group_count = 0
        self._file_count = 0
        self._count_label.setText("No duplicates found yet")

    def add_group(self, records: list[FileRecord]) -> None:
        self._group_count += 1
        self._file_count += len(records)

        group_item = QTreeWidgetItem(self._tree)
        group_item.setText(0, f"Group {self._group_count}  ({len(records)} files)")
        group_item.setExpanded(True)
        group_item.setFlags(group_item.flags() & ~Qt.ItemFlag.ItemIsSelectable)

        for r in records:
            child = QTreeWidgetItem(group_item)
            child.setText(0, r.path.name)
            child.setText(1, _fmt_size(r.effective_size()))
            child.setText(2, _fmt_time(r.effective_mtime()))
            child.setText(3, str(r.path))
            child.setData(0, Qt.ItemDataRole.UserRole, str(r.path))

        self._count_label.setText(
            f"{self._group_count} duplicate groups  |  {self._file_count} files"
        )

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
