"""Windows ile konuşan tek katman. Kontroller sisteme sadece buradan dokunur."""

import json
import subprocess

HKCU = "HKCU"
HKLM = "HKLM"

# Pencere açılmasın diye (exe içinde komut çalıştırırken)
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class System:
    def reg_get(self, root, path, name):
        raise NotImplementedError

    def reg_set(self, root, path, name, value, kind):
        raise NotImplementedError

    def reg_delete(self, root, path, name):
        raise NotImplementedError

    def run(self, args):
        raise NotImplementedError

    def ps_json(self, script):
        raise NotImplementedError

    def reg_enum(self, root, path):
        """Anahtardaki değerler: [(ad, değer)]. Anahtar yoksa boş liste."""
        raise NotImplementedError

    def run_ps(self, script):
        return self.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script])


class WindowsSystem(System):
    def _root(self, root):
        import winreg

        return {HKCU: winreg.HKEY_CURRENT_USER, HKLM: winreg.HKEY_LOCAL_MACHINE}[root]

    def reg_get(self, root, path, name):
        import winreg

        try:
            with winreg.OpenKey(self._root(root), path) as key:
                return winreg.QueryValueEx(key, name)[0]
        except FileNotFoundError:
            return None

    def reg_set(self, root, path, name, value, kind):
        import winreg

        reg_type = {"dword": winreg.REG_DWORD, "sz": winreg.REG_SZ, "binary": winreg.REG_BINARY}[kind]
        with winreg.CreateKeyEx(self._root(root), path, 0, winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key, name, 0, reg_type, value)

    def reg_delete(self, root, path, name):
        import winreg

        try:
            with winreg.OpenKey(self._root(root), path, 0, winreg.KEY_SET_VALUE) as key:
                winreg.DeleteValue(key, name)
        except FileNotFoundError:
            pass

    def reg_enum(self, root, path):
        import winreg

        out = []
        try:
            with winreg.OpenKey(self._root(root), path) as key:
                i = 0
                while True:
                    try:
                        name, value, _type = winreg.EnumValue(key, i)
                    except OSError:
                        break
                    out.append((name, value))
                    i += 1
        except FileNotFoundError:
            pass
        return out

    def run(self, args):
        done = subprocess.run(
            args, capture_output=True, creationflags=_NO_WINDOW, check=True
        )
        # powercfg yerel kod sayfasıyla yazar; biz sadece GUID ve hex okuyoruz.
        return done.stdout.decode("utf-8", errors="replace")

    def ps_json(self, script):
        full = (
            "[Console]::OutputEncoding=[Text.Encoding]::UTF8; "
            + script
            + " | ConvertTo-Json -Depth 4 -Compress"
        )
        out = self.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", full])
        out = out.strip()
        if not out:
            return []
        data = json.loads(out)
        return data if isinstance(data, list) else [data]
