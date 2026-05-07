from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class FileRecord:
    __slots__ = (
        "path", "size", "mtime", "content_hash",
        "is_onedrive_placeholder", "onedrive_cloud_size", "onedrive_cloud_mtime",
    )
    path: Path
    size: int
    mtime: float
    content_hash: str | None
    is_onedrive_placeholder: bool
    onedrive_cloud_size: int | None
    onedrive_cloud_mtime: float | None

    def __init__(
        self,
        path: Path,
        size: int,
        mtime: float,
        content_hash: str | None = None,
        is_onedrive_placeholder: bool = False,
        onedrive_cloud_size: int | None = None,
        onedrive_cloud_mtime: float | None = None,
    ) -> None:
        self.path = path
        self.size = size
        self.mtime = mtime
        self.content_hash = content_hash
        self.is_onedrive_placeholder = is_onedrive_placeholder
        self.onedrive_cloud_size = onedrive_cloud_size
        self.onedrive_cloud_mtime = onedrive_cloud_mtime

    def effective_size(self) -> int:
        if self.is_onedrive_placeholder and self.onedrive_cloud_size is not None:
            return self.onedrive_cloud_size
        return self.size

    def effective_mtime(self) -> float:
        if self.is_onedrive_placeholder and self.onedrive_cloud_mtime is not None:
            return self.onedrive_cloud_mtime
        return self.mtime
