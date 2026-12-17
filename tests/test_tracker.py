from turbotune.db import Database
from turbotune.games import Game
from turbotune.tracker import Tracker

VAL = Game("valorant", "VALORANT")
LOL = Game("lol", "League of Legends")


class Clock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


class FakeFps:
    def __init__(self, frames, ok=True):
        self.frames = frames
        self.ok = ok
        self.stopped = False

    def start(self):
        return self.ok

    def stop(self):
        self.stopped = True
        return self.frames if self.ok else []

    def current(self):
        return None


def make(tmp_path, running, frames=(4.0,) * 100, fps_ok=True, tuned=True):
    clock = Clock()
    db = Database(tmp_path / "d.db")
    events = []
    captures = []

    def fps_factory(exe):
        cap = FakeFps(list(frames), fps_ok)
        captures.append((exe, cap))
        return cap

    tracker = Tracker(
        db,
        detect_fn=lambda: list(running),
        sample_fn=lambda: {"gpu_temp": 70.0, "gpu_usage": 90.0, "cpu_usage": 40.0, "ram_usage": 50.0},
        fps_factory=fps_factory,
        is_tuned_fn=lambda: tuned,
        clock=clock,
        on_start=lambda g: events.append(("start", g.id)),
        on_end=lambda g, m: events.append(("end", g.id)),
    )
    return tracker, db, clock, events, captures


def test_tracker_records_session_with_metrics(tmp_path):
    running = [(VAL, "VALORANT-Win64-Shipping.exe")]
    tracker, db, clock, events, captures = make(tmp_path, running)
    tracker.tick()
    for _ in range(3):
        clock.now += 60
        tracker.tick()
    running.clear()
    clock.now += 5
    tracker.tick()
    rows = db.sessions()
    assert len(rows) == 1
    row = rows[0]
    assert row["game_id"] == "valorant" and row["tuned"] == 1
    assert row["end"] - row["start"] == 185
    assert round(row["avg_fps"]) == 250 and round(row["low1_fps"]) == 250
    assert row["gpu_temp_max"] == 70.0 and row["cpu_usage_avg"] == 40.0
    assert events == [("start", "valorant"), ("end", "valorant")]
    assert captures[0][0] == "VALORANT-Win64-Shipping.exe" and captures[0][1].stopped


def test_tracker_short_session_dropped(tmp_path):
    running = [(VAL, "v.exe")]
    tracker, db, clock, _events, _caps = make(tmp_path, running)
    tracker.tick()
    clock.now += 30
    running.clear()
    tracker.tick()
    assert db.sessions() == []


def test_tracker_second_game_waits(tmp_path):
    running = [(VAL, "v.exe"), (LOL, "l.exe")]
    tracker, db, clock, events, _caps = make(tmp_path, running)
    tracker.tick()
    clock.now += 100
    running.pop(0)  # Valorant kapandı, LoL hâlâ açık
    tracker.tick()
    clock.now += 100
    running.clear()
    tracker.tick()
    assert [r["game_id"] for r in db.sessions()] == ["valorant", "lol"]


def test_tracker_fps_failure_ok(tmp_path):
    running = [(VAL, "v.exe")]
    tracker, db, clock, _e, _c = make(tmp_path, running, fps_ok=False)
    tracker.tick()
    clock.now += 120
    tracker.stop()
    row = db.sessions()[0]
    assert row["avg_fps"] is None and row["gpu_temp_avg"] == 70.0


def test_tracker_sample_failure_ok(tmp_path):
    running = [(VAL, "v.exe")]
    tracker, db, clock, _e, _c = make(tmp_path, running)

    def broken():
        raise RuntimeError("sensör yok")

    tracker.sample_fn = broken
    tracker.tick()
    clock.now += 120
    tracker.tick()
    tracker.stop()
    assert db.sessions()[0]["gpu_temp_avg"] is None
