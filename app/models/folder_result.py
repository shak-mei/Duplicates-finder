from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from app.models.file_record import FileRecord


@dataclass
class FolderPairResult:
    folder_a: Path
    folder_b: Path
    similarity_score: float
    files_in_a_only: list[FileRecord] = field(default_factory=list)
    files_in_b_only: list[FileRecord] = field(default_factory=list)
    files_in_both: list[tuple[FileRecord, FileRecord]] = field(default_factory=list)
    hash_matches: int = 0
    total_unique: int = 0
