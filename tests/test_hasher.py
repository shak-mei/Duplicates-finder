import tempfile
from pathlib import Path
from app.core.hasher import Hasher
from app.models.file_record import FileRecord
import threading


def _make_file(content: bytes, tmp_dir: Path) -> Path:
    p = tmp_dir / f"file_{hash(content)}.bin"
    p.write_bytes(content)
    return p


def test_identical_files_same_hash(tmp_path):
    data = b"hello world" * 1000
    a = _make_file(data, tmp_path)
    b = _make_file(data, tmp_path)
    hasher = Hasher()
    assert hasher.hash_file(a) == hasher.hash_file(b)


def test_different_files_different_hash(tmp_path):
    a = _make_file(b"aaaa", tmp_path)
    b = _make_file(b"bbbb", tmp_path)
    hasher = Hasher()
    assert hasher.hash_file(a) != hasher.hash_file(b)


def test_hash_files_parallel(tmp_path):
    files = [_make_file(f"content{i}".encode(), tmp_path) for i in range(10)]
    records = [FileRecord(path=p, size=p.stat().st_size, mtime=p.stat().st_mtime) for p in files]
    hasher = Hasher()
    cancel = threading.Event()
    hasher.hash_files_parallel(records, cancel)
    assert all(r.content_hash for r in records)
