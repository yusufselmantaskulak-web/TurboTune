"""Arka plan servisi: donanım, ayarlar, oyun takibi, oyun modu, uyarılar. Arayüz ve tepsi bunu kullanır."""

import logging
import os
import threading
import time
from datetime import datetime
from pathlib import Path

from .amd.adlx import open_amd
from .backup import BackupStore
from .checks.base import Status
from .db import Database
from .engine import Engine, build_checks
from .fps import FpsCapture
from .gamemode import GameMode
from .games import match_process, scan_library
from .hardware import detect
from .metrics import sample
from .network import DnsCheck
from .stats import summary
from .system import WindowsSystem
from .tracker import Tracker

log = logging.getLogger(__name__)
TICK_SECONDS = 5
LIBRARY_REFRESH = 30 * 60


def data_dir():
    return Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "TurboTune"


def running_games(library):
    import psutil

    found, seen = [], set()
    for proc in psutil.process_iter(["name", "exe"]):
        try:
            game = match_process(proc.info.get("name"), proc.info.get("exe"), library)
        except Exception:
            continue
        if game and game.id not in seen:
            seen.add(game.id)
            found.append((game, proc.info.get("name")))
    return found


def fmt_duration(seconds):
    h, m = divmod(int(seconds) // 60, 60)
    return f"{h} sa {m} dk" if h else f"{m} dk"


class Service:
    def __init__(self, data_dir=None, system=None, hw_fn=detect, amd_fn=open_amd, library_fn=scan_library):
        self.dir = Path(data_dir) if data_dir else globals()["data_dir"]()
        self.dir.mkdir(parents=True, exist_ok=True)
        self.system = system or WindowsSystem()
        self.db = Database(self.dir / "data.db")
        self.store = BackupStore(self.dir / "backup.json")
        self.hw_fn, self.amd_fn, self.library_fn = hw_fn, amd_fn, library_fn
        self.hw = None
        self.api = None
        self.engine = None
        self.library = []
        self.tracker = None
        self.gamemode = None
        self.refresh_rate = 0
        self.lock = threading.RLock()  # Engine işlemleri sırayla
        self.loaded = threading.Event()
        self.notify = lambda title, text: None
        self._stop = threading.Event()
        self._alerted = False
        self._library_time = 0

    # ---------- başlatma ----------
    def load(self, start_loop=True):
        self.hw = self.hw_fn(self.system)
        self.api = self.amd_fn() if self.hw.gpu_vendor == "AMD" else None
        if self.api:
            try:
                self.refresh_rate = self.api.refresh_rate()
            except Exception:
                self.refresh_rate = 0
        checks = build_checks(self.hw, self.api) + [DnsCheck()]
        self.engine = Engine(self.system, checks, self.store)
        self.rescan()
        self.library = self._safe_library()
        self.db.close_dangling()
        self.gamemode = GameMode(self.system, self.db)
        self.tracker = Tracker(
            self.db,
            detect_fn=lambda: running_games(self.library),
            sample_fn=lambda: sample(self.api),
            fps_factory=lambda exe: FpsCapture(exe),
            is_tuned_fn=self.engine.has_backup,
            on_start=self._game_started,
            on_end=self._game_ended,
        )
        self.loaded.set()
        if start_loop:
            threading.Thread(target=self._loop, name="TurboTuneLoop", daemon=True).start()
            self._startup_notices()

    def _safe_library(self):
        try:
            self._library_time = time.time()
            return self.library_fn()
        except Exception as exc:
            log.warning("Kütüphane taranamadı: %s", exc)
            return []

    def rescan(self):
        with self.lock:
            return self.engine.scan_all()

    # ---------- döngü ----------
    def _loop(self):
        while not self._stop.wait(TICK_SECONDS):
            try:
                self.tracker.tick()
                self._check_temperature()
                if time.time() - self._library_time > LIBRARY_REFRESH and not self.tracker.current:
                    self.library = self._safe_library()
            except Exception:
                log.exception("Döngü hatası")

    def stop(self):
        self._stop.set()
        if self.tracker:
            try:
                self.tracker.stop()
            except Exception:
                log.exception("Takip durdurulamadı")
        if self.gamemode:
            self.gamemode.on_game_end()

    # ---------- olaylar ----------
    def _game_started(self, game):
        self._alerted = False
        self.db.log_event("game", f"{game.name} başladı")
        try:
            self.gamemode.on_game_start(game)
        except Exception:
            log.exception("Oyun modu başlatılamadı")

    def _game_ended(self, game, metrics):
        try:
            self.gamemode.on_game_end()
        except Exception:
            log.exception("Oyun modu kapatılamadı")
        if self.db.get_setting("notify_session", True):
            rows = self.db.sessions()
            last = rows[-1] if rows and rows[-1]["game_id"] == game.id else None
            if last:
                text = f"{fmt_duration(last['end'] - last['start'])}"
                if metrics.get("avg_fps"):
                    text += f" · ort. {metrics['avg_fps']:.0f} FPS · en düşük %1 {metrics['low1_fps']:.0f}"
                if metrics.get("gpu_temp_max"):
                    text += f" · GPU en fazla {metrics['gpu_temp_max']:.0f}°C"
                self.notify(game.name, text)

    def _check_temperature(self):
        if not self.tracker.current or self._alerted:
            return
        temp = self.tracker.last_sample.get("gpu_temp")
        limit = self.db.get_setting("temp_alert", 85)
        if temp and temp >= limit:
            self._alerted = True
            self.db.log_event("temp", f"GPU {temp:.0f}°C")
            self.notify("Ekran kartı çok ısındı", f"{temp:.0f}°C — havalandırmayı kontrol et veya 'Serin' profilini dene.")

    def find_drift(self):
        """Yedeği olduğu hâlde tekrar 'iyileştirilebilir' görünen ayarlar (Windows geri almış olabilir)."""
        return [
            cid for cid in self.store.ids()
            if (res := self.engine.results.get(cid)) and res.status == Status.IMPROVE
        ]

    def _startup_notices(self):
        drift = self.find_drift()
        if drift:
            names = ", ".join(self.engine.checks[c].title for c in drift if c in self.engine.checks)
            self.notify("Bazı ayarlar geri alınmış", f"{names}. TurboTune'u açıp tekrar uygulayabilirsin.")
        now = datetime.now()
        week = now.strftime("%G-%V")
        if now.weekday() == 0 and self.db.get_setting("last_weekly") != week:
            self.db.set_setting("last_weekly", week)
            s = summary(self.db.sessions(), time.time())
            if s["week_sec"]:
                top = s["per_game"][0]["name"] if s["per_game"] else "-"
                self.notify("Haftalık özet", f"Bu hafta {fmt_duration(s['week_sec'])} oynadın. En çok: {top}.")
