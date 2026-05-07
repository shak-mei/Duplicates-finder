from __future__ import annotations
from pathlib import Path

from app.core.onedrive_inspector import OneDriveInspector
from app.workers.base_worker import BaseWorker


class OneDriveScanWorker(BaseWorker):
    def __init__(
        self,
        local_root: Path,
        onedrive_root: Path,
        sub_mode: str = "in_both",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self._local_root = local_root
        self._onedrive_root = onedrive_root
        self._sub_mode = sub_mode

    def run(self) -> None:
        try:
            self.progress.emit(0, "Scanning…")
            inspector = OneDriveInspector()
            count = 0
            for item in inspector.compare_local_vs_cloud(
                self._local_root,
                self._onedrive_root,
                self._cancel_event,
                lambda i, msg: self.progress.emit(0, msg),
            ):
                if self._cancel_event.is_set():
                    break
                if self._sub_mode == "local_only" and item.status.value != "local_only":
                    continue
                if self._sub_mode == "cloud_only" and item.status.value != "cloud_only":
                    continue
                if self._sub_mode == "in_both" and item.status.value != "in_both":
                    continue
                self.result_ready.emit(item)
                count += 1

            self.progress.emit(100, f"Done — {count:,} items")
        except Exception as exc:
            self.error_occurred.emit(str(exc))
        finally:
            self.finished_clean.emit()
