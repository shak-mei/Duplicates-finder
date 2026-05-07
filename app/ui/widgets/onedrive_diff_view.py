from __future__ import annotations
import datetime
from pathlib import Path

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QBrush, QColor, QDesktopServices
from PyQt6.QtWidgets import (
    QAbstractItemView, QHeaderView, QLabel, QMenu, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget,
)

from app.models.onedrive_result import OneDriveItemResult, OneDriveStatus

_STATUS_COLORS = {
    OneDriveStatus.LOCAL_ONLY:  QBrush(QColor("#fff3cd")),
    OneDriveStatus.CLOUD_ONLY:  QBrush(QColor("#cce5ff")),
    OneDriveStatus.IN_BOTH:     QBrush(QColor("#ffffff")),
}
_DIFF_COLOR = QBrush(QColor("#f8d7da"))


def _fmt_size(n: int | None) -> str:
    if n is None:
        return "—"
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def _fmt_time(ts: float | None) -> str:
    if ts is None:
        return "—"
    return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M")


_COLS = ["Relative Path", "Status", "Local Size", "Cloud Size", "Local Modified", "Cloud Modified"]


class OneDriveDiffView(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self._count_label = QLabel("No results yet")
        self._table = QTableWidget(0, len(_COLS))
        self._table.setHorizontalHeaderLabels(_COLS)
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self._table.setAlternatingRowColors(False)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._table.customContextMenuRequested.connect(self._context_menu)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._count_label)
        layout.addWidget(self._table)

    def clear(self) -> None:
        self._table.setRowCount(0)
        self._count_label.setText("No results yet")

    def add_item(self, item: OneDriveItemResult) -> None:
        row = self._table.rowCount()
        self._table.insertRow(row)

        status_text = item.status.value.replace("_", " ").title()
        local_size = item.local_record.effective_size() if item.local_record else None
        cloud_size = item.cloud_record.effective_size() if item.cloud_record else None
        local_mtime = item.local_record.effective_mtime() if item.local_record else None
        cloud_mtime = item.cloud_record.effective_mtime() if item.cloud_record else None

        values = [
            item.relative_path,
            status_text,
            _fmt_size(local_size),
            _fmt_size(cloud_size),
            _fmt_time(local_mtime),
            _fmt_time(cloud_mtime),
        ]

        brush = _DIFF_COLOR if item.has_metadata_diff else _STATUS_COLORS.get(item.status, QBrush())

        for col, val in enumerate(values):
            cell = QTableWidgetItem(val)
            cell.setBackground(brush)
            if col == 0:
                cell.setData(Qt.ItemDataRole.UserRole, item)
            self._table.setItem(row, col, cell)

        self._count_label.setText(f"{row + 1} item(s)")

    def _context_menu(self, pos) -> None:
        row = self._table.rowAt(pos.y())
        if row < 0:
            return
        cell = self._table.item(row, 0)
        if cell is None:
            return
        item: OneDriveItemResult | None = cell.data(Qt.ItemDataRole.UserRole)
        if item is None:
            return

        menu = QMenu(self)

        if item.local_record:
            path = item.local_record.path
            menu.addAction("Open Local File", lambda: QDesktopServices.openUrl(
                QUrl.fromLocalFile(str(path))))
            menu.addAction("Open Local Folder", lambda: QDesktopServices.openUrl(
                QUrl.fromLocalFile(str(path.parent))))
            if path.parent.parent != path.parent:
                menu.addAction("Open Parent of Local Folder", lambda: QDesktopServices.openUrl(
                    QUrl.fromLocalFile(str(path.parent.parent))))

        if item.cloud_record:
            cloud_path = item.cloud_record.path
            menu.addAction("Open OneDrive Folder", lambda: QDesktopServices.openUrl(
                QUrl.fromLocalFile(str(cloud_path.parent))))

        menu.exec(self._table.viewport().mapToGlobal(pos))
