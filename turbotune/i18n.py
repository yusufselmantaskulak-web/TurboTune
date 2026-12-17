"""Arayüz metinleri (Türkçe / English)."""

TEXT = {
    "tr": {
        "nav_overview": "Genel Bakış",
        "nav_optimize": "Optimizasyon",
        "nav_oc": "Overclock",
        "nav_profiles": "Profiller",
        "nav_bios": "BIOS",
        "apply_all": "Hepsini Etkinleştir",
        "apply_selected": "Seçilenleri Uygula",
        "revert_all": "Hepsini Geri Al",
        "rescan": "Yeniden Tara",
        "scanning": "Taranıyor...",
        "working": "Uygulanıyor...",
        "summary": "{good} iyi · {improve} iyileştirilebilir · {info} bilgi",
        "cpu": "İşlemci",
        "gpu": "Ekran Kartı",
        "ram": "RAM",
        "board": "Anakart",
        "display": "Ekran",
        "os": "İşletim Sistemi",
        "confirm_title": "Onay",
        "confirm_apply": "Şu ayarlar değiştirilecek:\n\n{items}\n\nHepsi yedeklenir ve 'Hepsini Geri Al' ile eski haline döner.",
        "confirm_irreversible": "\n\nDİKKAT: Şunlar geri alınamaz: {items}",
        "nothing": "Uygulanacak bir şey yok, her şey zaten iyi görünüyor.",
        "done": "Tamamlandı",
        "oc_warning": "Overclock, ekran kartını fabrika ayarlarının dışında çalıştırır. AMD'nin kendi "
        "otomatik ayar sistemi kullanılır ve güvenli sınırlar içinde kalır, ama yine de oyunda "
        "donma veya kapanma olursa 'Fabrika Ayarına Dön' tuşuna bas.",
        "oc_accept": "Riskleri anladım, overclock bölümünü aç",
        "oc_cool": "Serin (Otomatik Undervolt)",
        "oc_cool_desc": "Daha az ısı ve ses, çoğu zaman daha stabil yüksek hız. İlk denemek için en iyisi.",
        "oc_fast": "Hızlı (Otomatik GPU Overclock)",
        "oc_fast_desc": "Ekran kartının çekirdek hızını artırır.",
        "oc_memory": "Bellek (Otomatik VRAM Overclock)",
        "oc_memory_desc": "Ekran kartı belleğinin hızını artırır.",
        "oc_factory": "Fabrika Ayarına Dön",
        "oc_state_factory": "Şu an: fabrika ayarı",
        "oc_state_tuned": "Şu an: ayarlanmış",
        "oc_unsupported": "Bu ekran kartı için overclock henüz desteklenmiyor (şu an sadece AMD Radeon). "
        "Windows optimizasyonları yine de çalışır.",
        "unsupported": "desteklenmiyor",
        "profile_save": "Ayarlarımı Kaydet",
        "profile_load": "Profil Yükle",
        "profile_desc": "AMD Software'deki grafik, ekran ve renk ayarlarını bir dosyaya kaydet. "
        "Bir şey bozulursa geri yükle ya da dosyayı arkadaşınla paylaş.",
        "profile_saved": "Kaydedildi: {path}",
        "profile_loaded": "Profil uygulandı.",
        "bios_desc": "BIOS ayarları Windows'tan değiştirilemez. Ama aşağıdaki tuş bilgisayarı direkt "
        "BIOS ekranına yeniden başlatır; sonra şu adımları izle:",
        "bios_reboot": "BIOS'a Yeniden Başlat",
        "bios_confirm": "Bilgisayar 5 saniye içinde yeniden başlayıp BIOS'a girecek. Açık işlerini kaydettin mi?",
        "xmp": "RAM hızı (XMP / EXPO)",
        "sam": "Smart Access Memory / Re-Size BAR",
        "admin_needed": "Bazı ayarlar için yönetici izni gerekir. Programı sağ tık → 'Yönetici olarak çalıştır' ile aç.",
        "lang": "EN",
    },
    "en": {
        "nav_overview": "Overview",
        "nav_optimize": "Optimize",
        "nav_oc": "Overclock",
        "nav_profiles": "Profiles",
        "nav_bios": "BIOS",
        "apply_all": "Enable All",
        "apply_selected": "Apply Selected",
        "revert_all": "Undo All",
        "rescan": "Rescan",
        "scanning": "Scanning...",
        "working": "Applying...",
        "summary": "{good} good · {improve} can improve · {info} info",
        "cpu": "CPU",
        "gpu": "Graphics Card",
        "ram": "RAM",
        "board": "Motherboard",
        "display": "Display",
        "os": "Operating System",
        "confirm_title": "Confirm",
        "confirm_apply": "These settings will change:\n\n{items}\n\nEverything is backed up and 'Undo All' restores it.",
        "confirm_irreversible": "\n\nWARNING: These cannot be undone: {items}",
        "nothing": "Nothing to apply, everything already looks good.",
        "done": "Done",
        "oc_warning": "Overclocking runs your graphics card beyond factory settings. AMD's own automatic "
        "tuning is used and stays within safe limits, but if a game freezes or crashes, press "
        "'Reset to Factory'.",
        "oc_accept": "I understand the risks, unlock overclocking",
        "oc_cool": "Cool (Auto Undervolt)",
        "oc_cool_desc": "Less heat and noise, often steadier high clocks. Best first try.",
        "oc_fast": "Fast (Auto GPU Overclock)",
        "oc_fast_desc": "Raises the GPU core clock.",
        "oc_memory": "Memory (Auto VRAM Overclock)",
        "oc_memory_desc": "Raises the video memory clock.",
        "oc_factory": "Reset to Factory",
        "oc_state_factory": "Now: factory settings",
        "oc_state_tuned": "Now: tuned",
        "oc_unsupported": "Overclocking is not supported for this graphics card yet (AMD Radeon only for now). "
        "Windows optimizations still work.",
        "unsupported": "not supported",
        "profile_save": "Save My Settings",
        "profile_load": "Load Profile",
        "profile_desc": "Save your AMD Software graphics, display and color settings to a file. "
        "Restore it if something breaks, or share it with a friend.",
        "profile_saved": "Saved: {path}",
        "profile_loaded": "Profile applied.",
        "bios_desc": "BIOS settings can't be changed from Windows. But the button below restarts the PC "
        "straight into the BIOS; then follow these steps:",
        "bios_reboot": "Restart into BIOS",
        "bios_confirm": "The PC will restart into the BIOS in 5 seconds. Did you save your work?",
        "xmp": "RAM speed (XMP / EXPO)",
        "sam": "Smart Access Memory / Re-Size BAR",
        "admin_needed": "Some settings need administrator rights. Right-click the app → 'Run as administrator'.",
        "lang": "TR",
    },
}

_lang = "tr"


def set_lang(lang):
    global _lang
    _lang = lang if lang in TEXT else "tr"


def get_lang():
    return _lang


def t(key, **kwargs):
    text = TEXT[_lang].get(key, key)
    return text.format(**kwargs) if kwargs else text
