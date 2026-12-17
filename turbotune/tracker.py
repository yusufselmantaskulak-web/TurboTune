"""Oyun oturumlarını takip eder: süre, FPS, sıcaklık, kullanım."""

import logging
import time

from .fps import fps_stats

log = logging.getLogger(__name__)
MIN_SECONDS = 60


def _avg(values):
    values = [v for v in values if v is not None]
    return round(sum(values) / len(values), 1) if values else None


def _max(values):
    values = [v for v in values if v is not None]
    return max(values) if values else None


class Tracker:
    def __init__(self, db, detect_fn, sample_fn, fps_factory, is_tuned_fn, clock=time.time,
                 on_start=None, on_end=None, min_seconds=MIN_SECONDS):
        self.db = db
        self.detect_fn = detect_fn
        self.sample_fn = sample_fn
        self.fps_factory = fps_factory
        self.is_tuned_fn = is_tuned_fn
        self.clock = clock
        self.on_start = on_start
        self.on_end = on_end
        self.min_seconds = min_seconds
        self.current = None  # dict: game, exe, sid, start, fps, samples
        self.last_sample = {}

    def tick(self):
        now = self.clock()
        running = self.detect_fn()
        if self.current:
            still = any(g.id == self.current["game"].id for g, _exe in running)
            if not still:
                self._end(now)
            else:
                self.db.touch(self.current["sid"], now)
                self._sample()
                return
        if running and not self.current:
            game, exe = running[0]
            self._start(game, exe, now)

    def _sample(self):
        try:
            sample = self.sample_fn() or {}
        except Exception as exc:
            log.debug("ölçüm alınamadı: %s", exc)
            sample = {}
        self.last_sample = sample
        if self.current:
            self.current["samples"].append(sample)

    def _start(self, game, exe, now):
        try:
            tuned = bool(self.is_tuned_fn())
        except Exception:
            tuned = False
        sid = self.db.start_session(game.id, game.name, now, tuned)
        fps = self.fps_factory(exe)
        try:
            fps.start()
        except Exception as exc:
            log.warning("FPS ölçümü başlamadı: %s", exc)
        self.current = {"game": game, "exe": exe, "sid": sid, "start": now, "fps": fps, "samples": []}
        log.info("Oyun başladı: %s", game.name)
        self._sample()
        if self.on_start:
            self.on_start(game)

    def _end(self, now):
        cur, self.current = self.current, None
        try:
            frames = cur["fps"].stop()
        except Exception:
            frames = []
        fps = fps_stats(frames)
        samples = cur["samples"]
        metrics = {
            "avg_fps": round(fps["avg"], 1) if fps else None,
            "low1_fps": round(fps["low1"], 1) if fps else None,
            "gpu_temp_avg": _avg(s.get("gpu_temp") for s in samples),
            "gpu_temp_max": _max(s.get("gpu_temp") for s in samples),
            "gpu_usage_avg": _avg(s.get("gpu_usage") for s in samples),
            "cpu_usage_avg": _avg(s.get("cpu_usage") for s in samples),
            "ram_usage_avg": _avg(s.get("ram_usage") for s in samples),
        }
        if now - cur["start"] < self.min_seconds:
            self.db.delete_session(cur["sid"])
        else:
            self.db.end_session(cur["sid"], now, metrics)
        log.info("Oyun bitti: %s (%s sn)", cur["game"].name, int(now - cur["start"]))
        if self.on_end:
            self.on_end(cur["game"], metrics)

    def stop(self):
        if self.current:
            self._end(self.clock())

    def live(self):
        """Canlı sayfa için: şu anki oyun ve son FPS."""
        if not self.current:
            return None
        fps = None
        try:
            fps = self.current["fps"].current()
        except Exception:
            pass
        return {
            "game": self.current["game"].name,
            "seconds": int(self.clock() - self.current["start"]),
            "fps": round(fps["avg"]) if fps else None,
            "low1": round(fps["low1"]) if fps else None,
        }
