from __future__ import annotations
import datetime
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QScrollArea, QSizePolicy,
    QSplitter, QTextEdit, QVBoxLayout, QWidget,
)

from app.models.file_record import FileRecord


def _fmt_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def _fmt_time(ts: float) -> str:
    return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")


def _read_exif(path: Path) -> dict[str, str]:
    try:
        import piexif
        data = piexif.load(str(path))
        result: dict[str, str] = {}
        for ifd_name, ifd in data.items():
            if not isinstance(ifd, dict):
                continue
            for tag, value in ifd.items():
                tag_name = piexif.TAGS.get(ifd_name, {}).get(tag, {}).get("name", str(tag))
                if isinstance(value, bytes):
                    try:
                        value = value.decode("utf-8", errors="replace").strip("\x00")
                    except Exception:
                        value = repr(value)
                result[f"{ifd_name}/{tag_name}"] = str(value)
        return result
    except Exception:
        return {}


class PhotoCompareView(QDialog):
    def __init__(self, records: list[FileRecord], parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Photo Comparison")
        self.resize(1000, 600)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        for record in records[:4]:
            panel = self._build_panel(record)
            splitter.addWidget(panel)

        layout = QVBoxLayout(self)
        layout.addWidget(splitter)

    def _build_panel(self, record: FileRecord) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)

        # Image
        img_label = QLabel()
        img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pix = QPixmap(str(record.path))
        if not pix.isNull():
            pix = pix.scaled(
                400, 400,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            img_label.setPixmap(pix)
        else:
            img_label.setText("(no preview)")
        layout.addWidget(img_label)

        # Metadata
        info: list[str] = [
            f"Name:  {record.path.name}",
            f"Size:  {_fmt_size(record.effective_size())}",
            f"Modified:  {_fmt_time(record.effective_mtime())}",
            f"Path:  {record.path}",
            "",
        ]
        exif = _read_exif(record.path)
        for k, v in list(exif.items())[:30]:
            info.append(f"{k}: {v}")

        meta = QTextEdit("\n".join(info))
        meta.setReadOnly(True)
        meta.setMaximumHeight(200)
        layout.addWidget(meta)

        return w
