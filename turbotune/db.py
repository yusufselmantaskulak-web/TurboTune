"""Yerel SQLite veritabanı: oyun oturumları, ayarlar, olaylar. İnternete hiçbir şey gitmez."""

import json
import sqlite3
import threading
import time
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    game_id TEXT NOT NULL,
    name TEXT NOT NULL,
    start REAL NOT NULL,
    end REAL,
    last_seen REAL,
    tuned INTEGER NOT NULL DEFAULT 0,
    avg_fps REAL, low1_fps REAL,
    gpu_temp_avg REAL, gpu_temp_max REAL, gpu_usage_avg REAL,
    cpu_usage_avg REAL, ram_usage_avg REAL
);
CREATE INDEX IF NOT EXISTS sessions_start ON sessions(start);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL, kind TEXT NOT NULL, text TEXT NOT NULL
);
"""

METRIC_COLUMNS = (
    "avg_fps", "low1_fps", "gpu_temp_avg", "gpu_temp_max", "gpu_usage_avg", "cpu_usage_avg", "ram_usage_avg",
)


class Database:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(str(self.path), check_same_thread=False, timeout=10)
        self._conn.row_factory = sqlite3.Row
        with self._lock:
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.executescript(SCHEMA)
            self._conn.commit()

    def _exec(self, sql, args=()):
        with self._lock:
            cur = self._conn.execute(sql, args)
            self._conn.commit()
            return cur

    def _query(self, sql, args=()):
        with self._lock:
            return [dict(r) for r in self._conn.execute(sql, args).fetchall()]

    # --- oturumlar ---
    def start_session(self, game_id, name, start, tuned):
        cur = self._exec(
            "INSERT INTO sessions(game_id, name, start, last_seen, tuned) VALUES (?,?,?,?,?)",
            (game_id, name, start, start, int(bool(tuned))),
        )
        return cur.lastrowid

    def touch(self, session_id, now):
        self._exec("UPDATE sessions SET last_seen=? WHERE id=?", (now, session_id))

    def end_session(self, session_id, end, metrics):
        cols = [c for c in METRIC_COLUMNS if metrics.get(c) is not None]
        sets = ", ".join(["end=?", "last_seen=?"] + [f"{c}=?" for c in cols])
        self._exec(f"UPDATE sessions SET {sets} WHERE id=?", [end, end] + [metrics[c] for c in cols] + [session_id])

    def delete_session(self, session_id):
        self._exec("DELETE FROM sessions WHERE id=?", (session_id,))

    def close_dangling(self):
        """Program oyun sırasında kapanmışsa açık kalan oturumları son görülme anında kapatır."""
        self._exec("UPDATE sessions SET end=last_seen WHERE end IS NULL")

    def sessions(self, since=None):
        if since is None:
            return self._query("SELECT * FROM sessions WHERE end IS NOT NULL ORDER BY start")
        return self._query("SELECT * FROM sessions WHERE end IS NOT NULL AND start>=? ORDER BY start", (since,))

    # --- ayarlar ---
    def get_setting(self, key, default=None):
        rows = self._query("SELECT value FROM settings WHERE key=?", (key,))
        if not rows:
            return default
        try:
            return json.loads(rows[0]["value"])
        except ValueError:
            return default

    def set_setting(self, key, value):
        self._exec(
            "INSERT INTO settings(key, value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, json.dumps(value, ensure_ascii=False)),
        )

    # --- olaylar ---
    def log_event(self, kind, text):
        self._exec("INSERT INTO events(ts, kind, text) VALUES (?,?,?)", (time.time(), kind, text))

    def events(self, limit=50):
        return self._query("SELECT * FROM events ORDER BY id DESC LIMIT ?", (limit,))
