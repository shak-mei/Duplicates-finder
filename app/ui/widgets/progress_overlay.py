from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QHBoxLayout, QLabel, QProgressBar, QPushButton, QWidget,
)


class ProgressOverlay(QWidget):
    cancel_requested = pyqtSignal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._bar = QProgressBar()
        self._bar.setRange(0, 0)
        self._bar.setFixedHeight(16)

        self._label = QLabel("Ready")
        self._label.setMinimumWidth(250)

        self._cancel_btn = QPushButton("Cancel")
        self._cancel_btn.setFixedWidth(70)
        self._cancel_btn.clicked.connect(self.cancel_requested)
        self._cancel_btn.setVisible(False)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._bar, stretch=1)
        layout.addWidget(self._label)
        layout.addWidget(self._cancel_btn)

    def start(self) -> None:
        self._bar.setRange(0, 0)
        self._label.setText("Starting…")
        self._cancel_btn.setVisible(True)

    def update(self, percent: int, message: str) -> None:
        if percent > 0:
            self._bar.setRange(0, 100)
            self._bar.setValue(percent)
        else:
            self._bar.setRange(0, 0)
        self._label.setText(message)

    def finish(self, message: str = "Done") -> None:
        self._bar.setRange(0, 100)
        self._bar.setValue(100)
        self._label.setText(message)
        self._cancel_btn.setVisible(False)

    def reset(self) -> None:
        self._bar.setRange(0, 0)
        self._bar.setValue(0)
        self._label.setText("Ready")
        self._cancel_btn.setVisible(False)
