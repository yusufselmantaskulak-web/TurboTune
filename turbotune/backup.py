"""Değiştirilen ayarların asıl (ilk) hallerini saklar."""

import json
import os
from pathlib import Path


def default_path() -> Path:
    base = os.environ.get("LOCALAPPDATA") or str(Path.home())
    return Path(base) / "TurboTune" / "backup.json"


class BackupStore:
    def __init__(self, path=None):
        self.path = Path(path) if path else default_path()
        self.data = self._load()

    def _load(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def _write(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, self.path)

    def save(self, check_id, data):
        if check_id in self.data:
            return  # asıl değeri koru
        self.data[check_id] = data
        self._write()

    def get(self, check_id):
        return self.data.get(check_id)

    def remove(self, check_id):
        if self.data.pop(check_id, None) is not None:
            self._write()

    def ids(self):
        return list(self.data)
