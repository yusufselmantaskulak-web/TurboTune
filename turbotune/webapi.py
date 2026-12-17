"""JavaScript'in çağırdığı köprü. Her metot JSON'a çevrilebilir veri döner."""

import logging
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import __version__, autostart, i18n
from .checks.amd import apply_oc, oc_state, reset_oc
from .checks.base import Status
from .checks.info import BiosRebootAction, bios_steps
from .metrics import sample
from .network import ping_targets, tcp_ping
from .profile import apply_profile, load, save, snapshot
from .score import system_score
from .startup import list_items, set_enabled
from .stats import before_after, summary

log = logging.getLogger(__name__)

SETTINGS = {
    "game_mode": (bool, True),
    "close_list": (list, []),
    "temp_alert": (int, 85),
    "notify_session": (bool, True),
    "lang": (str, "tr"),
}


def _status(s):
    return {Status.GOOD: "good", Status.IMPROVE: "improve", Status.INFO: "info", Status.ERROR: "error"}[s]


def _safe(fn):
    """Bir hata arayüzü dondurmasın: {'error': mesaj} döner ve loglanır."""
    def inner(self, *a, **k):
        try:
            return fn(self, *a, **k)
        except Exception as exc:
            log.exception("WebApi.%s", fn.__name__)
            return {"error": str(exc)}
    inner.__name__ = fn.__name__
    return inner


