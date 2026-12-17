from tests.fakes import FakeSystem
from turbotune.checks.base import Status
from turbotune.checks.windows import (
    GameDvrCheck,
    GameModeCheck,
    HagsCheck,
    MouseAccelCheck,
    PowerPlanCheck,
    WindowedOptCheck,
)
from turbotune.system import HKCU, HKLM

GPU_PREF = r"Software\Microsoft\DirectX\UserGpuPreferences"


def roundtrip(check, sys):
    before = dict(sys.reg)
    assert check.scan(sys).status == Status.IMPROVE
    backup = check.apply(sys)
    assert check.scan(sys).status == Status.GOOD
    check.revert(sys, backup)
    assert sys.reg == before


def test_game_mode_missing_is_good():
    assert GameModeCheck().scan(FakeSystem()).status == Status.GOOD


def test_game_mode_off_roundtrip():
    sys = FakeSystem()
    sys.reg_set(HKCU, r"Software\Microsoft\GameBar", "AutoGameModeEnabled", 0, "dword")
    roundtrip(GameModeCheck(), sys)


def test_hags_roundtrip_and_restart():
    sys = FakeSystem()
    check = HagsCheck()
    assert check.needs_restart
    roundtrip(check, sys)
    check.apply(sys)
    assert sys.reg_get(HKLM, r"SYSTEM\CurrentControlSet\Control\GraphicsDrivers", "HwSchMode") == 2


def test_game_dvr_roundtrip():
    roundtrip(GameDvrCheck(), FakeSystem())


def test_mouse_accel_roundtrip():
    check = MouseAccelCheck()
    assert check.needs_logoff
    roundtrip(check, FakeSystem())


def test_windowed_opt_roundtrip():
    roundtrip(WindowedOptCheck(), FakeSystem())


def test_windowed_merge_keeps_other_pairs():
    sys = FakeSystem()
    sys.reg_set(HKCU, GPU_PREF, "DirectXUserGlobalSettings", "VRROptimizeEnable=0;", "sz")
    check = WindowedOptCheck()
    backup = check.apply(sys)
    value = sys.reg_get(HKCU, GPU_PREF, "DirectXUserGlobalSettings")
    assert "VRROptimizeEnable=0;" in value
    assert "SwapEffectUpgradeEnable=1;" in value
    check.revert(sys, backup)
    assert sys.reg_get(HKCU, GPU_PREF, "DirectXUserGlobalSettings") == "VRROptimizeEnable=0;"


def test_windowed_replaces_zero():
    sys = FakeSystem()
    sys.reg_set(HKCU, GPU_PREF, "DirectXUserGlobalSettings", "SwapEffectUpgradeEnable=0;", "sz")
    check = WindowedOptCheck()
    check.apply(sys)
    assert sys.reg_get(HKCU, GPU_PREF, "DirectXUserGlobalSettings") == "SwapEffectUpgradeEnable=1;"


QUERY = ("powercfg", "/query", "SCHEME_CURRENT", "SUB_PROCESSOR", "PROCTHROTTLEMIN")
ACTIVE = ("powercfg", "/getactivescheme")
ULT = "e9a42b02-d5df-448d-aa00-03f14749eb61"
TR_QUERY = """Power Scheme GUID: 381b4222-f694-41f0-9685-ff5bb260df2e  (Dengeli)
  Subgroup GUID: 54533251-82be-4824-96c1-47b60b740d00  (İşlemci güç yönetimi)
    Power Setting GUID: 893dee8e-2bef-41e0-89c6-b55d0929964c  (En düşük işlemci durumu)
      Minimum Possible Setting: 0x00000000
      Maximum Possible Setting: 0x00000064
      Possible Settings increment: 0x00000001
    Current AC Power Setting Index: {ac}
    Current DC Power Setting Index: 0x00000005
"""


def power_sys(ac):
    sys = FakeSystem()
    sys.commands[QUERY] = TR_QUERY.format(ac=ac)
    sys.commands[ACTIVE] = "Power Scheme GUID: 381b4222-f694-41f0-9685-ff5bb260df2e  (Dengeli)"
    sys.commands[("powercfg", "-duplicatescheme", ULT)] = (
        "Power Scheme GUID: 11111111-2222-3333-4444-555555555555  (Nihai Performans)"
    )
    return sys


def test_power_plan_parses_turkish_output():
    assert PowerPlanCheck().scan(power_sys("0x00000005")).status == Status.IMPROVE
    assert PowerPlanCheck().scan(power_sys("0x00000064")).status == Status.GOOD


def test_power_plan_apply_and_revert():
    sys = power_sys("0x00000005")
    check = PowerPlanCheck()
    backup = check.apply(sys)
    assert backup == {"guid": "381b4222-f694-41f0-9685-ff5bb260df2e"}
    assert ("powercfg", "/setactive", "11111111-2222-3333-4444-555555555555") in sys.ran
    check.revert(sys, backup)
    assert sys.ran[-1] == ("powercfg", "/setactive", "381b4222-f694-41f0-9685-ff5bb260df2e")
