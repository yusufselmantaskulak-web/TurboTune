"""Gerçek AMD kartında SADECE OKUYAN test. AMD yoksa atlanır."""

import pytest

from turbotune.amd.adlx import FLAGS, open_amd

api = open_amd()
pytestmark = pytest.mark.skipif(api is None, reason="AMD ADLX yok")


def test_live_reads_flags():
    assert "Radeon" in api.gpu_name()
    for name in FLAGS:
        assert api.get_flag(name) in (True, False, None)
    assert isinstance(api.get_flag("anti_lag"), bool)


def test_live_reads_display_and_tuning():
    assert api.get_color()["temperature"] > 0
    assert api.refresh_rate() > 30
    assert api.get_vsync() in (0, 1, 2, 3)
    assert isinstance(api.tuning_at_factory(), bool)
    assert set(api.auto_tuning_support()) == {"undervolt", "oc_gpu", "oc_vram"}
    low, high, cur = api.power_limit()
    assert low <= cur <= high
    assert api.sam_enabled() in (True, False, None)


def test_live_gpu_metrics():
    m = api.gpu_metrics()
    assert 0 <= m["gpu_usage"] <= 100
    assert 10 < m["gpu_temp"] < 110
    assert m["vram_mb"] > 0
