from tests.fake_amd import FakeAmd
from tests.fakes import FakeSystem
from turbotune.backup import BackupStore
from turbotune.checks.base import Check, CheckResult, RegistryCheck, RegValue, Status
from turbotune.engine import Engine, build_checks
from turbotune.hardware import Hardware
from turbotune.system import HKCU


class Broken(Check):
    id = "broken"
    title = "Bozuk"

    def scan(self, sys):
        raise RuntimeError("patladı")


def reg_check(id="t", auto=True):
    check = RegistryCheck(id, "Test", "Windows", "açıklama",
                          [RegValue(HKCU, r"Software\T", id, "dword", 1, 0)])
    check.auto = auto
    return check


def make(tmp_path, checks):
    return Engine(FakeSystem(), checks, BackupStore(tmp_path / "b.json"))


def test_scan_error_isolated(tmp_path):
    engine = make(tmp_path, [Broken(), reg_check()])
    results = engine.scan_all()
    assert results["broken"].status == Status.ERROR
    assert "patladı" in results["broken"].detail
    assert results["t"].status == Status.IMPROVE


def test_apply_twice_keeps_original_backup(tmp_path):
    engine = make(tmp_path, [reg_check()])
    engine.apply(["t"])
    engine.system.reg_set(HKCU, r"Software\T", "t", 7, "dword")
    engine.apply(["t"])
    engine.revert_all()
    assert (HKCU, r"Software\T", "t") not in engine.system.reg  # ilk hali: yoktu


def test_revert_all_clears_store(tmp_path):
    engine = make(tmp_path, [reg_check()])
    engine.apply(["t"])
    assert engine.has_backup()
    messages = engine.revert_all()
    assert "t" in messages
    assert not engine.has_backup()


def test_apply_auto_skips_manual_and_irreversible(tmp_path):
    irreversible = reg_check("geri_alinamaz")
    irreversible.reversible = False
    engine = make(tmp_path, [reg_check("a"), reg_check("m", auto=False), irreversible])
    engine.scan_all()
    applied = engine.apply_auto()
    assert set(applied) == {"a"}


def test_apply_error_reported(tmp_path):
    class Fails(Check):
        id = "f"
        can_apply = True

        def scan(self, sys):
            return CheckResult(Status.IMPROVE, "")

        def apply(self, sys):
            raise PermissionError("yönetici gerekli")

    engine = make(tmp_path, [Fails()])
    messages = engine.apply(["f"])
    assert "yönetici gerekli" in messages["f"]
    assert not engine.has_backup()


def test_build_checks_with_and_without_amd():
    hw = Hardware(board_vendor="MSI", gpu_vendor="AMD")
    with_amd = {c.id for c in build_checks(hw, FakeAmd())}
    without = {c.id for c in build_checks(hw, None)}
    assert "amd_anti_lag" in with_amd and "power_plan" in with_amd
    assert "amd_anti_lag" not in without and "game_mode" in without
