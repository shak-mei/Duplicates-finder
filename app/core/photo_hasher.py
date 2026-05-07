from __future__ import annotations
import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import imagehash
from PIL import Image

from app.models.file_record import FileRecord


def _compute(path: Path, algorithm: str, hash_size: int) -> imagehash.ImageHash | None:
    try:
        with Image.open(path) as img:
            img.load()
            if algorithm == "dhash":
                return imagehash.dhash(img, hash_size=hash_size)
            return imagehash.phash(img, hash_size=hash_size)
    except Exception:
        return None


class PhotoHasher:
    def compute_phash(self, path: Path, hash_size: int = 8) -> imagehash.ImageHash | None:
        return _compute(path, "phash", hash_size)

    def compute_dhash(self, path: Path, hash_size: int = 8) -> imagehash.ImageHash | None:
        return _compute(path, "dhash", hash_size)

    def hash_photos_parallel(
        self,
        records: list[FileRecord],
        algorithm: str = "phash",
        hash_size: int = 8,
        cancel_event: threading.Event | None = None,
        progress_cb: Callable[[int, int], None] | None = None,
        max_workers: int = 4,
    ) -> dict[Path, imagehash.ImageHash]:
        results: dict[Path, imagehash.ImageHash] = {}
        total = len(records)
        done = 0

        with ThreadPoolExecutor(max_workers=max_workers) as exe:
            futures = {
                exe.submit(_compute, r.path, algorithm, hash_size): r
                for r in records
            }
            for fut in as_completed(futures):
                if cancel_event and cancel_event.is_set():
                    exe.shutdown(wait=False, cancel_futures=True)
                    return results
                record = futures[fut]
                h = fut.result()
                if h is not None:
                    results[record.path] = h
                done += 1
                if progress_cb:
                    progress_cb(done, total)

        return results
