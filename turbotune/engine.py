"""Kontrolleri tarar, uygular, yedekler ve geri alır. Arayüz sadece bunu kullanır."""

from .checks.amd import amd_checks
from .checks.base import CheckResult, Status
from .checks.info import BackgroundAppsCheck, GpuDriverCheck, RamXmpCheck, TempFilesCheck
from .checks.windows import (
    GameDvrCheck,
    GameModeCheck,
    HagsCheck,
    MouseAccelCheck,
    PowerPlanCheck,
    WindowedOptCheck,
)


def build_checks(hw, api):
    checks = [
        PowerPlanCheck(),
        GameModeCheck(),
        HagsCheck(),
        GameDvrCheck(),
        WindowedOptCheck(),
        MouseAccelCheck(),
        BackgroundAppsCheck(),
        TempFilesCheck(),
        RamXmpCheck(hw.board_vendor),
        GpuDriverCheck(),
    ]
    if api is not None:
        checks += amd_checks(api, hw.board_vendor)
    return checks


class Engine:
    def __init__(self, system, checks, store):
        self.system = system
        self.checks = {c.id: c for c in checks}
        self.store = store
        self.results = {}

    def scan_all(self):
        for check in self.checks.values():
            try:
                self.results[check.id] = check.scan(self.system)
            except Exception as exc:  # bir kontrol bozulsa da diğerleri devam eder
                self.results[check.id] = CheckResult(Status.ERROR, f"Okunamadı: {exc}")
        return self.results

    def apply(self, ids):
        messages = {}
        for check_id in ids:
            check = self.checks.get(check_id)
            if check is None or not check.can_apply:
                continue
            try:
                data = check.apply(self.system)
                if check.reversible:
                    self.store.save(check_id, data)
                note = "Uygulandı."
                if check.needs_restart:
                    note += " Yeniden başlatınca etkinleşir."
                if check.needs_logoff:
                    note += " Oturumu kapatıp açınca etkinleşir."
                if not check.reversible and isinstance(data, dict) and "freed_mb" in data:
                    note = f"{data['freed_mb']} MB silindi ({data['skipped']} dosya kullanımda olduğu için atlandı)."
                messages[check_id] = note
            except Exception as exc:
                messages[check_id] = f"Hata: {exc}"
        return messages

    def auto_ids(self):
        return [
            cid
            for cid, check in self.checks.items()
            if check.auto
            and check.can_apply
            and check.reversible
            and self.results.get(cid, CheckResult(Status.INFO, "")).status == Status.IMPROVE
        ]

    def apply_auto(self):
        return self.apply(self.auto_ids())

    def revert_all(self):
        messages = {}
        for check_id in self.store.ids():
            check = self.checks.get(check_id)
            if check is None:
                messages[check_id] = "Bu ayar artık bulunamadı, atlandı."
                continue
            try:
                check.revert(self.system, self.store.get(check_id))
                self.store.remove(check_id)
                messages[check_id] = "Eski haline döndü."
            except Exception as exc:
                messages[check_id] = f"Hata: {exc}"
        return messages

    def has_backup(self):
        return bool(self.store.ids())
