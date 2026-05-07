from __future__ import annotations
import threading
from collections import defaultdict
from collections.abc import Callable
from pathlib import Path

from app.models.file_record import FileRecord
from app.models.folder_result import FolderPairResult


class FolderComparator:
    def compare_pair(
        self,
        folder_a: Path,
        folder_b: Path,
        records_a: list[FileRecord],
        records_b: list[FileRecord],
    ) -> FolderPairResult:
        hashes_a: dict[str, FileRecord] = {
            r.content_hash: r for r in records_a if r.content_hash
        }
        hashes_b: dict[str, FileRecord] = {
            r.content_hash: r for r in records_b if r.content_hash
        }

        set_a = set(hashes_a)
        set_b = set(hashes_b)
        intersection = set_a & set_b
        union = set_a | set_b

        score = len(intersection) / len(union) if union else 0.0

        files_in_both = [
            (hashes_a[h], hashes_b[h]) for h in intersection
        ]
        files_in_a_only = [hashes_a[h] for h in set_a - set_b]
        files_in_b_only = [hashes_b[h] for h in set_b - set_a]

        return FolderPairResult(
            folder_a=folder_a,
            folder_b=folder_b,
            similarity_score=score,
            files_in_a_only=files_in_a_only,
            files_in_b_only=files_in_b_only,
            files_in_both=files_in_both,
            hash_matches=len(intersection),
            total_unique=len(union),
        )

    def compare_all_pairs(
        self,
        folder_records: dict[Path, list[FileRecord]],
        cancel_event: threading.Event,
        progress_cb: Callable[[int, int], None] | None = None,
    ) -> list[FolderPairResult]:
        folders = list(folder_records.keys())
        total_pairs = len(folders) * (len(folders) - 1) // 2
        done = 0
        results: list[FolderPairResult] = []

        for i in range(len(folders)):
            for j in range(i + 1, len(folders)):
                if cancel_event.is_set():
                    return results
                result = self.compare_pair(
                    folders[i], folders[j],
                    folder_records[folders[i]],
                    folder_records[folders[j]],
                )
                results.append(result)
                done += 1
                if progress_cb:
                    progress_cb(done, total_pairs)

        return results
