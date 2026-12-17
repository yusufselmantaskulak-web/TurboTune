"""Bilgisayarın donanımını algılar."""

from dataclasses import dataclass, field

LAPTOP_CHASSIS = {8, 9, 10, 14, 31, 32}

SCRIPT = (
    "# TurboTuneHW\n"
    "$cs=Get-CimInstance Win32_ComputerSystem; $bb=Get-CimInstance Win32_BaseBoard; "
    "[pscustomobject]@{"
    "Cpu=(Get-CimInstance Win32_Processor | Select-Object -First 1).Name; "
    "Gpus=@(Get-CimInstance Win32_VideoController | ForEach-Object Name); "
    "RamBytes=$cs.TotalPhysicalMemory; "
    "BoardMaker=$bb.Manufacturer; BoardProduct=$bb.Product; "
    "Chassis=@((Get-CimInstance Win32_SystemEnclosure).ChassisTypes); "
    "Os=(Get-CimInstance Win32_OperatingSystem).Caption}"
)

BOARD_VENDORS = [
    ("micro-star", "MSI"),
    ("msi", "MSI"),
    ("asus", "ASUS"),
    ("gigabyte", "Gigabyte"),
    ("asrock", "ASRock"),
]


@dataclass
class Hardware:
    cpu: str = "?"
    cpu_vendor: str = "?"
    gpus: list = field(default_factory=list)
    gpu_vendor: str = "?"
    ram_gb: float = 0.0
    board: str = "?"
    board_vendor: str = "?"
    is_laptop: bool = False
    os: str = "?"


def _as_list(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _vendor(name):
    low = name.lower()
    if "nvidia" in low or "geforce" in low:
        return "NVIDIA"
    if "amd" in low or "radeon" in low or "ryzen" in low:
        return "AMD"
    if "intel" in low:
        return "Intel"
    return "?"


def detect(sys) -> Hardware:
    data = sys.ps_json(SCRIPT)[0]
    gpus = [g.strip() for g in _as_list(data.get("Gpus")) if g]
    # Ayrık kart (NVIDIA/AMD) dahili Intel'den önce gelir
    vendors = [_vendor(g) for g in gpus]
    gpu_vendor = next((v for v in vendors if v in ("NVIDIA", "AMD")), vendors[0] if vendors else "?")
    maker = (data.get("BoardMaker") or "").strip()
    board_vendor = next((name for key, name in BOARD_VENDORS if key in maker.lower()), maker or "?")
    cpu = (data.get("Cpu") or "?").strip()
    return Hardware(
        cpu=cpu,
        cpu_vendor=_vendor(cpu),
        gpus=gpus,
        gpu_vendor=gpu_vendor,
        ram_gb=round((data.get("RamBytes") or 0) / 1024**3, 1),
        board=(data.get("BoardProduct") or "?").strip(),
        board_vendor=board_vendor,
        is_laptop=any(int(c) in LAPTOP_CHASSIS for c in _as_list(data.get("Chassis"))),
        os=(data.get("Os") or "?").strip(),
    )
