from pathlib import Path
from app.core.folder_comparator import FolderComparator
from app.models.file_record import FileRecord


def _rec(path_str: str, content_hash: str) -> FileRecord:
    return FileRecord(
        path=Path(path_str),
        size=10,
        mtime=0.0,
        content_hash=content_hash,
    )


def test_identical_folders():
    records_a = [_rec("a/file1.txt", "aaa"), _rec("a/file2.txt", "bbb")]
    records_b = [_rec("b/file1.txt", "aaa"), _rec("b/file2.txt", "bbb")]
    comp = FolderComparator()
    result = comp.compare_pair(Path("a"), Path("b"), records_a, records_b)
    assert result.similarity_score == 1.0
    assert len(result.files_in_a_only) == 0
    assert len(result.files_in_b_only) == 0


def test_disjoint_folders():
    records_a = [_rec("a/file1.txt", "aaa")]
    records_b = [_rec("b/file2.txt", "bbb")]
    comp = FolderComparator()
    result = comp.compare_pair(Path("a"), Path("b"), records_a, records_b)
    assert result.similarity_score == 0.0


def test_partial_overlap():
    records_a = [_rec("a/f1.txt", "aaa"), _rec("a/f2.txt", "bbb")]
    records_b = [_rec("b/f1.txt", "aaa"), _rec("b/f3.txt", "ccc")]
    comp = FolderComparator()
    result = comp.compare_pair(Path("a"), Path("b"), records_a, records_b)
    assert 0 < result.similarity_score < 1.0
    assert result.hash_matches == 1
