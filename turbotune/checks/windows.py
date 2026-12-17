"""Güvenli Windows oyun ayarları. Hepsi geri alınabilir."""

import re
import subprocess

from .base import Check, CheckResult, RegistryCheck, RegValue, Status
from ..system import HKCU, HKLM

CATEGORY = "Windows"


def GameModeCheck():
    return RegistryCheck(
        "game_mode",
        "Oyun Modu",
        CATEGORY,
        "Oyun Modu kapalı. Açılınca Windows oyuna öncelik verir, arka plan işlerini azaltır.",
        [RegValue(HKCU, r"Software\Microsoft\GameBar", "AutoGameModeEnabled", "dword", 1, 1)],
    )


def HagsCheck():
    return RegistryCheck(
        "hags",
        "Donanım hızlandırmalı GPU zamanlama",
        CATEGORY,
        "Kapalı. Açılınca ekran kartı kendi işini daha az gecikmeyle planlar. "
        "Yeniden başlatma gerekir.",
        [
            RegValue(
                HKLM,
                r"SYSTEM\CurrentControlSet\Control\GraphicsDrivers",
                "HwSchMode",
                "dword",
                2,
                1,
            )
        ],
        needs_restart=True,
    )


def GameDvrCheck():
    return RegistryCheck(
        "game_dvr",
        "Xbox Game Bar arka plan kaydı",
        CATEGORY,
        "Arka planda oyun kaydı açık. Bu, oyun sırasında FPS'i biraz düşürebilir.",
        [
            RegValue(HKCU, r"System\GameConfigStore", "GameDVR_Enabled", "dword", 0, 1),
            RegValue(
                HKCU,
                r"Software\Microsoft\Windows\CurrentVersion\GameDVR",
                "AppCaptureEnabled",
                "dword",
                0,
                1,
            ),
        ],
    )


def MouseAccelCheck():
    path = r"Control Panel\Mouse"
    return RegistryCheck(
        "mouse_accel",
        "Fare ivmesi (işaretçi hassasiyetini artır)",
        CATEGORY,
        "Fare ivmesi açık. Kapatınca nişan tutarlı olur (FPS oyunlarında önemli). "
        "Oturumu kapatıp açınca etkinleşir.",
        [
            RegValue(HKCU, path, "MouseSpeed", "sz", "0", "1"),
            RegValue(HKCU, path, "MouseThreshold1", "sz", "0", "6"),
            RegValue(HKCU, path, "MouseThreshold2", "sz", "0", "10"),
        ],
        needs_logoff=True,
    )


class WindowedOptCheck(Check):
    id = "windowed_opt"
    title = "Pencereli oyunlar için iyileştirmeler"
    category = CATEGORY
    description = (
        "Kapalı. Açılınca pencereli/kenarlıksız oyunlarda gecikme azalır ve FPS artabilir."
    )
    can_apply = True
    PATH = r"Software\Microsoft\DirectX\UserGpuPreferences"
    NAME = "DirectXUserGlobalSettings"
    PAIR = "SwapEffectUpgradeEnable"

    def _pairs(self, text):
        pairs = {}
        for part in (text or "").split(";"):
            if "=" in part:
                key, value = part.split("=", 1)
                pairs[key.strip()] = value.strip()
        return pairs

    def scan(self, sys):
        if self._pairs(sys.reg_get(HKCU, self.PATH, self.NAME)).get(self.PAIR) == "1":
            return CheckResult(Status.GOOD, "Zaten açık.")
        return CheckResult(Status.IMPROVE, self.description)

    def apply(self, sys):
        old = sys.reg_get(HKCU, self.PATH, self.NAME)
        pairs = self._pairs(old)
        pairs[self.PAIR] = "1"
        sys.reg_set(HKCU, self.PATH, self.NAME, "".join(f"{k}={v};" for k, v in pairs.items()), "sz")
        return {"value": old}

    def revert(self, sys, backup):
        if backup["value"] is None:
            sys.reg_delete(HKCU, self.PATH, self.NAME)
        else:
            sys.reg_set(HKCU, self.PATH, self.NAME, backup["value"], "sz")


GUID_RE = re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")
ULTIMATE = "e9a42b02-d5df-448d-aa00-03f14749eb61"


class PowerPlanCheck(Check):
    id = "power_plan"
    title = "Güç planı"
    category = CATEGORY
    description = (
        "Güç planı işlemciyi yavaşlatabiliyor. 'Nihai Performans' planına geçilince "
        "işlemci hep tam hazır olur."
    )
    can_apply = True

    def _min_cpu(self, sys):
        out = sys.run(["powercfg", "/query", "SCHEME_CURRENT", "SUB_PROCESSOR", "PROCTHROTTLEMIN"])
        values = re.findall(r"0x([0-9a-fA-F]+)", out)
        if len(values) < 2:
            raise RuntimeError("Güç planı okunamadı.")
        return int(values[-2], 16)  # sondan ikinci = prize takılıyken (AC)

    def scan(self, sys):
        if self._min_cpu(sys) >= 100:
            return CheckResult(Status.GOOD, "Yüksek/Nihai Performans planı kullanılıyor.")
        return CheckResult(Status.IMPROVE, self.description)

    def apply(self, sys):
        old = GUID_RE.search(sys.run(["powercfg", "/getactivescheme"])).group(0)
        try:
            new = GUID_RE.search(sys.run(["powercfg", "-duplicatescheme", ULTIMATE])).group(0)
        except (subprocess.CalledProcessError, AttributeError):
            new = "SCHEME_MIN"  # Nihai plan yoksa Yüksek Performans
        sys.run(["powercfg", "/setactive", new])
        return {"guid": old}

    def revert(self, sys, backup):
        sys.run(["powercfg", "/setactive", backup["guid"]])
