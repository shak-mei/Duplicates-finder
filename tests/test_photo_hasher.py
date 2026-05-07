import threading
from pathlib import Path
from PIL import Image
from app.core.photo_hasher import PhotoHasher
from app.models.file_record import FileRecord


def _make_image(path: Path, color: tuple) -> None:
    img = Image.new("RGB", (100, 100), color)
    img.save(str(path))


def test_same_image_same_hash(tmp_path):
    a = tmp_path / "a.jpg"
    b = tmp_path / "b.jpg"
    _make_image(a, (255, 0, 0))
    _make_image(b, (255, 0, 0))
    hasher = PhotoHasher()
    ha = hasher.compute_phash(a)
    hb = hasher.compute_phash(b)
    assert ha is not None and hb is not None
    assert ha - hb == 0


def test_different_images_different_hash(tmp_path):
    # Use a checkerboard vs a gradient — visually distinct, different pHash
    a = tmp_path / "a.png"
    b = tmp_path / "b.png"
    checker = Image.new("L", (64, 64))
    for x in range(64):
        for y in range(64):
            checker.putpixel((x, y), 255 if (x // 8 + y // 8) % 2 == 0 else 0)
    checker.save(str(a))
    gradient = Image.new("L", (64, 64))
    for x in range(64):
        for y in range(64):
            gradient.putpixel((x, y), x * 4)
    gradient.save(str(b))
    hasher = PhotoHasher()
    ha = hasher.compute_phash(a)
    hb = hasher.compute_phash(b)
    assert ha is not None and hb is not None
    assert ha - hb > 0


def test_parallel_hashing(tmp_path):
    paths = []
    for i in range(5):
        p = tmp_path / f"img{i}.jpg"
        _make_image(p, (i * 50, i * 30, 0))
        paths.append(p)
    records = [
        FileRecord(path=p, size=p.stat().st_size, mtime=p.stat().st_mtime)
        for p in paths
    ]
    hasher = PhotoHasher()
    cancel = threading.Event()
    results = hasher.hash_photos_parallel(records, cancel_event=cancel)
    assert len(results) == 5
