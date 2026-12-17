"""Arayüz duman testi: gizli pencerede her sayfayı açar, JS hatası ve hata mesajı arar. Fare kullanmaz."""
import json
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import webview  # noqa: E402

from turbotune.app import web_dir  # noqa: E402
from turbotune.service import Service  # noqa: E402
from turbotune.webapi import WebApi  # noqa: E402

PAGES = ["home", "optimize", "games", "performance", "live", "network", "startup", "overclock", "profiles", "bios", "settings"]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else None

svc = Service()
api = WebApi(svc)
threading.Thread(target=lambda: svc.load(start_loop=False), daemon=True).start()
win = webview.create_window("TT smoke", url=str(web_dir() / "index.html"), js_api=api, hidden=True, width=1240, height=800)
report = {}


def run():
    time.sleep(4)
    win.evaluate_js("window.__errs=[]; window.addEventListener('error', e => window.__errs.push(String(e.message)));")
    for lang in ("tr", "en"):
        win.evaluate_js(f"lang='{lang}'")
        for page in PAGES:
            win.evaluate_js(f"go('{page}')")
            time.sleep(7 if page == "network" else 2.5)
            text = win.evaluate_js("document.querySelector('#page').innerText")
            errs = win.evaluate_js("window.__errs.splice(0)")
            bad = [w for w in ("Bir hata oldu", "Something went wrong", "undefined", "NaN") if w in (text or "")]
            box = win.evaluate_js("(p => ({h: p.clientHeight, sh: p.scrollHeight, vh: innerHeight}))(document.querySelector('#page'))")
            if box["h"] > box["vh"]:
                bad.append(f"kaydirma yok: sayfa {box['h']}px > pencere {box['vh']}px")
            report[f"{lang}/{page}"] = {"len": len(text or ""), "bad": bad, "errs": errs, "scroll": box["sh"] > box["h"]}
    win.evaluate_js("lang='tr'")
    win.destroy()


webview.start(run)
print(json.dumps(report, ensure_ascii=False, indent=1))
