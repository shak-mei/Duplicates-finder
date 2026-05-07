from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from app.models.file_record import FileRecord


class OneDriveStatus(Enum):
    LOCAL_ONLY = "local_only"
    CLOUD_ONLY = "cloud_only"
    IN_BOTH = "in_both"


@dataclass
class OneDriveItemResult:
    relative_path: str
    status: OneDriveStatus
    local_record: FileRecord | None
    cloud_record: FileRecord | None
    has_metadata_diff: bool = False
