"""TurboTune giriş noktası: tek kopya, log, servis, tepsi ve pencere."""

import ctypes
import logging
import socket
import sys
import threading
from logging.handlers import RotatingFileHandler
from pathlib import Path

from . import __version__, i18n
from .service import Service, data_dir
from .tray import Tray
from .webapi import WebApi

log = logging.getLogger("turbotune")
MUTEX = "Local\\TurboTuneMutex"


def setup_logging(folder):
    folder.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(folder / "log.txt", maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.addHandler(handler)

    def hook(exc_type, exc, tb):
        logging.getLogger("turbotune").critical("Yakalanmayan hata", exc_info=(exc_type, exc, tb))

    sys.excepthook = hook
    threading.excepthook = lambda args: hook(args.exc_type, args.exc_value, args.exc_traceback)


def web_dir():
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / "turbotune" / "web"


class SingleInstance:
    """Windows mutex ile tek kopya. İkinci kopya, ilkine 'göster' mesajı yollayıp kapanır."""

    def __init__(self, folder):
        self.port_file = folder / "port"
        self.handle = ctypes.windll.kernel32.CreateMutexW(None, False, MUTEX)
        self.first = ctypes.windll.kernel32.GetLastError() != 183  # ERROR_ALREADY_EXISTS

    def notify_first(self):
        try:
            port = int(self.port_file.read_text())
            with socket.create_connection(("127.0.0.1", port), timeout=2) as s:
                s.sendall(b"show")
        except (OSError, ValueError):
            pass

    def listen(self, on_show):
        server = socket.socket()
        server.bind(("127.0.0.1", 0))
        server.listen(2)
        self.port_file.write_text(str(server.getsockname()[1]))

        def loop():
            while True:
                try:
                    conn, _ = server.accept()
                    with conn:
                        if conn.recv(16) == b"show":
                            on_show()
                except OSError:
                    break

        threading.Thread(target=loop, name="TurboTuneSingle", daemon=True).start()


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    folder = data_dir()
    setup_logging(folder)
    log.info("TurboTune %s başlıyor %s", __version__, argv)

    single = SingleInstance(folder)
    if not single.first:
        single.notify_first()
        return

    import webview

    service = Service()
    i18n.set_lang(service.db.get_setting("lang", "tr"))
    api = WebApi(service)
    start_hidden = "--tray" in argv
    state = {"quitting": False}

    window = webview.create_window(
        f"TurboTune {__version__}",
        url=str(web_dir() / "index.html"),
        js_api=api,
        width=1240,
        height=800,
        min_size=(980, 640),
        background_color="#0f1115",
        hidden=start_hidden,
    )
    api._set_window(window)

    def show():
        window.show()
        window.restore()

    def quit_app():
        state["quitting"] = True
        service.stop()
        tray.stop()
        window.destroy()

    def on_closing():
        if state["quitting"]:
            return True
        window.hide()  # kapatınca tepsiye küçül, takip devam etsin
        tray.notify("TurboTune arka planda", "Oyun süren takip ediliyor. Kapatmak için simgeye sağ tıkla → Çıkış.")
        return False

    window.events.closing += on_closing
    tray = Tray(service, on_open=show, on_quit=quit_app)
    single.listen(show)

    def boot():
        try:
            service.load()
        except Exception:
            log.exception("Servis yüklenemedi")
            service.loaded.set()

    def started():
        tray.start()
        threading.Thread(target=boot, name="TurboTuneBoot", daemon=True).start()

    webview.start(started, private_mode=False, storage_path=str(folder / "webview"))
    service.stop()
    log.info("TurboTune kapandı")
