from tests.fakes import FakeSystem
from turbotune.checks.base import RegistryCheck, RegValue, Status
from turbotune.system import HKCU

VAL = RegValue(HKCU, r"Software\Test", "Flag", "dword", desired=0, default=1)


def make():
    return RegistryCheck("t", "Test", "Windows", "açıklama", [VAL])


def test_registry_missing_uses_default():
    sys = FakeSystem()
    assert make().scan(sys).status == Status.IMPROVE
    sys.reg_set(HKCU, r"Software\Test", "Flag", 0, "dword")
    assert make().scan(sys).status == Status.GOOD


def test_registry_apply_then_revert_restores_missing_as_deleted():
    sys = FakeSystem()
    check = make()
    backup = check.apply(sys)
    assert sys.reg_get(HKCU, r"Software\Test", "Flag") == 0
    check.revert(sys, backup)
    assert (HKCU, r"Software\Test", "Flag") not in sys.reg


def test_registry_apply_backs_up_old_value():
    sys = FakeSystem()
    sys.reg_set(HKCU, r"Software\Test", "Flag", 5, "dword")
    check = make()
    backup = check.apply(sys)
    check.revert(sys, backup)
    assert sys.reg_get(HKCU, r"Software\Test", "Flag") == 5
