"""AMD Software (Adrenalin) ayarları ve isteğe bağlı overclock profilleri."""

from .base import Check, CheckResult, Status
from .info import bios_steps

CATEGORY = "AMD Ekran Kartı"


class AmdFlagCheck(Check):
    category = CATEGORY
    can_apply = True

    def __init__(self, api, flag, desired, title, description, auto=True):
        self.api = api
        self.flag = flag
        self.desired = desired
        self.id = f"amd_{flag}"
        self.title = title
        self.description = description
        self.auto = auto

    def scan(self, sys):
        value = self.api.get_flag(self.flag)
        if value is None:
            self.can_apply = False
            return CheckResult(Status.INFO, "Bu kartta veya ekranda desteklenmiyor.")
        self.can_apply = True
        if value == self.desired:
            return CheckResult(Status.GOOD, "Zaten önerilen ayarda.")
        status = Status.IMPROVE if self.auto else Status.INFO
        return CheckResult(status, self.description)

    def apply(self, sys):
        old = self.api.get_flag(self.flag)
        self.api.set_flag(self.flag, self.desired)
        return {"value": old}

    def revert(self, sys, backup):
        self.api.set_flag(self.flag, backup["value"])


class VSyncCheck(Check):
    id = "amd_vsync"
    title = "Dikey yenilemeyi bekle (VSync)"
    category = CATEGORY
    can_apply = True
    DESIRED = 1  # Uygulama belirtmedikçe kapalı
    description = (
        "VSync sürücüden zorla açılmış. 'Uygulama belirtmedikçe kapalı' yapılınca oyun kendi "
        "ayarını kullanır, gecikme azalır."
    )

    def __init__(self, api):
        self.api = api

    def scan(self, sys):
        mode = self.api.get_vsync()
        if mode is None:
            self.can_apply = False
            return CheckResult(Status.INFO, "Desteklenmiyor.")
        if mode in (0, 1):
            return CheckResult(Status.GOOD, "Kapalı, oyun kendi ayarını kullanıyor.")
        return CheckResult(Status.IMPROVE, self.description)

    def apply(self, sys):
        old = self.api.get_vsync()
        self.api.set_vsync(self.DESIRED)
        return {"mode": old}

    def revert(self, sys, backup):
        self.api.set_vsync(backup["mode"])


class SamCheck(Check):
    id = "amd_sam"
    title = "AMD Smart Access Memory (Re-Size BAR)"
    category = "BIOS"

    def __init__(self, api, board_vendor):
        self.api = api
        self.board_vendor = board_vendor

    def scan(self, sys):
        enabled = self.api.sam_enabled()
        if enabled is None:
            return CheckResult(Status.INFO, "Bu sistemde desteklenmiyor.")
        if enabled:
            return CheckResult(Status.GOOD, "Açık. İşlemci tüm ekran kartı belleğine erişebiliyor.")
        return CheckResult(
            Status.IMPROVE,
            "Kapalı. Açılınca bazı oyunlarda FPS artar. BIOS'tan açılır: "
            + bios_steps(self.board_vendor, "sam"),
        )


def amd_checks(api, board_vendor="?"):
    flag = AmdFlagCheck
    return [
        flag(api, "anti_lag", True, "Radeon Anti-Lag",
             "Kapalı. Açılınca fareye basmanla ekranda görmen arasındaki gecikme azalır."),
        flag(api, "chill", False, "Radeon Chill",
             "Açık. FPS'i sınırlıyor; rekabetçi oyunlarda kapalı olması önerilir."),
        flag(api, "rsr", False, "Radeon Super Resolution",
             "Açık. Görüntüyü düşük çözünürlükten büyütüp bulanıklaştırır ve gecikme ekler. "
             "Valorant gibi oyunlarda kapalı önerilir."),
        flag(api, "enhanced_sync", False, "Gelişmiş Senkronizasyon (Enhanced Sync)",
             "Açık. Bazı oyunlarda takılma yapabilir; FreeSync varken gerek yok."),
        flag(api, "freesync", True, "AMD FreeSync",
             "Kapalı. Açılınca ekran yırtılması olmadan akıcı görüntü alırsın (ekranın destekliyorsa)."),
        VSyncCheck(api),
        flag(api, "boost", True, "Radeon Boost (isteğe bağlı)",
             "Hızlı hareket ederken çözünürlüğü düşürüp FPS artırır. Görüntü biraz bulanıklaşır.",
             auto=False),
        flag(api, "sharpening", True, "Görüntü Keskinleştirme (isteğe bağlı)",
             "Görüntüyü daha net gösterir. FPS'e etkisi yok denecek kadar az; zevk meselesi.",
             auto=False),
        SamCheck(api, board_vendor),
    ]


# --- Overclock (isteğe bağlı) ---
OC_PROFILES = {
    "cool": "undervolt",  # Serin: daha az ısı/ses, çoğu zaman daha stabil hız
    "fast": "oc_gpu",  # Hızlı: GPU saat hızı
    "memory": "oc_vram",  # Bellek: VRAM hızı
}


def apply_oc(api, profile):
    kind = OC_PROFILES[profile]
    if not api.auto_tuning_support().get(kind):
        raise RuntimeError("Bu kart bu profili desteklemiyor.")
    api.start_auto(kind)


def reset_oc(api):
    api.reset_tuning()


def oc_state(api):
    """Arayüzün göstereceği overclock durumu (arka plan iş parçacığında okunur)."""
    current = api.auto_tuning_current()
    active = next((p for p, kind in OC_PROFILES.items() if current.get(kind)), None)
    return {"support": api.auto_tuning_support(), "at_factory": api.tuning_at_factory(), "active": active}
