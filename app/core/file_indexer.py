from __future__ import annotations
import os
import threading
from collections.abc import Callable, Generator
from pathlib import Path

from app.models.file_record import FileRecord

_IMAGE_EXTS = frozenset({
    ".jpg", ".jpeg", ".png", ".gif", ".bmp",
    ".tiff", ".tif", ".webp", ".heic", ".heif",
})


class FileIndexer:
    def index(
        self,
        roots: list[Path],
        cancel_event: threading.Event,
        progress_cb: Callable[[int, str], None] | None = None,
        extensions_filter: frozenset[str] | None = None,
    ) -> Generator[FileRecord, None, None]:
        count = 0
        for root in roots:
            yield from self._walk(
                root, cancel_event, extensions_filter,
                lambda c, r: progress_cb(c, r) if progress_cb else None,
                [count],
            )

    def _walk(
        self,
        root: Path,
        cancel_event: threading.Event,
        ext_filter: frozenset[str] | None,
        progress_cb: Callable[[int, str], None],
        counter: list[int],
    ) -> Generator[FileRecord, None, None]:
        try:
            with os.scandir(root) as it:
                for entry in it:
                    if cancel_event.is_set():
                        return
                    try:
                        if entry.is_dir(follow_symlinks=False):
                            yield from self._walk(
                                Path(entry.path), cancel_event, ext_filter,
                                progress_cb, counter,
                            )
                        elif entry.is_file(follow_symlinks=False):
                            if ext_filter is not None:
                                ext = os.path.splitext(entry.name)[1].lower()
                                if ext not in ext_filter:
                                    continue
                            stat = entry.stat(follow_symlinks=False)
                            counter[0] += 1
                            if counter[0] % 500 == 0:
                                progress_cb(counter[0], f"Indexing… {counter[0]:,} files found")
                            yield FileRecord(
                                path=Path(entry.path),
                                size=stat.st_size,
                                mtime=stat.st_mtime,
                            )
                    except (PermissionError, OSError):
                        continue
        except (PermissionError, OSError):
            return

    def index_all(
        self,
        roots: list[Path],
        cancel_event: threading.Event,
        progress_cb: Callable[[int, str], None] | None = None,
        extensions_filter: frozenset[str] | None = None,
    ) -> list[FileRecord]:
        return list(self.index(roots, cancel_event, progress_cb, extensions_filter))

    @staticmethod
    def image_extensions() -> frozenset[str]:
        return _IMAGE_EXTS
