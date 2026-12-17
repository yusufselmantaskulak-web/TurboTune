from turbotune.backup import BackupStore


def test_save_keeps_first(tmp_path):
    store = BackupStore(tmp_path / "b.json")
    store.save("x", {"v": 1})
    store.save("x", {"v": 2})
    assert BackupStore(tmp_path / "b.json").get("x") == {"v": 1}


def test_corrupt_file_is_empty(tmp_path):
    path = tmp_path / "b.json"
    path.write_text("{bozuk", encoding="utf-8")
    store = BackupStore(path)
    assert store.ids() == []
    store.save("y", {"v": 3})
    assert BackupStore(path).get("y") == {"v": 3}


def test_remove(tmp_path):
    store = BackupStore(tmp_path / "sub" / "b.json")
    store.save("x", {"v": 1})
    store.remove("x")
    assert store.get("x") is None
    assert BackupStore(tmp_path / "sub" / "b.json").ids() == []
