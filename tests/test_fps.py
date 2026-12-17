from turbotune.fps import fps_stats, parse_presentmon_line


def test_fps_stats_basic():
    frames = [4.0] * 99 + [10.0]  # 99 kare 250 FPS, 1 takılma
    result = fps_stats(frames)
    assert round(result["avg"]) == round(1000 / (sum(frames) / 100))
    assert round(result["low1"]) == 100  # en yavaş %1 = 10 ms


def test_fps_stats_empty():
    assert fps_stats([]) is None
    assert fps_stats([0.0, -1.0]) is None


def test_parse_presentmon_columns():
    header = "Application,ProcessID,SwapChainAddress,PresentRuntime,FrameTime,CPUBusy"
    assert parse_presentmon_line(header, "VALORANT.exe,10,0x1,DXGI,4.25,1.0") == 4.25
    old = "Application,ProcessID,MsBetweenPresents"
    assert parse_presentmon_line(old, "a.exe,1,6.5") == 6.5
    assert parse_presentmon_line(header, "bozuk satır") is None
    assert parse_presentmon_line(header, "a,1,0x1,DXGI,NA,1") is None
