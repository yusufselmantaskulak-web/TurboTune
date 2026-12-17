import pytest

from tests.fake_amd import FakeAmd
from turbotune.checks.amd import OC_PROFILES, amd_checks, apply_oc, reset_oc
from turbotune.checks.base import Status


def by_id(api):
    return {c.id: c for c in amd_checks(api, board_vendor="MSI")}


def test_flag_roundtrip():
    api = FakeAmd()
    check = by_id(api)["amd_anti_lag"]
    assert check.auto is True
    assert check.scan(None).status == Status.IMPROVE
    backup = check.apply(None)
    assert api.flags["anti_lag"] is True
    assert check.scan(None).status == Status.GOOD
    check.revert(None, backup)
    assert api.flags["anti_lag"] is False


def test_auto_flags_targets():
    api = FakeAmd()
    checks = by_id(api)
    for check in checks.values():
        if check.auto and check.can_apply:
            check.apply(None)
    assert api.flags["chill"] is False
    assert api.flags["rsr"] is False
    assert api.flags["enhanced_sync"] is False
    assert api.flags["freesync"] is True
    assert api.flags["boost"] is False  # isteğe bağlı: otomatik değil
    assert api.vsync == 1


def test_manual_flag_is_optional():
    check = by_id(FakeAmd())["amd_boost"]
    assert check.auto is False
    assert check.scan(None).status == Status.INFO


def test_unsupported_flag_is_info():
    check = by_id(FakeAmd(chill=None))["amd_chill"]
    result = check.scan(None)
    assert result.status == Status.INFO
    assert check.can_apply is False


def test_vsync_roundtrip():
    api = FakeAmd()
    check = by_id(api)["amd_vsync"]
    backup = check.apply(None)
    assert api.vsync == 1
    check.revert(None, backup)
    assert api.vsync == 3


def test_sam_off_shows_bios_steps():
    api = FakeAmd()
    api.sam = False
    result = by_id(api)["amd_sam"].scan(None)
    assert result.status == Status.IMPROVE
    assert "Re-Size BAR" in result.detail


def test_oc_profiles_use_amd_auto_tuning():
    api = FakeAmd()
    assert set(OC_PROFILES) == {"cool", "fast", "memory"}
    apply_oc(api, "cool")
    assert api.auto_started == ["undervolt"]


def test_oc_profile_unsupported_raises():
    with pytest.raises(RuntimeError):
        apply_oc(FakeAmd(), "memory")


def test_reset_oc():
    api = FakeAmd()
    apply_oc(api, "fast")
    reset_oc(api)
    assert api.factory is True


def test_oc_state_reads_support_and_factory():
    from turbotune.checks.amd import oc_state

    api = FakeAmd()
    state = oc_state(api)
    assert state == {"support": {"undervolt": True, "oc_gpu": True, "oc_vram": False}, "at_factory": True, "active": None}
    apply_oc(api, "cool")
    assert oc_state(api)["at_factory"] is False


def test_oc_state_names_active_profile():
    from turbotune.checks.amd import oc_state
    api = FakeAmd()
    assert oc_state(api)["active"] is None
    apply_oc(api, "cool")
    assert oc_state(api)["active"] == "cool"
    reset_oc(api)
    assert oc_state(api)["active"] is None
