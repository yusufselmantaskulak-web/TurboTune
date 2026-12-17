from tests.test_windows_checks import power_sys
from turbotune.db import Database
from turbotune.gamemode import GameMode
from turbotune.games import Game


def make(tmp_path, ac="0x00000005"):
    sys = power_sys(ac)
    db = Database(tmp_path / "d.db")
    killed = []
    mode = GameMode(sys, db, kill_fn=lambda names: killed.extend(names) or list(names))
    return mode, sys, db, killed


def test_gamemode_restores_power_plan(tmp_path):
    mode, sys, _db, _k = make(tmp_path)
    mode.on_game_start(Game("valorant", "VALORANT"))
    assert ("powercfg", "/setactive", "11111111-2222-3333-4444-555555555555") in sys.ran
    mode.on_game_end()
    assert sys.ran[-1] == ("powercfg", "/setactive", "381b4222-f694-41f0-9685-ff5bb260df2e")


def test_gamemode_skips_power_when_already_high(tmp_path):
    mode, sys, _db, _k = make(tmp_path, ac="0x00000064")
    mode.on_game_start(Game("valorant", "VALORANT"))
    mode.on_game_end()
    assert not any(r[1] == "/setactive" for r in sys.ran)


def test_gamemode_closes_only_listed(tmp_path):
    mode, _sys, db, killed = make(tmp_path)
    mode.on_game_start(Game("x", "X"))
    assert killed == []
    db.set_setting("close_list", ["Discord.exe", "chrome.exe"])
    mode.on_game_start(Game("x", "X"))
    assert killed == ["Discord.exe", "chrome.exe"]


def test_gamemode_disabled(tmp_path):
    mode, sys, db, killed = make(tmp_path)
    db.set_setting("game_mode", False)
    db.set_setting("close_list", ["chrome.exe"])
    mode.on_game_start(Game("x", "X"))
    assert killed == [] and not any(r[1] == "/setactive" for r in sys.ran)


class _Proc:
    def __init__(self, name):
        self.info = {"name": name}
        self.terminated = False

    def terminate(self):
        self.terminated = True


def test_kill_processes_never_touches_protected():
    from turbotune.gamemode import kill_processes
    procs = [_Proc(n) for n in ("csrss.exe", "explorer.exe", "vgc.exe", "MsMpEng.exe", "Discord.exe")]
    killed = kill_processes(["CSRSS.exe", "explorer.exe", "vgc.exe", "msmpeng.exe", "discord.exe"], procs=procs)
    assert killed == ["Discord.exe"]
    assert [p.terminated for p in procs] == [False, False, False, False, True]
