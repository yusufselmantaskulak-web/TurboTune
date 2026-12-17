import json

from tests.fake_amd import FakeAmd
from tests.fakes import FakeSystem
from turbotune import autostart
from turbotune.games import Game
from turbotune.hardware import Hardware
from turbotune.service import Service
from turbotune.system import HKCU
from turbotune.webapi import WebApi


def make(tmp_path, amd=True):
    fake = FakeAmd()
    fake.gpu_metrics = lambda: {"gpu_usage": 10.0, "gpu_temp": 50.0, "gpu_hotspot": 55.0, "vram_mb": 2000, "gpu_clock": 500}
    fake.refresh_rate = lambda: 144.0
    svc = Service(
        data_dir=tmp_path,
        system=FakeSystem(),
        hw_fn=lambda sys: Hardware(cpu="AMD Ryzen 5 5600", cpu_vendor="AMD", gpus=["AMD Radeon RX 6600"],
                                   gpu_vendor="AMD", ram_gb=32, board_vendor="MSI"),
        amd_fn=(lambda: fake) if amd else (lambda: None),
        library_fn=lambda: [Game("valorant", "VALORANT", "C:/Riot", "Riot")],
    )
    svc.load(start_loop=False)
    return svc, WebApi(svc)


def test_webapi_everything_json_serializable(tmp_path):
    svc, api = make(tmp_path)
    svc.db.start_session("valorant", "VALORANT", 1000.0, tuned=False)
    for name in ("overview", "scan", "stats", "sessions", "before_after", "games", "live",
                 "oc_state", "settings", "startup_items", "bios_info", "ping_targets"):
        json.dumps(getattr(api, name)())


def test_overview_without_amd(tmp_path):
    _svc, api = make(tmp_path, amd=False)
    data = api.overview()
    assert data["hardware"]["gpu_vendor"] == "AMD"
    assert data["amd"] is False
    assert 0 <= data["score"] <= 100


def test_drift_detected(tmp_path):
    svc, _api = make(tmp_path)
    svc.store.save("game_mode", {"values": [[HKCU, r"Software\Microsoft\GameBar", "AutoGameModeEnabled", None, "dword"]]})
    svc.system.reg_set(HKCU, r"Software\Microsoft\GameBar", "AutoGameModeEnabled", 0, "dword")
    svc.engine.scan_all()
    assert "game_mode" in svc.find_drift()


def test_save_settings_validates(tmp_path):
    _svc, api = make(tmp_path)
    api.save_settings({"temp_alert": "abc", "close_list": ["chrome.exe", 5, ""], "game_mode": False, "evil": 1})
    s = api.settings()
    assert s["temp_alert"] == 85
    assert s["close_list"] == ["chrome.exe"]
    assert s["game_mode"] is False
    assert "evil" not in s


def test_autostart_commands():
    sys = FakeSystem()
    autostart.enable(sys, r"C:\Apps\TurboTune.exe")
    cmd = sys.ran[-1]
    assert cmd[:2] == ("schtasks", "/Create") and "ONLOGON" in cmd and "HIGHEST" in cmd
    assert '"C:\\Apps\\TurboTune.exe" --tray' in cmd
    autostart.disable(sys)
    assert sys.ran[-1][:2] == ("schtasks", "/Delete")
