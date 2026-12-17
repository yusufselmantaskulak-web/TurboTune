from turbotune.amd import adlx


def test_listener_kept_alive_after_timeout(monkeypatch):
    calls = []
    monkeypatch.setattr(adlx, "_call", lambda obj, idx, *a, **k: calls.append(a) or 0)
    monkeypatch.setattr(adlx, "_release", lambda obj: None)
    api = adlx.AmdApi.__new__(adlx.AmdApi)
    monkeypatch.setattr(api, "_sub_tuning", lambda *a: object(), raising=False)
    before = len(adlx._KEEP_ALIVE)
    api.start_auto("undervolt", timeout=0)
    assert len(adlx._KEEP_ALIVE) == before + 1  # AMD sonradan çağırırsa bellek hâlâ geçerli
