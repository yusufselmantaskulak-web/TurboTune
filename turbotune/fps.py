"""FPS ölçümü: Intel PresentMon çıktısından ortalama FPS ve %1 low hesaplar."""

import logging
import os
import subprocess
import sys
import threading
from pathlib import Path

log = logging.getLogger(__name__)
FRAME_COLUMNS = ("FrameTime", "MsBetweenPresents")
MAX_FRAMES = 2_000_000  # ~2.5 saat 240 FPS; bellek sınırı


def fps_stats(frame_ms):
    frames = [f for f in frame_ms if f and f > 0]
    if not frames:
        return None
    mean = sum(frames) / len(frames)
    worst = sorted(frames, reverse=True)[: max(1, len(frames) // 100)]
    return {"avg": 1000.0 / mean, "low1": 1000.0 / (sum(worst) / len(worst))}


def parse_presentmon_line(header, line):
    cols = header.strip().split(",")
    idx = next((cols.index(c) for c in FRAME_COLUMNS if c in cols), None)
    parts = line.strip().split(",")
    if idx is None or len(parts) != len(cols):
        return None
    try:
        return float(parts[idx])
    except ValueError:
        return None


def presentmon_path():
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    path = base / "vendor" / "PresentMon.exe"
    return path if path.exists() else None


class FpsCapture:
    """Bir oyunun karelerini arka planda PresentMon ile toplar. Başlatamazsa sessizce boş döner."""

    def __init__(self, process_name, exe_path=None):
        self.process_name = process_name
        self.exe_path = exe_path or presentmon_path()
        self.frames = []
        self._proc = None
        self._thread = None

    def start(self):
        if not self.exe_path:
            log.info("PresentMon bulunamadı, FPS ölçülmeyecek")
            return False
        try:
            self._proc = subprocess.Popen(
                [
                    str(self.exe_path), "--process_name", self.process_name, "--output_stdout",
                    "--no_console_stats", "--stop_existing_session", "--session_name", "TurboTune",
                    "--terminate_on_proc_exit", "--no_track_input",
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except OSError as exc:
            log.warning("PresentMon başlatılamadı: %s", exc)
            return False
        self._thread = threading.Thread(target=self._read, daemon=True)
        self._thread.start()
        return True

    def _read(self):
        header = None
        for line in self._proc.stdout:
            if header is None:
                if any(c in line for c in FRAME_COLUMNS):
                    header = line
                continue
            value = parse_presentmon_line(header, line)
            if value is not None and len(self.frames) < MAX_FRAMES:
                self.frames.append(value)

    def current(self, last=240):
        return fps_stats(self.frames[-last:])

    def stop(self):
        if self._proc and self._proc.poll() is None:
            try:
                self._proc.terminate()
                self._proc.wait(timeout=5)
            except (OSError, subprocess.TimeoutExpired):
                try:
                    os.kill(self._proc.pid, 9)
                except OSError:
                    pass
        return self.frames
