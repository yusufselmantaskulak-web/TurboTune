"""Otomatik Oyun Modu: oyun açılınca güç planını yükseltir ve seçilen programları kapatır."""

import logging

from .checks.base import Status
from .checks.windows import PowerPlanCheck

log = logging.getLogger(__name__)


# Windows'un, güvenliğin, hile korumasının ve TurboTune'un kendi süreçleri: asla kapatılmaz.
PROTECTED = {
    "system", "idle", "registry", "smss.exe", "csrss.exe", "wininit.exe", "winlogon.exe",
    "services.exe", "lsass.exe", "svchost.exe", "dwm.exe", "explorer.exe", "fontdrvhost.exe",
    "sihost.exe", "ctfmon.exe", "spoolsv.exe", "audiodg.exe", "conhost.exe", "taskmgr.exe",
    "msmpeng.exe", "nissrv.exe", "securityhealthservice.exe", "securityhealthsystray.exe",
    "vgc.exe", "vgtray.exe", "easyanticheat.exe", "easyanticheat_eos.exe", "beservice.exe",
    "turbotune.exe", "python.exe", "pythonw.exe", "presentmon.exe", "msedgewebview2.exe",
}


def is_protected(name):
    return (name or "").lower() in PROTECTED


def kill_processes(names, procs=None):
    import psutil

    wanted = {n.lower() for n in names} - PROTECTED
    killed = []
    for proc in (procs if procs is not None else psutil.process_iter(["name"])):
        name = (proc.info.get("name") or "")
        if name.lower() in wanted:
            try:
                proc.terminate()
                killed.append(name)
            except psutil.Error:
                pass
    return killed


class GameMode:
    def __init__(self, system, db, kill_fn=kill_processes):
        self.system = system
        self.db = db
        self.kill_fn = kill_fn
        self.power = PowerPlanCheck()
        self._power_backup = None
        self.last_killed = []

    def enabled(self):
        return bool(self.db.get_setting("game_mode", True))

    def on_game_start(self, game):
        if not self.enabled():
            return
        try:
            if self._power_backup is None and self.power.scan(self.system).status == Status.IMPROVE:
                self._power_backup = self.power.apply(self.system)
        except Exception as exc:
            log.warning("Oyun modu güç planı: %s", exc)
        names = self.db.get_setting("close_list", []) or []
        self.last_killed = self.kill_fn(names) if names else []
        if self.last_killed:
            self.db.log_event("gamemode", f"{game.name} için kapatıldı: {', '.join(self.last_killed)}")

    def on_game_end(self):
        if self._power_backup is not None:
            try:
                self.power.revert(self.system, self._power_backup)
            except Exception as exc:
                log.warning("Güç planı geri alınamadı: %s", exc)
            self._power_backup = None
