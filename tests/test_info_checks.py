import os
from datetime import date

from tests.fakes import FakeSystem
from turbotune.checks.base import Status
from turbotune.checks.info import (
    BackgroundAppsCheck,
    BiosRebootAction,
    GpuDriverCheck,
    RamXmpCheck,
    TempFilesCheck,
    bios_steps,
)


def ram_sys(speed, configured):
    sys = FakeSystem()
    sys.ps["Win32_PhysicalMemory"] = [
        {"Speed": speed, "ConfiguredClockSpeed": configured},
        {"Speed": speed, "ConfiguredClockSpeed": configured},
    ]
    return sys


def test_ram_xmp_off():
    result = RamXmpCheck("MSI").scan(ram_sys(3200, 2133))
    assert result.status == Status.IMPROVE
    assert "2133" in result.detail and "3200" in result.detail
    assert "A-XMP" in result.detail


def test_ram_ok():
    assert RamXmpCheck("MSI").scan(ram_sys(3200, 3200)).status == Status.GOOD


def test_bios_steps_msi_xmp():
    assert "A-XMP" in bios_steps("MSI", "xmp")
    assert "Re-Size BAR" in bios_steps("MSI", "sam")
    assert bios_steps("Bilinmeyen", "xmp")  # genel metin döner


def gpu_sys(driver_date):
    sys = FakeSystem()
    sys.ps["Win32_VideoController"] = [
        {"Name": "AMD Radeon RX 6600", "DriverVersion": "32.0.21025.1024", "DriverDate": driver_date}
    ]
    return sys


def test_driver_old():
    check = GpuDriverCheck(today=date(2026, 12, 17))
    assert check.scan(gpu_sys("2026-01-10")).status == Status.IMPROVE
    result = check.scan(gpu_sys("2026-11-20"))
    assert result.status == Status.GOOD
    assert "RX 6600" in result.detail


def test_background_lists_top5():
    sys = FakeSystem()
    sys.ps["Get-Process"] = [
        {"Name": f"app{i}", "MB": 100 * i} for i in range(1, 8)
    ] + [{"Name": "Idle", "MB": 9999}]
    result = BackgroundAppsCheck().scan(sys)
    assert result.status == Status.INFO
    assert "app7" in result.detail and "app3" in result.detail
    assert "app2" not in result.detail and "Idle" not in result.detail


def test_temp_skips_locked_file(tmp_path, monkeypatch):
    (tmp_path / "a.tmp").write_bytes(b"x" * 1000)
    (tmp_path / "kilitli.tmp").write_bytes(b"x" * 1000)
    sub = tmp_path / "klasor"
    sub.mkdir()
    (sub / "b.tmp").write_bytes(b"x" * 1000)
    real_remove = os.remove

    def fake_remove(path):
        if str(path).endswith("kilitli.tmp"):
            raise PermissionError("kullanımda")
        real_remove(path)

    monkeypatch.setattr(os, "remove", fake_remove)
    check = TempFilesCheck(str(tmp_path))
    assert check.reversible is False
    assert check.scan(FakeSystem()).status == Status.GOOD  # 3 KB < 500 MB
    result = check.apply(FakeSystem())
    assert result["deleted"] == 2
    assert result["skipped"] == 1
    assert (tmp_path / "kilitli.tmp").exists()
    assert not sub.exists()


def test_bios_reboot_command():
    sys = FakeSystem()
    BiosRebootAction().run(sys)
    assert sys.ran == [("shutdown", "/r", "/fw", "/t", "5")]
