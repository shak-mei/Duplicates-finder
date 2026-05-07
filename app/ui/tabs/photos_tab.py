from __future__ import annotations

from PyQt6.QtWidgets import (
    QComboBox, QHBoxLayout, QLabel, QSlider, QVBoxLayout, QWidget,
)
from PyQt6.QtCore import Qt

from app.core.scope_manager import ScopeManager
from app.models.photo_result import PhotoSubMode
from app.ui.tabs.base_tab import BaseTab
from app.ui.widgets.photo_grid_view import PhotoGridView
from app.ui.widgets.photo_compare_view import PhotoCompareView
from app.workers.base_worker import BaseWorker
from app.workers.photo_scan_worker import PhotoScanWorker

_SUBMODE_LABELS = [
    ("Exact Duplicate",   PhotoSubMode.EXACT_DUPLICATE),
    ("Same Content",      PhotoSubMode.SAME_CONTENT),
    ("Resized Version",   PhotoSubMode.RESIZED),
    ("Same Album",        PhotoSubMode.SAME_ALBUM),
    ("Similar Clusters",  PhotoSubMode.SIMILAR_CLUSTER),
]


class PhotosTab(BaseTab):
    def __init__(self, scope_manager: ScopeManager, parent=None) -> None:
        self._submode_combo: QComboBox | None = None
        self._threshold_slider: QSlider | None = None
        super().__init__(scope_manager, parent)

    def _build_content(self) -> QWidget:
        container = QWidget()
        vbox_layout = QVBoxLayout(container)
        vbox_layout.setContentsMargins(0, 0, 0, 0)

        controls = QWidget()
        controls_layout = QHBoxLayout(controls)
        controls_layout.setContentsMargins(0, 4, 0, 4)

        self._submode_combo = QComboBox()
        for label, _ in _SUBMODE_LABELS:
            self._submode_combo.addItem(label)
        self._submode_combo.currentIndexChanged.connect(self._on_submode_changed)

        self._threshold_label = QLabel("Similarity threshold: 10")
        self._threshold_slider = QSlider(Qt.Orientation.Horizontal)
        self._threshold_slider.setRange(1, 30)
        self._threshold_slider.setValue(10)
        self._threshold_slider.setFixedWidth(150)
        self._threshold_slider.valueChanged.connect(
            lambda v: self._threshold_label.setText(f"Similarity threshold: {v}")
        )

        controls_layout.addWidget(QLabel("Sub-mode:"))
        controls_layout.addWidget(self._submode_combo)
        controls_layout.addSpacing(20)
        controls_layout.addWidget(self._threshold_label)
        controls_layout.addWidget(self._threshold_slider)
        controls_layout.addStretch()

        self._view = PhotoGridView()
        vbox_layout.addWidget(controls)
        vbox_layout.addWidget(self._view, stretch=1)
        self._on_submode_changed(0)
        return container

    def _on_submode_changed(self, idx: int) -> None:
        is_cluster = (idx == len(_SUBMODE_LABELS) - 1)
        if self._threshold_slider:
            self._threshold_slider.setVisible(is_cluster)
        if self._threshold_label:
            self._threshold_label.setVisible(is_cluster)

    def _create_worker(self) -> BaseWorker:
        idx = self._submode_combo.currentIndex() if self._submode_combo else 0
        _, sub_mode = _SUBMODE_LABELS[idx]
        threshold = self._threshold_slider.value() if self._threshold_slider else 10
        return PhotoScanWorker(
            roots=self._sm.get_paths(),
            sub_mode=sub_mode,
            similarity_threshold=threshold,
        )

    def _on_result(self, data: object) -> None:
        self._view.add_group(data)

    def _clear_results(self) -> None:
        self._view.clear()
