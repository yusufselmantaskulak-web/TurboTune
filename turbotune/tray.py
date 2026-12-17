"""Saatin yanındaki tepsi simgesi: aç, oyun modu, çıkış ve bildirimler."""

import logging
import threading

log = logging.getLogger(__name__)


def make_icon_image(size=64):
    from PIL import Image, ImageDraw

    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((2, 2, size - 2, size - 2), radius=size // 5, fill=(255, 70, 85, 255))
    # şimşek
    s = size / 64
    bolt = [(36, 8), (16, 36), (30, 36), (26, 56), (48, 26), (34, 26), (40, 8)]
    d.polygon([(x * s, y * s) for x, y in bolt], fill=(255, 255, 255, 255))
    return img


class Tray:
    def __init__(self, service, on_open, on_quit):
        self.service = service
        self.on_open = on_open
        self.on_quit = on_quit
        self.icon = None

    def start(self):
        try:
            import pystray
        except ImportError:
            log.warning("pystray yok, tepsi simgesi gösterilmeyecek")
            return

        def game_mode_checked(_item):
            return bool(self.service.db.get_setting("game_mode", True))

        def toggle_game_mode(_icon, _item):
            self.service.db.set_setting("game_mode", not game_mode_checked(None))

        menu = pystray.Menu(
            pystray.MenuItem("TurboTune'u Aç", lambda *_: self.on_open(), default=True),
            pystray.MenuItem("Otomatik Oyun Modu", toggle_game_mode, checked=game_mode_checked),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Çıkış", lambda *_: self.on_quit()),
        )
        self.icon = pystray.Icon("TurboTune", make_icon_image(), "TurboTune", menu)
        threading.Thread(target=self.icon.run, name="TurboTuneTray", daemon=True).start()
        self.service.notify = self.notify

    def notify(self, title, text):
        try:
            if self.icon:
                self.icon.notify(text, title)
        except Exception as exc:
            log.debug("bildirim gösterilemedi: %s", exc)

    def stop(self):
        if self.icon:
            try:
                self.icon.stop()
            except Exception:
                pass
