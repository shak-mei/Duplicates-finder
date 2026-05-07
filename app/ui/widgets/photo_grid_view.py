from __future__ import annotations
import datetime
from pathlib import Path

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDesktopServices, QPixmap
from PyQt6.QtWidgets import (
    QAbstractScrollArea, QFrame, QHBoxLayout, QLabel, QMenu,
    QScrollArea, QSizePolicy, QVBoxLayout, QWidget,
)

from app.models.photo_result import PhotoGroup
from app.models.file_record import FileRecord

_THUMB_SIZE = 150


def _fmt_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


class _ThumbCard(QFrame):
    def __init__(self, record: FileRecord, parent=None) -> None:
        super().__init__(parent)
        self._record = record
        self.setFrameShape(QFrame.Shape.Box)
        self.setFixedWidth(_THUMB_SIZE + 16)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._context_menu)

        self._thumb = QLabel()
        self._thumb.setFixedSize(_THUMB_SIZE, _THUMB_SIZE)
        self._thumb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._thumb.setScaledContents(False)
        self._load_thumb()

        name_label = QLabel(record.path.name)
        name_label.setWordWrap(True)
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_label.setMaximumWidth(_THUMB_SIZE + 8)

        size_label = QLabel(_fmt_size(record.effective_size()))
        size_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.addWidget(self._thumb)
        layout.addWidget(name_label)
        layout.addWidget(size_label)

    def _load_thumb(self) -> None:
        pix = QPixmap(str(self._record.path))
        if not pix.isNull():
            pix = pix.scaled(
                _THUMB_SIZE, _THUMB_SIZE,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            self._thumb.setPixmap(pix)
        else:
            self._thumb.setText("(no preview)")

    def _context_menu(self, pos) -> None:
        path = self._record.path
        menu = QMenu(self)
        menu.addAction("Open Photo", lambda: QDesktopServices.openUrl(
            QUrl.fromLocalFile(str(path))))
        menu.addAction("Open Containing Folder", lambda: QDesktopServices.openUrl(
            QUrl.fromLocalFile(str(path.parent))))
        if path.parent.parent != path.parent:
            menu.addAction("Open Parent of Folder", lambda: QDesktopServices.openUrl(
                QUrl.fromLocalFile(str(path.parent.parent))))
        menu.exec(self.mapToGlobal(pos))


class PhotoGridView(QScrollArea):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._container = QWidget()
        self._layout = QVBoxLayout(self._container)
        self._layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.setWidget(self._container)

        self._group_count = 0
        self._count_label = QLabel("No results yet")
        self._layout.addWidget(self._count_label)

    def clear(self) -> None:
        while self._layout.count():
            item = self._layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._group_count = 0
        self._count_label = QLabel("No results yet")
        self._layout.addWidget(self._count_label)

    def add_group(self, group: PhotoGroup) -> None:
        self._group_count += 1

        header = QLabel(
            f"Group {self._group_count} — {group.sub_mode.value.replace('_', ' ').title()}"
            + (f"  ({group.similarity_score*100:.0f}% similar)" if group.similarity_score is not None else "")
        )
        header.setStyleSheet("font-weight: bold; margin-top: 8px;")

        row_widget = QWidget()
        row_layout = QHBoxLayout(row_widget)
        row_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
        row_layout.setContentsMargins(0, 0, 0, 0)

        for record in group.members:
            card = _ThumbCard(record)
            row_layout.addWidget(card)

        self._layout.addWidget(header)
        self._layout.addWidget(row_widget)
        self._count_label.setText(f"{self._group_count} group(s) found")
