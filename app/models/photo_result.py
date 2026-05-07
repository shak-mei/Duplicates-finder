from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from app.models.file_record import FileRecord


class PhotoSubMode(Enum):
    EXACT_DUPLICATE = "exact"
    SAME_CONTENT = "same_content"
    RESIZED = "resized"
    SAME_ALBUM = "same_album"
    SIMILAR_CLUSTER = "similar"


@dataclass
class PhotoGroup:
    sub_mode: PhotoSubMode
    members: list[FileRecord] = field(default_factory=list)
    representative: FileRecord | None = None
    similarity_score: float | None = None