class WebApi:
    def __init__(self, service):
        self._svc = service
        self._window = None

    def _set_window(self, window):
        self._window = window

    def _wait(self):
        self._svc.loaded.wait(60)

    # ---------- genel ----------
    @_safe
    def overview(self):
        self._wait()
        svc = self._svc
        hw = svc.hw
        now = time.time()
        s = summary(svc.db.sessions(), now)
        rows = svc.db.sessions()
        last = rows[-1] if rows else None
        return {
            "version": __version__,
            "hardware": {
                "cpu": hw.cpu, "gpus": hw.gpus, "gpu_vendor": hw.gpu_vendor, "ram_gb": hw.ram_gb,
                "board": f"{hw.board_vendor} {hw.board}".strip(), "os": hw.os, "is_laptop": hw.is_laptop,
                "refresh": round(svc.refresh_rate or 0),
            },
            "amd": svc.api is not None,
            "score": system_score(svc.engine.results),
            "improvable": len(svc.engine.auto_ids()),
            "has_backup": svc.engine.has_backup(),
            "today_sec": s["today_sec"], "week_sec": s["week_sec"], "streak": s["streak_days"],
            "last_session": last,
            "drift": [svc.engine.checks[c].title for c in svc.find_drift() if c in svc.engine.checks],
            "in_game": svc.tracker.live() if svc.tracker else None,
            "lang": i18n.get_lang(),
        }

    @_safe
    def scan(self, refresh=False):
        self._wait()
        if refresh:
            self._svc.rescan()
        out = []
        for cid, check in self._svc.engine.checks.items():
            res = self._svc.engine.results.get(cid)
            if not res:
                continue
            out.append({
                "id": cid, "title": check.title, "category": check.category, "status": _status(res.status),
                "detail": res.detail, "can_apply": bool(check.can_apply), "auto": bool(check.auto),
                "reversible": bool(check.reversible), "needs_restart": bool(check.needs_restart),
                "needs_logoff": bool(check.needs_logoff),
            })
        return out

    def _apply(self, ids):
        with self._svc.lock:
            messages = self._svc.engine.apply(ids)
            self._svc.engine.scan_all()
        titles = self._svc.engine.checks
        return {"messages": [{"title": titles[i].title, "text": m} for i, m in messages.items()], "checks": self.scan()}

    @_safe
    def apply(self, ids):
        self._wait()
        return self._apply([str(i) for i in ids])

    @_safe
    def apply_all(self):
        self._wait()
        return self._apply(self._svc.engine.auto_ids())

    @_safe
    def revert_all(self):
        self._wait()
        with self._svc.lock:
            messages = self._svc.engine.revert_all()
            self._svc.engine.scan_all()
        checks = self._svc.engine.checks
        return {"messages": [{"title": checks[i].title if i in checks else i, "text": m} for i, m in messages.items()],
                "checks": self.scan()}

    @_safe
    def reapply_drift(self):
        self._wait()
        ids = self._svc.find_drift()
        for cid in ids:
            self._svc.store.remove(cid)  # eski yedek hâlâ asıl değeri tutar; yeniden yedekle
        return self._apply(ids)

    # ---------- oyunlar ve istatistik ----------
    @_safe
    def stats(self):
        self._wait()
        return summary(self._svc.db.sessions(), time.time())

    @_safe
    def sessions(self, limit=100):
        rows = self._svc.db.sessions()
        return list(reversed(rows))[: int(limit)]

    @_safe
    def before_after(self):
        return before_after(self._svc.db.sessions())

    @_safe
    def games(self):
        self._wait()
        per = {g["game_id"]: g for g in summary(self._svc.db.sessions(), time.time())["per_game"]}
        by_name = {g["name"].lower(): g for g in per.values()}
        out, used = [], set()
        for game in self._svc.library:
            played = per.get(game.id) or by_name.get(game.name.lower())
            if played:
                used.add(played["game_id"])
            out.append({"id": game.id, "name": game.name, "source": game.source,
                        "seconds": played["seconds"] if played else 0,
                        "sessions": played["sessions"] if played else 0,
                        "last": played["last"] if played else None})
        for gid, played in per.items():
            if gid not in used:
                out.append({"id": gid, "name": played["name"], "source": "", "seconds": played["seconds"],
                            "sessions": played["sessions"], "last": played["last"]})
        return sorted(out, key=lambda g: (-g["seconds"], g["name"].lower()))

    @_safe
    def live(self):
        self._wait()
        svc = self._svc
        data = sample(svc.api)
        data["game"] = svc.tracker.live() if svc.tracker else None
        data["time"] = time.time()
        return data

    # ---------- ağ ----------
    @_safe
    def ping_targets(self):
        return ping_targets()

    @_safe
    def ping(self):
        targets = ping_targets()
        with ThreadPoolExecutor(max_workers=len(targets)) as pool:
            results = list(pool.map(lambda t: tcp_ping(t["host"], t["port"]), targets))
        return [{"name": t["name"], "ms": ms} for t, ms in zip(targets, results)]

    # ---------- başlangıç ----------
    @_safe
    def startup_items(self):
        return list_items(self._svc.system)

    @_safe
    def toggle_startup(self, name, scope, enabled):
        set_enabled(self._svc.system, str(name), str(scope), bool(enabled))
        self._svc.db.log_event("startup", f"{name}: {'açık' if enabled else 'kapalı'}")
        return list_items(self._svc.system)

    # ---------- overclock ----------
    @_safe
    def oc_state(self):
        self._wait()
        if not self._svc.api:
            return {"supported": False}
        state = oc_state(self._svc.api)
        state["supported"] = any(state["support"].values())
        return state

    @_safe
    def oc_apply(self, profile):
        apply_oc(self._svc.api, str(profile))
        self._svc.db.log_event("oc", f"Overclock profili: {profile}")
        return self.oc_state()

    @_safe
    def oc_reset(self):
        reset_oc(self._svc.api)
        self._svc.db.log_event("oc", "Fabrika ayarı")
        return self.oc_state()

    # ---------- profiller ----------
    def _dialog(self, save_mode):
        import webview

        kind = webview.SAVE_DIALOG if save_mode else webview.OPEN_DIALOG
        kwargs = {"file_types": ("TurboTune (*.json)",)}
        if save_mode:
            kwargs["save_filename"] = "turbotune-profil.json"
        result = self._window.create_file_dialog(kind, **kwargs)
        if not result:
            return None
        return result if isinstance(result, str) else result[0]

    @_safe
    def profile_save(self):
        path = self._dialog(True)
        if not path:
            return {"cancelled": True}
        save(path, snapshot(self._svc.api))
        return {"path": path}

    @_safe
    def profile_load(self):
        path = self._dialog(False)
        if not path:
            return {"cancelled": True}
        data = load(path)
        before = self._svc.dir / "profil-yuklemeden-once.json"
        save(before, snapshot(self._svc.api))
        warnings = apply_profile(self._svc.api, data)
        self._svc.rescan()
        return {"path": path, "backup": str(before), "warnings": warnings}

    # ---------- BIOS ----------
    @_safe
    def bios_info(self):
        self._wait()
        results = self._svc.engine.results
        vendor = self._svc.hw.board_vendor
        out = []
        for key, cid in (("xmp", "ram_xmp"), ("sam", "amd_sam")):
            res = results.get(cid)
            out.append({"key": key, "status": _status(res.status) if res else "info",
                        "detail": res.detail if res else "", "steps": bios_steps(vendor, key)})
        return {"board": f"{vendor} {self._svc.hw.board}", "items": out}

    @_safe
    def bios_reboot(self):
        BiosRebootAction().run(self._svc.system)
        return {"ok": True}

    # ---------- ayarlar ----------
    @_safe
    def settings(self):
        db = self._svc.db
        out = {k: db.get_setting(k, default) for k, (_t, default) in SETTINGS.items()}
        out["autostart"] = autostart.is_enabled(self._svc.system)
        out["frozen"] = bool(getattr(sys, "frozen", False))
        out["data_dir"] = str(self._svc.dir)
        out["events"] = db.events(30)
        return out

    @_safe
    def save_settings(self, values):
        db = self._svc.db
        for key, (kind, default) in SETTINGS.items():
            if key not in values:
                continue
            value = values[key]
            if kind is list:
                value = [str(v).strip() for v in value if isinstance(v, str) and v.strip()][:50]
            elif kind is int:
                try:
                    value = max(60, min(105, int(value)))
                except (TypeError, ValueError):
                    value = default
            elif kind is bool:
                value = bool(value)
            else:
                value = str(value)
            db.set_setting(key, value)
        if "lang" in values:
            i18n.set_lang(db.get_setting("lang", "tr"))
        if "autostart" in values and getattr(sys, "frozen", False):
            if values["autostart"]:
                autostart.enable(self._svc.system, sys.executable)
            else:
                autostart.disable(self._svc.system)
        return self.settings()

    @_safe
    def open_data_dir(self):
        os.startfile(str(self._svc.dir))
        return {"ok": True}

    @_safe
    def processes(self):
        """Oyun modu listesine eklemek için çalışan programlar (RAM'e göre)."""
        import psutil

        seen = {}
        for p in psutil.process_iter(["name", "memory_info"]):
            name = p.info.get("name") or ""
            mem = p.info.get("memory_info")
            if not name or not mem or name.lower() in ("system", "idle", "registry", "svchost.exe"):
                continue
            seen[name] = seen.get(name, 0) + mem.rss
        top = sorted(seen.items(), key=lambda kv: -kv[1])[:40]
        return [{"name": n, "mb": round(b / 1024 / 1024)} for n, b in top]

    @_safe
    def log_path(self):
        return {"path": str(Path(self._svc.dir) / "log.txt")}
