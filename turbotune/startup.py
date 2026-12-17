"""Windows ile başlayan programlar. Görev Yöneticisi'nin kullandığı StartupApproved anahtarıyla aç/kapat."""

from .system import HKCU, HKLM

RUN = r"Software\Microsoft\Windows\CurrentVersion\Run"
APPROVED = r"Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run"
ENABLED = bytes([2] + [0] * 11)
DISABLED = bytes([3] + [0] * 11)


import re

# Kapatılmaması gerekenler: hile koruması, güvenlik, ses/sürücü yardımcıları
IMPORTANT = re.compile(r"vanguard|securityhealth|defender|windowsdefender|realtek|amd|nvidia|intel", re.I)


def _is_enabled(flag):
    if not flag:
        return True
    return bytes(flag)[0] % 2 == 0  # 02/06 açık, 03/07 kapalı


def list_items(sys):
    items = []
    for scope in (HKCU, HKLM):
        approved = dict(sys.reg_enum(scope, APPROVED))
        for name, command in sys.reg_enum(scope, RUN):
            items.append({"name": name, "command": str(command), "scope": scope,
                          "enabled": _is_enabled(approved.get(name)),
                          "important": bool(IMPORTANT.search(name))})
    return sorted(items, key=lambda i: i["name"].lower())


def set_enabled(sys, name, scope, enabled):
    sys.reg_set(scope, APPROVED, name, ENABLED if enabled else DISABLED, "binary")
