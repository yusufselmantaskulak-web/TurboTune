"""Bilgi veren kontroller: RAM hızı, sürücü, arka plan uygulamaları, geçici dosyalar."""

import os
import shutil
from datetime import date, datetime

from .base import Check, CheckResult, Status

BIOS_STEPS = {
    "MSI": {
        "xmp": "Bilgisayar açılırken DEL'e bas → sol üstte 'A-XMP' anahtarını aç (Profile 1) → F10 ile kaydet.",
        "sam": "DEL ile BIOS → Settings → Advanced → PCI Subsystem Settings → 'Above 4G memory' ve "
        "'Re-Size BAR Support' → Enabled → F10.",
    },
    "ASUS": {
        "xmp": "DEL ile BIOS → F7 Advanced Mode → Ai Tweaker → Ai Overclock Tuner → XMP/DOCP I → F10.",
        "sam": "DEL ile BIOS → Advanced → PCI Subsystem Settings → 'Above 4G Decoding' ve "
        "'Re-Size BAR Support' → Enabled → F10.",
    },
    "Gigabyte": {
        "xmp": "DEL ile BIOS → Tweaker → Extreme Memory Profile (X.M.P.) → Profile1 → F10.",
        "sam": "DEL ile BIOS → Settings → IO Ports → 'Above 4G Decoding' ve 'Re-Size BAR Support' → Enabled → F10.",
    },
    "ASRock": {
        "xmp": "F2/DEL ile BIOS → OC Tweaker → DRAM Profile Setting → XMP Profile 1 → F10.",
        "sam": "F2/DEL ile BIOS → Advanced → Chipset Configuration → 'Above 4G Decoding' ve "
        "'Re-Size BAR Support' → Enabled → F10.",
    },
}
GENERIC_STEPS = {
    "xmp": "BIOS'a gir, bellek ayarlarında 'XMP', 'EXPO' veya 'DOCP' seçeneğini bul, Profile 1 yap, kaydet.",
    "sam": "BIOS'a gir, 'Above 4G Decoding' ve 'Re-Size BAR' seçeneklerini aç, kaydet.",
}


def bios_steps(board_vendor: str, feature: str) -> str:
    return BIOS_STEPS.get(board_vendor, GENERIC_STEPS)[feature]


class RamXmpCheck(Check):
    id = "ram_xmp"
    title = "RAM hızı (XMP / EXPO)"
    category = "BIOS"

    def __init__(self, board_vendor="?"):
        self.board_vendor = board_vendor

    def scan(self, sys):
        sticks = sys.ps_json("Get-CimInstance Win32_PhysicalMemory | Select-Object Speed,ConfiguredClockSpeed")
        rated = max((s.get("Speed") or 0) for s in sticks)
        running = min((s.get("ConfiguredClockSpeed") or 0) for s in sticks)
        if running and running < rated:
            return CheckResult(
                Status.IMPROVE,
                f"RAM {running} MHz'de çalışıyor ama {rated} MHz destekliyor. "
                f"BIOS'ta XMP'yi açarsan FPS artar. {bios_steps(self.board_vendor, 'xmp')}",
            )
        return CheckResult(
            Status.GOOD,
            f"RAM {running} MHz'de çalışıyor. Kutusunda daha yüksek bir hız yazıyorsa BIOS'ta XMP'yi aç.",
        )


class GpuDriverCheck(Check):
    id = "gpu_driver"
    title = "Ekran kartı sürücüsü"
    category = "Ekran Kartı"
    MAX_AGE_DAYS = 180

    def __init__(self, today=None):
        self.today = today or date.today()

    def scan(self, sys):
        cards = sys.ps_json(
            "Get-CimInstance Win32_VideoController | ForEach-Object { [pscustomobject]@{"
            "Name=$_.Name; DriverVersion=$_.DriverVersion; "
            "DriverDate=$_.DriverDate.ToString('yyyy-MM-dd')} }"
        )
        card = next(
            (c for c in cards if any(k in c["Name"] for k in ("AMD", "Radeon", "NVIDIA", "GeForce"))),
            cards[0],
        )
        when = datetime.strptime(card["DriverDate"], "%Y-%m-%d").date()
        age = (self.today - when).days
        text = f"{card['Name']} — sürücü {card['DriverVersion']} ({when.isoformat()})"
        if age > self.MAX_AGE_DAYS:
            return CheckResult(
                Status.IMPROVE,
                f"{text}. Sürücün {age} gündür güncellenmemiş. Yeni sürücüler oyunlarda FPS artırabilir; "
                "AMD Software / NVIDIA App içinden güncelle.",
            )
        return CheckResult(Status.GOOD, text)


class BackgroundAppsCheck(Check):
    id = "background_apps"
    title = "En çok RAM kullanan programlar"
    category = "Windows"
    SKIP = {"Idle", "System", "Memory Compression", "Registry", "vmmem"}

    def scan(self, sys):
        procs = sys.ps_json(
            "Get-Process | Group-Object Name | ForEach-Object { [pscustomobject]@{"
            "Name=$_.Name; MB=[int](($_.Group | Measure-Object WorkingSet64 -Sum).Sum/1MB)} }"
        )
        top = sorted((p for p in procs if p["Name"] not in self.SKIP), key=lambda p: -p["MB"])[:5]
        listing = ", ".join(f"{p['Name']} ({p['MB']} MB)" for p in top)
        return CheckResult(
            Status.INFO, f"{listing}. Oyun oynarken ihtiyacın olmayanları kapatırsan FPS daha stabil olur."
        )


class TempFilesCheck(Check):
    id = "temp_files"
    title = "Geçici dosyalar"
    category = "Windows"
    can_apply = True
    reversible = False
    LIMIT_MB = 500

    def __init__(self, temp_dir=None):
        self.temp_dir = temp_dir or os.environ.get("TEMP", "")

    def _size_mb(self):
        total = 0
        for root, _dirs, files in os.walk(self.temp_dir):
            for name in files:
                try:
                    total += os.path.getsize(os.path.join(root, name))
                except OSError:
                    pass
        return total / 1024**2

    def scan(self, sys):
        size = self._size_mb()
        if size > self.LIMIT_MB:
            return CheckResult(
                Status.IMPROVE, f"{size:.0f} MB geçici dosya var. Silinebilir (geri alınamaz)."
            )
        return CheckResult(Status.GOOD, f"{size:.0f} MB, sorun yok.")

    def apply(self, sys):
        deleted = skipped = 0
        freed = 0
        for root, dirs, files in os.walk(self.temp_dir, topdown=False):
            for name in files:
                path = os.path.join(root, name)
                try:
                    size = os.path.getsize(path)
                    os.remove(path)
                    deleted += 1
                    freed += size
                except OSError:
                    skipped += 1
            if root != self.temp_dir and not os.listdir(root):
                shutil.rmtree(root, ignore_errors=True)
        return {"deleted": deleted, "skipped": skipped, "freed_mb": round(freed / 1024**2, 1)}


class BiosRebootAction:
    """Bilgisayarı direkt BIOS (UEFI) ekranına yeniden başlatır. Arayüzde onaydan sonra çağrılır."""

    def run(self, sys):
        sys.run(["shutdown", "/r", "/fw", "/t", "5"])
