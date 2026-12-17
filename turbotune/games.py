"""Oyun kütüphanesi (Steam, Epic, Riot) ve çalışan oyunu tanıma. Sadece okur."""

import json
import logging
import os
import re
from dataclasses import dataclass
from pathlib import Path

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Game:
    id: str
    name: str
    install_dir: str = ""
    source: str = ""


# Exe adı (küçük harf) -> (id, görünen ad)
KNOWN_GAMES = {
    "valorant-win64-shipping.exe": ("valorant", "VALORANT"),
    "league of legends.exe": ("lol", "League of Legends"),
    "cs2.exe": ("cs2", "Counter-Strike 2"),
    "robloxplayerbeta.exe": ("roblox", "Roblox"),
    "fortniteclient-win64-shipping.exe": ("fortnite", "Fortnite"),
    "r5apex.exe": ("apex", "Apex Legends"),
    "r5apex_dx12.exe": ("apex", "Apex Legends"),
    "gta5.exe": ("gta5", "Grand Theft Auto V"),
    "gta5_enhanced.exe": ("gta5", "Grand Theft Auto V"),
    "rocketleague.exe": ("rocketleague", "Rocket League"),
    "overwatch.exe": ("overwatch", "Overwatch 2"),
    "dota2.exe": ("dota2", "Dota 2"),
    "eldenring.exe": ("eldenring", "Elden Ring"),
    "minecraft.windows.exe": ("minecraft", "Minecraft"),
    "javaw.exe_minecraft": ("minecraft", "Minecraft"),
    "albiononline.exe": ("albion", "Albion Online"),
    "rainbowsix.exe": ("r6", "Rainbow Six Siege"),
    "pubg-win64-shipping.exe": ("pubg", "PUBG"),
    "tslgame.exe": ("pubg", "PUBG"),
    "cod.exe": ("cod", "Call of Duty"),
    "marvel-win64-shipping.exe": ("rivals", "Marvel Rivals"),
    "deltaforce-win64-shipping.exe": ("deltaforce", "Delta Force"),
}

# Oyun klasöründe olsa da oyun olmayan programlar
NOT_GAME = re.compile(
    r"launcher|crash|helper|updater|anticheat|bootstrapper|cefprocess|webview|unins|setup|"
    r"redist|vc_redist|dxsetup|leagueclient|riotclient|studio|steam|epicgames|eos",
    re.IGNORECASE,
)

RIOT_DIRS = {"valorant": Game("valorant", "VALORANT", source="Riot"),
             "league of legends": Game("lol", "League of Legends", source="Riot")}


def _vdf_values(text, key):
    return re.findall(rf'"{key}"\s+"((?:[^"\\]|\\.)*)"', text)


def steam_library(steam_root):
    root = Path(steam_root)
    try:
        text = (root / "steamapps" / "libraryfolders.vdf").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    games = []
    for lib in _vdf_values(text, "path"):
        lib_path = Path(lib.replace("\\\\", "\\"))
        for manifest in sorted((lib_path / "steamapps").glob("appmanifest_*.acf")):
            try:
                m = manifest.read_text(encoding="utf-8", errors="replace")
                appid = _vdf_values(m, "appid")[0]
                name = _vdf_values(m, "name")[0]
                installdir = _vdf_values(m, "installdir")[0]
            except (OSError, IndexError):
                continue
            if "Steamworks" in name or "Redistributable" in name:
                continue
            games.append(Game(f"steam_{appid}", name, str(lib_path / "steamapps" / "common" / installdir), "Steam"))
    return games


def epic_library(manifest_dir):
    games = []
    for item in sorted(Path(manifest_dir).glob("*.item")):
        try:
            data = json.loads(item.read_text(encoding="utf-8"))
            games.append(Game(f"epic_{data['AppName'].lower()}", data["DisplayName"], data["InstallLocation"], "Epic"))
        except (OSError, ValueError, KeyError):
            continue
    return games


def riot_library(installs_json):
    try:
        data = json.loads(Path(installs_json).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    found = []
    for path in data.get("associated_client", {}):
        for key, game in RIOT_DIRS.items():
            if key in path.lower() and game not in found:
                found.append(Game(game.id, game.name, path, "Riot"))
    return found


def scan_library():
    program_data = os.environ.get("ProgramData", r"C:\ProgramData")
    steam_roots = [
        Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Steam",
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Steam",
    ]
    games = []
    for root in steam_roots:
        games += steam_library(root)
    games += epic_library(Path(program_data) / "Epic" / "EpicGamesLauncher" / "Data" / "Manifests")
    games += riot_library(Path(program_data) / "Riot Games" / "RiotClientInstalls.json")
    seen, unique = set(), []
    for g in games:
        if g.id not in seen:
            seen.add(g.id)
            unique.append(g)
    return unique


def _under(path, folder):
    try:
        p = os.path.normcase(os.path.abspath(path))
        f = os.path.normcase(os.path.abspath(folder))
        return os.path.commonpath([p, f]) == f
    except ValueError:
        return False


def match_process(exe_name, exe_path, library):
    """Çalışan bir süreç oyun mu? Oyunsa Game, değilse None."""
    known = KNOWN_GAMES.get((exe_name or "").lower())
    if known:
        return Game(known[0], known[1], source="Bilinen")
    if not exe_name or NOT_GAME.search(exe_name) or not exe_path:
        return None
    for game in library:
        if game.source in ("Steam", "Epic") and game.install_dir and _under(exe_path, game.install_dir):
            return game
    return None
