from __future__ import annotations
import ctypes
import os
import threading
from collections.abc import Callable, Generator
from pathlib import Path

from app.models.file_record import FileRecord
from app.models.onedrive_result import OneDriveItemResult, OneDriveStatus

_RECALL_ON_DATA_ACCESS = 0x00400000
_RECALL_ON_OPEN = 0x00040000
_INVALID_ATTRS = 0xFFFFFFFF


class OneDriveInspector:
    def is_placeholder(self, path: Path) -> bool:
        try:
            attrs = ctypes.windll.kernel32.GetFileAttributesW(str(path))
            if attrs == _INVALID_ATTRS:
                return False
            return bool(attrs & (_RECALL_ON_DATA_ACCESS | _RECALL_ON_OPEN))
        except Exception:
            return False

    def build_record(self, path: Path) -> FileRecord:
        try:
            s = path.stat()
            is_ph = self.is_placeholder(path)
            return FileRecord(
                path=path,
                size=s.st_size,
                mtime=s.st_mtime,
                is_onedrive_placeholder=is_ph,
                onedrive_cloud_size=s.st_size if is_ph else None,
                onedrive_cloud_mtime=s.st_mtime if is_ph else None,
            )
        except (PermissionError, OSError):
            return FileRecord(path=path, size=0, mtime=0.0)

    def _scan_tree(
        self,
        root: Path,
        cancel_event: threading.Event,
    ) -> dict[str, FileRecord]:
        result: dict[str, FileRecord] = {}
        try:
            root_str = str(root)
            for dirpath, _dirnames, filenames in os.walk(root_str):
                if cancel_event.is_set():
                    return result
                for fname in filenames:
                    fpath = Path(dirpath) / fname
                    try:
                        rel = str(fpath.relative_to(root))
                        record = self.build_record(fpath)
                        result[rel] = record
                    except (ValueError, OSError, PermissionError):
                        continue
        except (PermissionError, OSError):
            pass
        return result

    def compare_local_vs_cloud(
        self,
        local_root: Path,
        onedrive_root: Path,
        cancel_event: threading.Event,
        progress_cb: Callable[[int, str], None] | None = None,
    ) -> Generator[OneDriveItemResult, None, None]:
        local_map = self._scan_tree(local_root, cancel_event)
        if cancel_event.is_set():
            return
        cloud_map = self._scan_tree(onedrive_root, cancel_event)

        all_keys = sorted(set(local_map) | set(cloud_map))
        for i, rel in enumerate(all_keys):
            if cancel_event.is_set():
                return
            local_rec = local_map.get(rel)
            cloud_rec = cloud_map.get(rel)

            if local_rec and not cloud_rec:
                status = OneDriveStatus.LOCAL_ONLY
                has_diff = False
            elif cloud_rec and not local_rec:
                status = OneDriveStatus.CLOUD_ONLY
                has_diff = False
            else:
                status = OneDriveStatus.IN_BOTH
                has_diff = (
                    local_rec.effective_size() != cloud_rec.effective_size()
                    or abs(local_rec.effective_mtime() - cloud_rec.effective_mtime()) > 2.0
                )

            if progress_cb:
                progress_cb(i, f"Comparing {rel}")

            yield OneDriveItemResult(
                relative_path=rel,
                status=status,
                local_record=local_rec,
                cloud_record=cloud_rec,
                has_metadata_diff=has_diff,
            )
