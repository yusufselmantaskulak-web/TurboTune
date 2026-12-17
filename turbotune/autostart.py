"""Windows açılışında TurboTune'u tepside başlatır (Görev Zamanlayıcı, UAC sormadan yönetici olarak)."""

import subprocess

TASK = "TurboTune"


def enable(sys, exe_path):
    sys.run([
        "schtasks", "/Create", "/F", "/TN", TASK,
        "/TR", f'"{exe_path}" --tray',
        "/SC", "ONLOGON", "/RL", "HIGHEST",
    ])


def disable(sys):
    try:
        sys.run(["schtasks", "/Delete", "/F", "/TN", TASK])
    except subprocess.CalledProcessError:
        pass


def is_enabled(sys):
    try:
        sys.run(["schtasks", "/Query", "/TN", TASK])
        return True
    except (subprocess.CalledProcessError, OSError):
        return False
