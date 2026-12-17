import json

from turbotune.games import (
    Game,
    epic_library,
    match_process,
    riot_library,
    steam_library,
)

VDF = '''"libraryfolders"
{
\t"0"
\t{
\t\t"path"\t\t"%s"
\t\t"apps"
\t\t{
\t\t\t"730"\t\t"123"
\t\t}
\t}
}
'''
ACF = '''"AppState"
{
\t"appid"\t\t"730"
\t"name"\t\t"Counter-Strike 2"
\t"installdir"\t\t"Counter-Strike Global Offensive"
}
'''


def test_known_game_by_exe():
    game = match_process("VALORANT-Win64-Shipping.exe", r"C:\Riot Games\VALORANT\live\x.exe", [])
    assert game.id == "valorant" and game.name == "VALORANT"


def test_steam_library_parses_vdf_and_manifest(tmp_path):
    lib = tmp_path / "lib"
    (lib / "steamapps" / "common" / "Counter-Strike Global Offensive").mkdir(parents=True)
    (lib / "steamapps" / "appmanifest_730.acf").write_text(ACF, encoding="utf-8")
    root = tmp_path / "Steam"
    (root / "steamapps").mkdir(parents=True)
    (root / "steamapps" / "libraryfolders.vdf").write_text(
        VDF % str(lib).replace("\\", "\\\\"), encoding="utf-8"
    )
    games = steam_library(root)
    assert games == [
        Game("steam_730", "Counter-Strike 2",
             str(lib / "steamapps" / "common" / "Counter-Strike Global Offensive"), "Steam")
    ]


def test_missing_steam_is_empty(tmp_path):
    assert steam_library(tmp_path / "yok") == []
    bad = tmp_path / "bad" / "steamapps"
    bad.mkdir(parents=True)
    (bad / "libraryfolders.vdf").write_text("{{{ bozuk", encoding="utf-8")
    assert steam_library(tmp_path / "bad") == []


def test_epic_library(tmp_path):
    (tmp_path / "a.item").write_text(
        json.dumps({"DisplayName": "Albion Online", "InstallLocation": r"C:\Epic\Albion", "AppName": "albion"}),
        encoding="utf-8",
    )
    (tmp_path / "b.item").write_text("bozuk", encoding="utf-8")
    assert epic_library(tmp_path) == [Game("epic_albion", "Albion Online", r"C:\Epic\Albion", "Epic")]


def test_riot_library(tmp_path):
    path = tmp_path / "RiotClientInstalls.json"
    path.write_text(json.dumps({"associated_client": {
        "C:/Riot Games/VALORANT/live/": "x", "C:/Riot Games/League of Legends/": "x"}}), encoding="utf-8")
    names = sorted(g.name for g in riot_library(path))
    assert names == ["League of Legends", "VALORANT"]


def test_match_by_install_dir():
    lib = [Game("steam_730", "Counter-Strike 2", r"D:\Steam\steamapps\common\CS", "Steam")]
    game = match_process("game.exe", r"D:\Steam\steamapps\common\CS\bin\game.exe", lib)
    assert game.id == "steam_730"
    assert match_process("game.exe", r"D:\Steam\steamapps\common\CSX\game.exe", lib) is None


def test_launchers_ignored():
    lib = [Game("epic_fn", "Fortnite", r"C:\Epic\Fortnite", "Epic")]
    for exe in ("FortniteLauncher.exe", "CrashReportClient.exe", "EpicWebHelper.exe", "EasyAntiCheat.exe"):
        assert match_process(exe, rf"C:\Epic\Fortnite\{exe}", lib) is None
    assert match_process("LeagueClient.exe", r"C:\Riot Games\League of Legends\LeagueClient.exe", []) is None
    assert match_process("RobloxStudioBeta.exe", r"C:\x\RobloxStudioBeta.exe", []) is None
