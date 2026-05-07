from __future__ import annotations
from collections import defaultdict
from pathlib import Path

import imagehash

from app.models.file_record import FileRecord
from app.models.photo_result import PhotoGroup, PhotoSubMode


class _UnionFind:
    def __init__(self) -> None:
        self._parent: dict[Path, Path] = {}

    def find(self, x: Path) -> Path:
        if x not in self._parent:
            self._parent[x] = x
        if self._parent[x] != x:
            self._parent[x] = self.find(self._parent[x])
        return self._parent[x]

    def union(self, a: Path, b: Path) -> None:
        self._parent[self.find(a)] = self.find(b)


def _best_rep(records_by_path: dict[Path, FileRecord], paths: list[Path]) -> FileRecord:
    return max((records_by_path[p] for p in paths), key=lambda r: r.size)


class PhotoClusterer:
    def find_exact_duplicates(
        self, records: list[FileRecord]
    ) -> list[PhotoGroup]:
        by_hash: dict[str, list[FileRecord]] = defaultdict(list)
        for r in records:
            if r.content_hash:
                by_hash[r.content_hash].append(r)
        groups: list[PhotoGroup] = []
        for members in by_hash.values():
            if len(members) >= 2:
                groups.append(PhotoGroup(
                    sub_mode=PhotoSubMode.EXACT_DUPLICATE,
                    members=members,
                    representative=max(members, key=lambda r: r.size),
                ))
        return groups

    def cluster(
        self,
        hashes: dict[Path, imagehash.ImageHash],
        records_by_path: dict[Path, FileRecord],
        max_distance: int = 10,
        sub_mode: PhotoSubMode = PhotoSubMode.SIMILAR_CLUSTER,
    ) -> list[PhotoGroup]:
        uf = _UnionFind()
        paths = list(hashes.keys())

        for i in range(len(paths)):
            for j in range(i + 1, len(paths)):
                dist = hashes[paths[i]] - hashes[paths[j]]
                if dist <= max_distance:
                    uf.union(paths[i], paths[j])

        grouped: dict[Path, list[Path]] = defaultdict(list)
        for p in paths:
            grouped[uf.find(p)].append(p)

        groups: list[PhotoGroup] = []
        for members_paths in grouped.values():
            if len(members_paths) >= 2:
                members = [records_by_path[p] for p in members_paths if p in records_by_path]
                if len(members) >= 2:
                    groups.append(PhotoGroup(
                        sub_mode=sub_mode,
                        members=members,
                        representative=_best_rep(records_by_path, members_paths),
                    ))
        return groups

    def find_same_content(
        self,
        hashes: dict[Path, imagehash.ImageHash],
        records_by_path: dict[Path, FileRecord],
    ) -> list[PhotoGroup]:
        return self.cluster(hashes, records_by_path, max_distance=0, sub_mode=PhotoSubMode.SAME_CONTENT)

    def find_resized(
        self,
        hashes: dict[Path, imagehash.ImageHash],
        records_by_path: dict[Path, FileRecord],
        tolerance: int = 5,
    ) -> list[PhotoGroup]:
        groups = self.cluster(hashes, records_by_path, max_distance=tolerance, sub_mode=PhotoSubMode.RESIZED)
        result: list[PhotoGroup] = []
        for g in groups:
            sizes = {r.size for r in g.members}
            if len(sizes) > 1:
                result.append(g)
        return result

    def find_same_album(
        self,
        records: list[FileRecord],
        hashes: dict[Path, imagehash.ImageHash],
        records_by_path: dict[Path, FileRecord],
        min_overlap: float = 0.5,
    ) -> list[PhotoGroup]:
        by_folder: dict[Path, list[FileRecord]] = defaultdict(list)
        for r in records:
            by_folder[r.path.parent].append(r)

        folders = list(by_folder.keys())
        groups: list[PhotoGroup] = []

        for i in range(len(folders)):
            for j in range(i + 1, len(folders)):
                fa, fb = folders[i], folders[j]
                hashes_a = {hashes[r.path] for r in by_folder[fa] if r.path in hashes}
                hashes_b = {hashes[r.path] for r in by_folder[fb] if r.path in hashes}
                if not hashes_a or not hashes_b:
                    continue

                matched = sum(
                    1 for ha in hashes_a if any(ha - hb <= 5 for hb in hashes_b)
                )
                score = matched / max(len(hashes_a), len(hashes_b))
                if score >= min_overlap:
                    members = by_folder[fa] + by_folder[fb]
                    groups.append(PhotoGroup(
                        sub_mode=PhotoSubMode.SAME_ALBUM,
                        members=members,
                        representative=max(members, key=lambda r: r.size),
                        similarity_score=score,
                    ))
        return groups
