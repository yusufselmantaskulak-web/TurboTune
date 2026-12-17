"""TurboTune koyu temalı masaüstü arayüzü (Tkinter)."""

import ctypes
import os
import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tkinter import filedialog, messagebox

from . import __version__, i18n
from .amd.adlx import open_amd
from .backup import BackupStore
from .checks.amd import OC_PROFILES, apply_oc, oc_state, reset_oc
from .checks.base import Status
from .checks.info import BiosRebootAction, bios_steps
from .engine import Engine, build_checks
from .hardware import Hardware, detect
from .profile import apply_profile, load, save, snapshot
from .system import WindowsSystem

t = i18n.t

BG = "#0f1115"
PANEL = "#181b22"
PANEL2 = "#20242d"
ACCENT = "#ff4655"
TEXT = "#e8e8e8"
MUTED = "#8b93a1"
GOOD = "#3ddc84"
WARN = "#ffb020"
INFO = "#5aa9ff"
ERR = "#ff5c5c"
FONT = "Segoe UI"

STATUS_STYLE = {
    Status.GOOD: ("✔", GOOD),
    Status.IMPROVE: ("▲", WARN),
    Status.INFO: ("i", INFO),
    Status.ERROR: ("✖", ERR),
}


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


class Scrollable(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        bar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=BG)
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(win, width=e.width))
        self.canvas.configure(yscrollcommand=bar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")
        self.bind_all("<MouseWheel>", self._wheel)

    def _wheel(self, event):
        if self.winfo_exists():
            self.canvas.yview_scroll(int(-event.delta / 120), "units")


def button(parent, text, command, primary=False, state="normal"):
    return tk.Button(
        parent,
        text=text,
        command=command,
        state=state,
        bg=ACCENT if primary else PANEL2,
        fg="white" if primary else TEXT,
        activebackground="#ff6b77" if primary else "#2b303b",
        activeforeground="white",
        disabledforeground=MUTED,
        relief="flat",
        bd=0,
        padx=18,
        pady=9,
        cursor="hand2",
        font=(FONT, 11, "bold" if primary else "normal"),
    )


def label(parent, text, size=10, color=TEXT, bold=False, bg=None, wrap=0, **kw):
    return tk.Label(
        parent,
        text=text,
        fg=color,
        bg=bg or parent["bg"],
        font=(FONT, size, "bold" if bold else "normal"),
        wraplength=wrap,
        justify="left",
        anchor="w",
        **kw,
    )


class App:
    def __init__(self, root):
        self.root = root
        self.system = WindowsSystem()
        self.store = BackupStore()
        self.pool = ThreadPoolExecutor(max_workers=1)  # AMD/sistem çağrıları tek sırada
        self.hw = Hardware()
        self.api = None
        self.engine = None
        self.refresh = 0
        self.page = "nav_overview"
        self.busy = ""
        self.oc_unlocked = False
        self.oc = {"support": {}, "at_factory": True}
        self.selection = {}

        root.title(f"TurboTune {__version__}")
        root.geometry("1080x720")
        root.minsize(900, 600)
        root.configure(bg=BG)
        self.build_shell()
        self.run_bg(self._load, self._loaded, t("scanning"))

    # ---------- arka plan işleri ----------
    def run_bg(self, fn, done, busy_text):
        self.busy = busy_text
        self.render()
        future = self.pool.submit(fn)

        def poll():
            if not future.done():
                self.root.after(80, poll)
                return
            self.busy = ""
            try:
                result = future.result()
            except Exception as exc:
                messagebox.showerror("TurboTune", str(exc))
                self.render()
                return
            done(result)

        self.root.after(80, poll)

    def _load(self):
        hw = detect(self.system)
        api = open_amd() if hw.gpu_vendor == "AMD" else None
        refresh = api.refresh_rate() if api else 0
        engine = Engine(self.system, build_checks(hw, api), self.store)
        engine.scan_all()
        oc = oc_state(api) if api else {"support": {}, "at_factory": True}
        return hw, api, refresh, engine, oc

    def _loaded(self, result):
        self.hw, self.api, self.refresh, self.engine, self.oc = result
        self.reset_selection()
        self.render()

    def reset_selection(self):
        self.selection = {}
        for cid, check in self.engine.checks.items():
            res = self.engine.results.get(cid)
            if check.can_apply and res and res.status in (Status.IMPROVE, Status.INFO):
                default = res.status == Status.IMPROVE and check.auto and check.reversible
                self.selection[cid] = tk.BooleanVar(value=default)

    def rescan(self):
        def work():
            self.engine.scan_all()

        self.run_bg(work, lambda _r: (self.reset_selection(), self.render()), t("scanning"))

    # ---------- iskelet ----------
    def build_shell(self):
        self.side = tk.Frame(self.root, bg=PANEL, width=210)
        self.side.pack(side="left", fill="y")
        self.side.pack_propagate(False)
        self.main = tk.Frame(self.root, bg=BG)
        self.main.pack(side="left", fill="both", expand=True)

    def render(self):
        for w in self.side.winfo_children() + self.main.winfo_children():
            w.destroy()
        logo = tk.Frame(self.side, bg=PANEL)
        logo.pack(fill="x", pady=(22, 28), padx=20)
        label(logo, "TURBO", 20, ACCENT, True).pack(side="left")
        label(logo, "TUNE", 20, TEXT, True).pack(side="left")
        for key in ("nav_overview", "nav_optimize", "nav_oc", "nav_profiles", "nav_bios"):
            active = key == self.page
            b = tk.Button(
                self.side,
                text=("▍ " if active else "   ") + t(key),
                command=lambda k=key: self.go(k),
                anchor="w",
                bg=PANEL2 if active else PANEL,
                fg=TEXT if active else MUTED,
                activebackground=PANEL2,
                activeforeground=TEXT,
                relief="flat",
                bd=0,
                padx=18,
                pady=11,
                font=(FONT, 11, "bold" if active else "normal"),
                cursor="hand2",
            )
            b.pack(fill="x")
        bottom = tk.Frame(self.side, bg=PANEL)
        bottom.pack(side="bottom", fill="x", padx=16, pady=16)
        button(bottom, t("lang"), self.toggle_lang).pack(side="left")
        label(bottom, f"v{__version__}", 9, MUTED).pack(side="right")

        top = tk.Frame(self.main, bg=BG)
        top.pack(fill="x", padx=28, pady=(22, 8))
        label(top, t(self.page), 20, TEXT, True).pack(side="left")
        if self.busy:
            label(top, "⏳ " + self.busy, 11, WARN).pack(side="right")
        if not is_admin():
            label(self.main, "⚠ " + t("admin_needed"), 10, WARN, wrap=780).pack(fill="x", padx=28)

        body = tk.Frame(self.main, bg=BG)
        body.pack(fill="both", expand=True, padx=28, pady=12)
        if self.engine is None:
            label(body, t("scanning"), 14, MUTED).pack(pady=60)
            return
        getattr(self, "page_" + self.page.split("_", 1)[1])(body)

    def go(self, key):
        self.page = key
        self.render()

    def toggle_lang(self):
        i18n.set_lang("en" if i18n.get_lang() == "tr" else "tr")
        self.render()

    # ---------- sayfalar ----------
    def page_overview(self, body):
        grid = tk.Frame(body, bg=BG)
        grid.pack(fill="x")
        cards = [
            ("cpu", self.hw.cpu),
            ("gpu", ", ".join(self.hw.gpus) or "?"),
            ("ram", f"{self.hw.ram_gb:.0f} GB"),
            ("board", f"{self.hw.board_vendor} {self.hw.board}"),
            ("display", f"{self.refresh:.0f} Hz" if self.refresh else "—"),
            ("os", self.hw.os + (" · Laptop" if self.hw.is_laptop else "")),
        ]
        for i, (key, value) in enumerate(cards):
            card = tk.Frame(grid, bg=PANEL, padx=16, pady=14)
            card.grid(row=i // 3, column=i % 3, sticky="nsew", padx=6, pady=6)
            label(card, t(key).upper(), 9, MUTED, True).pack(anchor="w")
            label(card, value, 12, TEXT, True, wrap=230).pack(anchor="w", pady=(4, 0))
        for c in range(3):
            grid.columnconfigure(c, weight=1)

        counts = {s: 0 for s in Status}
        for res in self.engine.results.values():
            counts[res.status] += 1
        box = tk.Frame(body, bg=PANEL, padx=22, pady=22)
        box.pack(fill="x", pady=(18, 0), padx=6)
        label(
            box,
            t("summary", good=counts[Status.GOOD], improve=counts[Status.IMPROVE], info=counts[Status.INFO]),
            13,
            TEXT,
            True,
        ).pack(anchor="w")
        row = tk.Frame(box, bg=PANEL)
        row.pack(anchor="w", pady=(16, 0))
        state = "disabled" if self.busy else "normal"
        button(row, "⚡ " + t("apply_all"), self.apply_all, True, state).pack(side="left")
        button(row, t("rescan"), self.rescan, state=state).pack(side="left", padx=10)
        if self.engine.has_backup():
            button(row, t("revert_all"), self.revert_all, state=state).pack(side="left")

    def page_optimize(self, body):
        bar = tk.Frame(body, bg=BG)
        bar.pack(fill="x", pady=(0, 10))
        state = "disabled" if self.busy else "normal"
        button(bar, "⚡ " + t("apply_all"), self.apply_all, True, state).pack(side="left")
        button(bar, t("apply_selected"), self.apply_selected, state=state).pack(side="left", padx=10)
        button(bar, t("rescan"), self.rescan, state=state).pack(side="left")
        if self.engine.has_backup():
            button(bar, t("revert_all"), self.revert_all, state=state).pack(side="right")

        scroll = Scrollable(body)
        scroll.pack(fill="both", expand=True)
        by_cat = {}
        for cid, check in self.engine.checks.items():
            by_cat.setdefault(check.category, []).append(check)
        for cat, checks in by_cat.items():
            label(scroll.inner, cat.upper(), 10, MUTED, True).pack(anchor="w", pady=(14, 4))
            for check in checks:
                self.check_row(scroll.inner, check)

    def check_row(self, parent, check):
        res = self.engine.results.get(check.id)
        icon, color = STATUS_STYLE[res.status]
        row = tk.Frame(parent, bg=PANEL, padx=14, pady=10)
        row.pack(fill="x", pady=3, padx=(0, 8))
        tk.Label(row, text=icon, fg=color, bg=PANEL, font=(FONT, 14, "bold"), width=2).pack(side="left", anchor="n")
        text = tk.Frame(row, bg=PANEL)
        text.pack(side="left", fill="x", expand=True, padx=8)
        label(text, check.title, 11, TEXT, True).pack(anchor="w")
        label(text, res.detail, 10, MUTED, wrap=640).pack(anchor="w")
        var = self.selection.get(check.id)
        if var is not None:
            tk.Checkbutton(
                row, variable=var, bg=PANEL, activebackground=PANEL, selectcolor=PANEL2,
                fg=TEXT, cursor="hand2",
            ).pack(side="right")

    def page_oc(self, body):
        support = self.oc["support"]
        if not any(support.values()):
            label(body, t("oc_unsupported"), 12, MUTED, wrap=760).pack(anchor="w")
            return
        warn = tk.Frame(body, bg=PANEL, padx=18, pady=16)
        warn.pack(fill="x")
        label(warn, "⚠  " + t("oc_warning"), 11, WARN, wrap=760).pack(anchor="w")
        if not self.oc_unlocked:
            button(warn, t("oc_accept"), self.unlock_oc, True).pack(anchor="w", pady=(14, 0))
            return
        at_factory = self.oc["at_factory"]
        label(body, t("oc_state_factory" if at_factory else "oc_state_tuned"), 11, GOOD if at_factory else WARN).pack(
            anchor="w", pady=(14, 6)
        )
        state = "disabled" if self.busy else "normal"
        for profile in OC_PROFILES:
            kind = OC_PROFILES[profile]
            card = tk.Frame(body, bg=PANEL, padx=16, pady=12)
            card.pack(fill="x", pady=4)
            info = tk.Frame(card, bg=PANEL)
            info.pack(side="left", fill="x", expand=True)
            label(info, t("oc_" + profile), 12, TEXT, True).pack(anchor="w")
            label(info, t(f"oc_{profile}_desc"), 10, MUTED, wrap=560).pack(anchor="w")
            if support.get(kind):
                button(card, "▶", lambda p=profile: self.run_oc(p), True, state).pack(side="right")
            else:
                label(card, t("unsupported"), 10, MUTED).pack(side="right")
        button(body, t("oc_factory"), self.factory, state=state).pack(anchor="w", pady=(14, 0))

    def page_profiles(self, body):
        if not self.api:
            label(body, t("oc_unsupported"), 12, MUTED, wrap=760).pack(anchor="w")
            return
        label(body, t("profile_desc"), 11, MUTED, wrap=760).pack(anchor="w")
        row = tk.Frame(body, bg=BG)
        row.pack(anchor="w", pady=16)
        state = "disabled" if self.busy else "normal"
        button(row, "💾 " + t("profile_save"), self.save_profile, True, state).pack(side="left")
        button(row, "📂 " + t("profile_load"), self.load_profile, state=state).pack(side="left", padx=10)

    def page_bios(self, body):
        label(body, t("bios_desc"), 11, MUTED, wrap=760).pack(anchor="w")
        for key, cid, feature in (("xmp", "ram_xmp", "xmp"), ("sam", "amd_sam", "sam")):
            card = tk.Frame(body, bg=PANEL, padx=16, pady=12)
            card.pack(fill="x", pady=6)
            res = self.engine.results.get(cid)
            head = tk.Frame(card, bg=PANEL)
            head.pack(fill="x")
            if res:
                icon, color = STATUS_STYLE[res.status]
                tk.Label(head, text=icon, fg=color, bg=PANEL, font=(FONT, 13, "bold")).pack(side="left")
            label(head, t(key), 12, TEXT, True).pack(side="left", padx=6)
            label(card, bios_steps(self.hw.board_vendor, feature), 10, MUTED, wrap=740).pack(anchor="w", pady=(6, 0))
        button(body, "⟳ " + t("bios_reboot"), self.bios_reboot, True).pack(anchor="w", pady=16)

    # ---------- eylemler ----------
    def _confirm_apply(self, ids):
        checks = [self.engine.checks[i] for i in ids]
        if not checks:
            messagebox.showinfo("TurboTune", t("nothing"))
            return False
        msg = t("confirm_apply", items="\n".join("• " + c.title for c in checks if c.reversible))
        irreversible = [c.title for c in checks if not c.reversible]
        if irreversible:
            msg += t("confirm_irreversible", items=", ".join(irreversible))
        return messagebox.askyesno(t("confirm_title"), msg)

    def _apply(self, ids):
        if not self._confirm_apply(ids):
            return

        def work():
            messages = self.engine.apply(ids)
            self.engine.scan_all()
            return messages

        self.run_bg(work, self._show_messages, t("working"))

    def _show_messages(self, messages):
        self.reset_selection()
        self.render()
        if messages:
            lines = [f"{self.engine.checks[i].title}: {m}" for i, m in messages.items()]
            messagebox.showinfo(t("done"), "\n".join(lines))

    def apply_all(self):
        self._apply(self.engine.auto_ids())

    def apply_selected(self):
        self._apply([cid for cid, var in self.selection.items() if var.get()])

    def revert_all(self):
        def work():
            messages = self.engine.revert_all()
            self.engine.scan_all()
            return messages

        self.run_bg(work, self._show_messages, t("working"))

    def unlock_oc(self):
        self.oc_unlocked = True
        self.render()

    def run_oc(self, profile):
        if not messagebox.askyesno(t("confirm_title"), t("oc_" + profile) + "\n\n" + t("oc_warning")):
            return
        def work():
            apply_oc(self.api, profile)
            return oc_state(self.api)

        self.run_bg(work, self._oc_done, t("working"))

    def factory(self):
        def work():
            reset_oc(self.api)
            return oc_state(self.api)

        self.run_bg(work, self._oc_done, t("working"))

    def _oc_done(self, state):
        self.oc = state
        self.render()

    def save_profile(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            initialfile="turbotune-profil.json",
            filetypes=[("TurboTune", "*.json")],
        )
        if not path:
            return

        def work():
            save(path, snapshot(self.api))
            return path

        self.run_bg(work, lambda p: (self.render(), messagebox.showinfo(t("done"), t("profile_saved", path=p))), t("working"))

    def load_profile(self):
        path = filedialog.askopenfilename(filetypes=[("TurboTune", "*.json")])
        if not path:
            return
        try:
            data = load(path)
        except ValueError as exc:
            messagebox.showerror("TurboTune", str(exc))
            return
        if not messagebox.askyesno(t("confirm_title"), f"{path}\n\n{data.get('gpu', '')}"):
            return

        def work():
            # Önce mevcut ayarları otomatik yedekle
            before = Path(os.environ.get("LOCALAPPDATA", ".")) / "TurboTune" / "profil-yuklemeden-once.json"
            before.parent.mkdir(parents=True, exist_ok=True)
            save(before, snapshot(self.api))
            return apply_profile(self.api, data), before

        def done(result):
            warnings, before = result
            self.rescan()
            text = t("profile_loaded") + f"\n\n(Önceki ayarların yedeği: {before})"
            if warnings:
                text += "\n\n" + "\n".join("⚠ " + w for w in warnings)
            messagebox.showinfo(t("done"), text)

        self.run_bg(work, done, t("working"))

    def bios_reboot(self):
        if messagebox.askyesno(t("confirm_title"), t("bios_confirm")):
            BiosRebootAction().run(self.system)


def main():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    root = tk.Tk()
    App(root)
    root.mainloop()
