from turbotune import i18n


def test_every_key_in_both_languages():
    assert set(i18n.TEXT["tr"]) == set(i18n.TEXT["en"])


def test_switch_language():
    i18n.set_lang("en")
    assert i18n.t("apply_all") == "Enable All"
    i18n.set_lang("tr")
    assert i18n.t("apply_all") == "Hepsini Etkinleştir"


def test_missing_key_returns_key():
    assert i18n.t("yok_boyle_anahtar") == "yok_boyle_anahtar"
