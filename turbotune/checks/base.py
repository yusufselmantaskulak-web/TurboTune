from dataclasses import dataclass
from enum import Enum


class Status(Enum):
    GOOD = "iyi"
    IMPROVE = "iyileştirilebilir"
    INFO = "bilgi"
    ERROR = "hata"


@dataclass
class CheckResult:
    status: Status
    detail: str


class Check:
    id = ""
    title = ""
    category = ""
    description = ""
    can_apply = False
    auto = True  # "Hepsini Etkinleştir" bunu uygular mı
    reversible = True
    needs_restart = False
    needs_logoff = False

    def scan(self, sys) -> CheckResult:
        raise NotImplementedError

    def apply(self, sys) -> dict:
        raise NotImplementedError

    def revert(self, sys, backup: dict):
        raise NotImplementedError


@dataclass
class RegValue:
    root: str
    path: str
    name: str
    kind: str
    desired: object
    default: object


class RegistryCheck(Check):
    can_apply = True

    def __init__(self, id, title, category, description, values, **flags):
        self.id = id
        self.title = title
        self.category = category
        self.description = description
        self.values = values
        for key, value in flags.items():
            setattr(self, key, value)

    def _effective(self, sys, v):
        current = sys.reg_get(v.root, v.path, v.name)
        return v.default if current is None else current

    def scan(self, sys):
        if all(self._effective(sys, v) == v.desired for v in self.values):
            return CheckResult(Status.GOOD, "Zaten en iyi ayarda.")
        return CheckResult(Status.IMPROVE, self.description)

    def apply(self, sys):
        old = [
            [v.root, v.path, v.name, sys.reg_get(v.root, v.path, v.name), v.kind]
            for v in self.values
        ]
        for v in self.values:
            sys.reg_set(v.root, v.path, v.name, v.desired, v.kind)
        return {"values": old}

    def revert(self, sys, backup):
        for root, path, name, value, kind in backup["values"]:
            if value is None:
                sys.reg_delete(root, path, name)
            else:
                sys.reg_set(root, path, name, value, kind)
