from __future__ import annotations
import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import xxhash

from app.models.file_record import FileRecord

_CHUNK = 65536


def _hash_path(path: Path) -> str:
    h = xxhash.xxh64()
    try:
        with open(path, "rb") as f:
            while chunk := f.read(_CHUNK):
                h.update(chunk)
        return h.hexdigest()
    except (PermissionError, OSError):
        return ""


class Hasher:
    def hash_file(self, path: Path) -> str:
        return _hash_path(path)

    def hash_files_parallel(
        self,
        records: list[FileRecord],
        cancel_event: threading.Event,
        progress_cb: Callable[[int, int], None] | None = None,
        max_workers: int = 4,
    ) -> None:
        total = len(records)
        done = 0
        with ThreadPoolExecutor(max_workers=max_workers) as exe:
            futures = {exe.submit(_hash_path, r.path): r for r in records}
            for fut in as_completed(futures):
                if cancel_event.is_set():
                    exe.shutdown(wait=False, cancel_futures=True)
                    return
                record = futures[fut]
                try:
                    record.content_hash = fut.result()
                except Exception:
                    record.content_hash = ""
                done += 1
                if progress_cb:
                    progress_cb(done, total)
