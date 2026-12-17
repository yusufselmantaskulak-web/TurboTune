from turbotune.db import Database


def test_session_lifecycle(tmp_path):
    db = Database(tmp_path / "d.db")
    sid = db.start_session("valorant", "VALORANT", 1000.0, tuned=True)
    db.touch(sid, 1100.0)
    db.end_session(sid, 1200.0, {"avg_fps": 240.5, "low1_fps": 180.0, "gpu_temp_max": 71.0})
    rows = db.sessions()
    assert len(rows) == 1
    row = rows[0]
    assert row["name"] == "VALORANT" and row["tuned"] == 1
    assert row["end"] == 1200.0 and row["avg_fps"] == 240.5 and row["gpu_temp_max"] == 71.0
    assert db.sessions(since=1300.0) == []


def test_close_dangling_uses_last_seen(tmp_path):
    db = Database(tmp_path / "d.db")
    sid = db.start_session("cs2", "Counter-Strike 2", 1000.0, tuned=False)
    db.touch(sid, 1500.0)
    db.close_dangling()
    assert db.sessions()[0]["end"] == 1500.0


def test_delete_session(tmp_path):
    db = Database(tmp_path / "d.db")
    sid = db.start_session("x", "X", 1.0, tuned=False)
    db.delete_session(sid)
    assert db.sessions() == []


def test_settings_json(tmp_path):
    db = Database(tmp_path / "d.db")
    assert db.get_setting("close_list", []) == []
    db.set_setting("close_list", ["chrome.exe"])
    assert Database(tmp_path / "d.db").get_setting("close_list", []) == ["chrome.exe"]


def test_events(tmp_path):
    db = Database(tmp_path / "d.db")
    db.log_event("temp", "GPU 90°C")
    assert db.events(5)[0]["text"] == "GPU 90°C"
