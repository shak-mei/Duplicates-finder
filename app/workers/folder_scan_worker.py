from __future__ import annotations
from collections import defaultdict
from pathlib import Path

from app.core.file_indexer import FileIndexer
from app.core.hasher import Hasher
from app.core.folder_comparator import FolderComparator
from app.workers.base_worker import BaseWorker


class FolderScanWorker(BaseWorker):
    def __init__(self, roots: list[Path], parent=None) -> None:
        super().__init__(parent)
        self._roots = roots

    def run(self) -> None:
        try:
            self.progress.emit(0, "Indexing files…")
            indexer = FileIndexer()
            records = indexer.index_all(
                self._roots,
                self._cancel_event,
                lambda c, msg: self.progress.emit(0, msg),
            )
            if self._cancel_event.is_set():
                self.finished_clean.emit()
                return

            total = len(records)
            self.progress.emit(5, f"Hashing {total:,} files…")

            hasher = Hasher()
            hasher.hash_files_parallel(
                records,
                self._cancel_event,
                progress_cb=lambda done, tot: self._emit_progress(
                    done, tot, f"Hashing… {done:,} / {tot:,}"
                ),
            )
            if self._cancel_event.is_set():
                self.finished_clean.emit()
                return

            self.progress.emit(90, "Comparing folders…")
            folder_records: dict[Path, list] = defaultdict(list)
            for r in records:
                for root in self._roots:
                    try:
                        r.path.relative_to(root)
                        folder_records[root].append(r)
                        break
                    except ValueError:
                        continue

            comparator = FolderComparator()
            pairs = comparator.compare_all_pairs(
                folder_records,
                self._cancel_event,
                progress_cb=lambda done, tot: self._emit_progress(
                    done, tot, f"Comparing folders… {done}/{tot}"
                ),
            )

            for pair in pairs:
                self.result_ready.emit(pair)

            self.progress.emit(100, "Done")
        except Exception as exc:
            self.error_occurred.emit(str(exc))
        finally:
            self.finished_clean.emit()
