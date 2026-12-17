from tests.fake_amd import FakeAmd
from turbotune.metrics import sample


def test_sample_without_amd():
    s = sample(None)
    assert 0 <= s["cpu_usage"] <= 100 and 0 < s["ram_usage"] <= 100
    assert s["gpu_temp"] is None


def test_sample_with_amd():
    api = FakeAmd()
    api.gpu_metrics = lambda: {"gpu_usage": 50.0, "gpu_temp": 60.0, "gpu_hotspot": 70.0, "vram_mb": 3000, "gpu_clock": 2000}
    s = sample(api)
    assert s["gpu_temp"] == 60.0 and s["vram_mb"] == 3000


def test_sample_amd_error_is_none():
    api = FakeAmd()

    def boom():
        raise RuntimeError("x")

    api.gpu_metrics = boom
    assert sample(api)["gpu_usage"] is None
