"""AMD ayarlarını profil dosyasına kaydetme ve geri yükleme."""

import json
from pathlib import Path

from .amd.adlx import FLAGS

FORMAT = 1


def snapshot(api) -> dict:
    flags = {}
    for name in FLAGS:
        value = api.get_flag(name)
        if value is not None:
            flags[name] = value
    data = {"format": FORMAT, "app": "TurboTune", "gpu": api.gpu_name(), "flags": flags}
    vsync = api.get_vsync()
    if vsync is not None:
        data["vsync"] = vsync
    color = api.get_color()
    if color:
        data["color"] = color
    return data


def apply_profile(api, data) -> list:
    warnings = []
    if data.get("gpu") and data["gpu"] != api.gpu_name():
        warnings.append(f"Bu profil {data['gpu']} için yapılmış; senin kartın {api.gpu_name()}.")
    for name, value in data.get("flags", {}).items():
        if name not in FLAGS:
            continue
        try:
            if api.get_flag(name) is None:
                raise RuntimeError
            api.set_flag(name, bool(value))
        except Exception:
            warnings.append(f"'{name}' bu sistemde uygulanamadı.")
    if "vsync" in data:
        try:
            api.set_vsync(int(data["vsync"]))
        except Exception:
            warnings.append("'vsync' uygulanamadı.")
    if data.get("color"):
        try:
            api.set_color({k: int(v) for k, v in data["color"].items()})
        except Exception:
            warnings.append("Renk ayarları uygulanamadı.")
    return warnings


def save(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def load(path) -> dict:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"Profil dosyası okunamadı: {exc}") from exc
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        raise ValueError("Bu bir TurboTune profil dosyası değil ya da sürümü farklı.")
    return data
