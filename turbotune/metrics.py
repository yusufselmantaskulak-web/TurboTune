"""Anlık sistem ölçümü: CPU/RAM (psutil) + AMD ekran kartı (ADLX)."""

import psutil

GPU_KEYS = ("gpu_usage", "gpu_temp", "gpu_hotspot", "vram_mb", "gpu_clock")


def sample(api):
    out = {
        "cpu_usage": psutil.cpu_percent(interval=None),
        "ram_usage": psutil.virtual_memory().percent,
    }
    gpu = {}
    if api is not None:
        try:
            gpu = api.gpu_metrics()
        except Exception:
            gpu = {}
    for key in GPU_KEYS:
        out[key] = gpu.get(key)
    return out
