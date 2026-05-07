from __future__ import annotations
from pathlib import Path

from app.core.file_indexer import FileIndexer
from app.core.hasher import Hasher
from app.core.photo_hasher import PhotoHasher
from app.core.photo_clusterer import PhotoClusterer
from app.models.photo_result import PhotoSubMode
from app.workers.base_worker import BaseWorker


class PhotoScanWorker(BaseWorker):
    def __init__(
        self,
        roots: list[Path],
        sub_mode: PhotoSubMode = PhotoSubMode.SIMILAR_CLUSTER,
        phash_algorithm: str = "phash",
        similarity_threshold: int = 10,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self._roots = roots
        self._sub_mode = sub_mode
        self._algorithm = phash_algorithm
        self._threshold = similarity_threshold

    def run(self) -> None:
        try:
            self.progress.emit(0, "Indexing photos…")
            indexer = FileIndexer()
            records = indexer.index_all(
                self._roots,
                self._cancel_event,
                lambda c, msg: self.progress.emit(0, msg),
                extensions_filter=FileIndexer.image_extensions(),
            )
            if self._cancel_event.is_set():
                self.finished_clean.emit()
                return

            total = len(records)
            self.progress.emit(5, f"Found {total:,} photos")

            clusterer = PhotoClusterer()

            if self._sub_mode == PhotoSubMode.EXACT_DUPLICATE:
                self.progress.emit(10, f"Hashing {total:,} photos…")
                hasher = Hasher()
                hasher.hash_files_parallel(
                    records, self._cancel_event,
                    lambda d, t: self._emit_progress(d, t, f"Hashing… {d:,}/{t:,}"),
                )
                if self._cancel_event.is_set():
                    self.finished_clean.emit()
                    return
                for g in clusterer.find_exact_duplicates(records):
                    self.result_ready.emit(g)

            else:
                self.progress.emit(10, f"Computing perceptual hashes for {total:,} photos…")
                phasher = PhotoHasher()
                hashes = phasher.hash_photos_parallel(
                    records,
                    algorithm=self._algorithm,
                    cancel_event=self._cancel_event,
                    progress_cb=lambda d, t: self._emit_progress(d, t, f"Hashing… {d:,}/{t:,}"),
                )
                if self._cancel_event.is_set():
                    self.finished_clean.emit()
                    return

                records_by_path = {r.path: r for r in records}
                self.progress.emit(90, "Clustering…")

                if self._sub_mode == PhotoSubMode.SAME_CONTENT:
                    groups = clusterer.find_same_content(hashes, records_by_path)
                elif self._sub_mode == PhotoSubMode.RESIZED:
                    groups = clusterer.find_resized(hashes, records_by_path)
                elif self._sub_mode == PhotoSubMode.SAME_ALBUM:
                    groups = clusterer.find_same_album(records, hashes, records_by_path)
                else:
                    groups = clusterer.cluster(
                        hashes, records_by_path,
                        max_distance=self._threshold,
                        sub_mode=self._sub_mode,
                    )

                for g in groups:
                    self.result_ready.emit(g)

            self.progress.emit(100, "Done")
        except Exception as exc:
            self.error_occurred.emit(str(exc))
        finally:
            self.finished_clean.emit()
