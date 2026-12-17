import pytest

from tests.fake_amd import FakeAmd
from turbotune.profile import apply_profile, load, save, snapshot


def test_snapshot_roundtrip(tmp_path):
    mine = FakeAmd(anti_lag=True, rsr=False)
    mine.vsync = 1
    mine.color["saturation"] = 130
    path = tmp_path / "benim.json"
    save(path, snapshot(mine))

    other = FakeAmd()
    warnings = apply_profile(other, load(path))
    assert warnings == []
    assert other.flags == mine.flags
    assert other.vsync == 1
    assert other.color["saturation"] == 130


def test_snapshot_skips_unsupported():
    data = snapshot(FakeAmd(chill=None))
    assert "chill" not in data["flags"]
    assert data["format"] == 1
    assert data["gpu"] == "AMD Radeon RX 6600"


def test_load_corrupt_raises(tmp_path):
    path = tmp_path / "bozuk.json"
    path.write_text("bu json değil", encoding="utf-8")
    with pytest.raises(ValueError, match="okunamadı"):
        load(path)
    path.write_text('{"format": 99}', encoding="utf-8")
    with pytest.raises(ValueError, match="TurboTune"):
        load(path)


def test_apply_warns_other_gpu_and_unsupported():
    data = snapshot(FakeAmd())
    target = FakeAmd(chill=None)
    target.name = "AMD Radeon RX 7800 XT"
    warnings = apply_profile(target, data)
    assert any("RX 6600" in w for w in warnings)
    assert any("chill" in w for w in warnings)
    assert target.flags["rsr"] is True  # diğer ayarlar yine uygulandı
