"""
UniBox Android Hub — Full Android Emulator (QEMU/KVM), Direct ATL APK Runner, USB scrcpy & ADB Share.
"""
import os
import threading
import requests
import customtkinter as ctk
from tkinter import filedialog

from ui.theme import COLORS, DIM, FONTS
from core.android_runner import ANDROID_VERSIONS, AndroidEngine


class AndroidPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.emu = app.android
        self.emu.on_state_change(self._on_state)
        self._build()

    def _build(self):
        sc = ctk.CTkScrollableFrame(self, fg_color="transparent")
        sc.pack(fill="both", expand=True, padx=22, pady=20)

        ctk.CTkLabel(sc, text="Android & APK Hub", font=FONTS["heading_lg"],
                     text_color=COLORS["text_primary"]).pack(anchor="w")
        ctk.CTkLabel(sc, text="Run Android APKs via Emulator (QEMU), Direct Runner (ATL), or USB Phone (scrcpy)",
                     font=FONTS["body_sm"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(2, 14))

        # ── Card 1: Android Emulator Controls ──
        c1 = self._card(sc, "Android x86 Emulator Controls")
        self.lbl_state = ctk.CTkLabel(c1, text="● Emulator Stopped", font=FONTS["body_bold"],
                                      text_color=COLORS["text_secondary"])
        self.lbl_state.pack(anchor="w", pady=(0, 10))

        brow = ctk.CTkFrame(c1, fg_color="transparent")
        brow.pack(fill="x")
        self.btn_start = ctk.CTkButton(brow, text="▶  Start Android", font=FONTS["body_bold"],
                                       height=38, corner_radius=8, fg_color=COLORS["accent"],
                                       hover_color=COLORS["accent_hover"], command=self._start_vm)
        self.btn_start.pack(side="left")

        self.btn_stop = ctk.CTkButton(brow, text="■  Stop", font=FONTS["body_bold"],
                                      height=38, corner_radius=8, fg_color=COLORS["error"],
                                      hover_color=COLORS["error_hover"], state="disabled", command=self.emu.stop)
        self.btn_stop.pack(side="left", padx=(8, 0))

        self.btn_install = ctk.CTkButton(brow, text="💿  Install Mode (ISO)", font=FONTS["body_bold"],
                                         height=38, corner_radius=8, fg_color=COLORS["warning"],
                                         hover_color=COLORS["warning_hover"], command=self._install_vm)
        self.btn_install.pack(side="left", padx=(8, 0))

        ctk.CTkButton(brow, text="📱  USB Phone (scrcpy)", font=FONTS["body_bold"],
                      height=38, corner_radius=8, fg_color=COLORS["success"],
                      hover_color=COLORS["success_hover"], command=self._usb_scrcpy).pack(side="right")

        # Tip box for Intel GMA black screen fix
        tip = ctk.CTkFrame(c1, fg_color=COLORS["info_bg"], corner_radius=8)
        tip.pack(fill="x", pady=(12, 0))
        ctk.CTkLabel(
            tip,
            text=(
                "💡 Core 2 Duo Tip: Android 4.4 KitKat boots cleanly without black screen.\n"
                "    If Android 7.1 shows black screen after install, press 'e' at GRUB & append:  nomodeset xforcevesa HWACCEL=0"
            ),
            font=FONTS["caption"], text_color=COLORS["info"], justify="left",
        ).pack(anchor="w", padx=12, pady=8)

        # ── Card 2: ISO Downloader & Disk ──
        c2 = self._card(sc, "Android Image (SourceForge) & Virtual Disk", top_pad=14)
        self.ver_menu = ctk.CTkOptionMenu(
            c2, values=list(ANDROID_VERSIONS.keys()), command=self._ver_chg,
            fg_color=COLORS["bg_input"], button_color=COLORS["accent"], text_color=COLORS["text_primary"]
        )
        self.ver_menu.set(self.app.config.get("android_version", "Android 4.4 KitKat (Fastest)"))
        self.ver_menu.pack(anchor="w", pady=(0, 8))

        drow = ctk.CTkFrame(c2, fg_color="transparent")
        drow.pack(fill="x")
        self.dl_btn = ctk.CTkButton(drow, text="📥  Download Android ISO", font=FONTS["body_bold"],
                                    height=36, fg_color=COLORS["accent"], command=self._dl_iso)
        self.dl_btn.pack(side="left")

        ctk.CTkButton(drow, text="📂  Select Existing ISO", font=FONTS["body_bold"],
                      height=36, fg_color=COLORS["indigo"], command=self._pick_iso).pack(side="left", padx=(8, 0))

        ctk.CTkButton(drow, text="💽  Create 8GB Disk", font=FONTS["body_bold"],
                      height=36, fg_color="#475569", command=self._mk_disk).pack(side="left", padx=(8, 0))

        self.prog_bar = ctk.CTkProgressBar(c2, progress_color=COLORS["accent"])
        self.prog_bar.set(0)
        self.prog_bar.pack(fill="x", pady=(10, 4))
        self.iso_lbl = ctk.CTkLabel(c2, text="", font=FONTS["caption"], text_color=COLORS["text_secondary"])
        self.iso_lbl.pack(anchor="w")

        # ── Card 3: APK Runner & App Share (ATL + ADB) ──
        c3 = self._card(sc, "APK Runner & App Share (No-VM ATL + ADB)", top_pad=14)
        arow = ctk.CTkFrame(c3, fg_color="transparent")
        arow.pack(fill="x")

        ctk.CTkButton(arow, text="⚡  Run APK Direct (ATL No-VM)", font=FONTS["body_bold"],
                      height=36, fg_color=COLORS["indigo"], command=self._run_atl).pack(side="left")
        ctk.CTkButton(arow, text="📲  Install APK into Android (ADB)", font=FONTS["body_bold"],
                      height=36, fg_color=COLORS["success"], command=self._install_adb_apk).pack(side="left", padx=(8, 0))
        ctk.CTkButton(arow, text="🔗  Connect ADB", font=FONTS["body_bold"],
                      height=36, fg_color=COLORS["accent"], command=self._connect_adb).pack(side="left", padx=(8, 0))
        ctk.CTkButton(arow, text="📤  Extract/Share Apps", font=FONTS["body_bold"],
                      height=36, fg_color="#475569", command=self._load_apps).pack(side="right")

        self.apk_lbl = ctk.CTkLabel(c3, text="", font=FONTS["body_sm"], text_color=COLORS["text_secondary"])
        self.apk_lbl.pack(anchor="w", pady=(8, 4))

        self.apps_frame = ctk.CTkFrame(c3, fg_color=COLORS["bg_input"], corner_radius=8)
        self.apps_frame.pack(fill="x")

    def _card(self, parent, title, top_pad=0):
        outer = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=DIM["card_r"],
                             border_width=1, border_color=COLORS["border"])
        outer.pack(fill="x", pady=(top_pad, 0))
        inner = ctk.CTkFrame(outer, fg_color="transparent")
        inner.pack(fill="x", padx=DIM["card_pad"], pady=DIM["card_pad"])
        ctk.CTkLabel(inner, text=title, font=FONTS["heading_sm"],
                     text_color=COLORS["text_primary"]).pack(anchor="w", pady=(0, 8))
        return inner

    def _ver_chg(self, v):
        self.app.config.set("android_version", v)

    def _start_vm(self):
        self.emu.start(install_mode=False)

    def _install_vm(self):
        self.emu.start(install_mode=True)

    def _usb_scrcpy(self):
        ok, msg = AndroidEngine.launch_usb_scrcpy()
        self.apk_lbl.configure(text=("✅ " if ok else "❌ ") + msg,
                               text_color=COLORS["success"] if ok else COLORS["error"])

    def _on_state(self, state, err):
        self.after(0, lambda: self._apply_state(state, err))

    def _apply_state(self, state, err):
        labels = {
            "stopped":    ("● Emulator Stopped", COLORS["text_secondary"]),
            "starting":   ("● Starting QEMU...", COLORS["warning"]),
            "installing": ("● Install Mode Active", COLORS["info"]),
            "running":    ("● Emulator Running ✓", COLORS["success"]),
            "stopping":   ("● Stopping...", COLORS["warning"]),
            "error":      (f"● Error: {err}", COLORS["error"]),
        }
        txt, col = labels.get(state, ("● Unknown", COLORS["text_secondary"]))
        self.lbl_state.configure(text=txt, text_color=col)
        active = state in ("running", "starting", "installing")
        self.btn_start.configure(state="disabled" if active else "normal")
        self.btn_install.configure(state="disabled" if active else "normal")
        self.btn_stop.configure(state="normal" if active else "disabled")

    def _dl_iso(self):
        ver = self.ver_menu.get()
        info = ANDROID_VERSIONS.get(ver)
        if not info:
            return
        dest = os.path.join(self.app.config.get("data_dir"), info["file"])
        if os.path.exists(dest):
            self.app.config.set("iso_path", dest)
            self.iso_lbl.configure(text=f"✅ ISO already ready: {info['file']}", text_color=COLORS["success"])
            return

        self.dl_btn.configure(text="⏳ Downloading...", state="disabled")
        self.iso_lbl.configure(text=f"Downloading {info['file']} from SourceForge...")

        def _dl():
            try:
                r = requests.get(info["url"], stream=True, timeout=30)
                r.raise_for_status()
                total = int(r.headers.get("content-length", 0))
                got = 0
                with open(dest, "wb") as f:
                    for chunk in r.iter_content(65536):
                        f.write(chunk)
                        got += len(chunk)
                        if total:
                            prog = got / total
                            self.after(0, lambda p=prog, g=got, t=total: (
                                self.prog_bar.set(p),
                                self.iso_lbl.configure(text=f"Downloaded {g // (1024*1024)} MB / {t // (1024*1024)} MB")
                            ))
                self.after(0, lambda: (
                    self.app.config.set("iso_path", dest),
                    self.dl_btn.configure(text="📥  Download Android ISO", state="normal"),
                    self.prog_bar.set(1.0),
                    self.iso_lbl.configure(text=f"✅ Downloaded: {info['file']}", text_color=COLORS["success"]),
                ))
            except Exception as e:
                self.after(0, lambda err=str(e): (
                    self.dl_btn.configure(text="📥  Download Android ISO", state="normal"),
                    self.iso_lbl.configure(text=f"❌ Failed: {err}", text_color=COLORS["error"]),
                ))

        threading.Thread(target=_dl, daemon=True).start()

    def _pick_iso(self):
        p = filedialog.askopenfilename(title="Select Android ISO", filetypes=[("ISO Files", "*.iso")])
        if p:
            self.app.config.set("iso_path", p)
            self.prog_bar.set(1.0)
            self.iso_lbl.configure(text=f"✅ Selected ISO: {os.path.basename(p)}", text_color=COLORS["success"])

    def _mk_disk(self):
        try:
            p = self.emu.create_disk()
            self.iso_lbl.configure(text=f"✅ Created 8GB disk: {os.path.basename(p)}", text_color=COLORS["success"])
        except Exception as e:
            self.iso_lbl.configure(text=f"❌ {e}", text_color=COLORS["error"])

    def _run_atl(self):
        p = filedialog.askopenfilename(title="Select APK for Direct ATL Runner", filetypes=[("APK Files", "*.apk")])
        if not p:
            return
        ok, msg = AndroidEngine.run_apk_direct_atl(p)
        self.apk_lbl.configure(text=("✅ " if ok else "❌ ") + msg,
                               text_color=COLORS["success"] if ok else COLORS["error"])

    def _connect_adb(self):
        def _do():
            ok, msg = AndroidEngine.adb_connect_vm()
            self.after(0, lambda: self.apk_lbl.configure(
                text=("✅ ADB: " if ok else "❌ ADB: ") + msg,
                text_color=COLORS["success"] if ok else COLORS["error"],
            ))
        threading.Thread(target=_do, daemon=True).start()

    def _install_adb_apk(self):
        p = filedialog.askopenfilename(title="Select APK to Install via ADB", filetypes=[("APK Files", "*.apk")])
        if not p:
            return
        self.apk_lbl.configure(text=f"Installing {os.path.basename(p)} via ADB...", text_color=COLORS["text_secondary"])

        def _do():
            ok, msg = AndroidEngine.adb_install_apk(p)
            self.after(0, lambda: self.apk_lbl.configure(
                text=("✅ Installed: " if ok else "❌ Error: ") + msg,
                text_color=COLORS["success"] if ok else COLORS["error"],
            ))
        threading.Thread(target=_do, daemon=True).start()

    def _load_apps(self):
        def _do():
            pkgs = AndroidEngine.adb_list_apps()
            self.after(0, lambda: self._render_pkgs(pkgs))
        threading.Thread(target=_do, daemon=True).start()

    def _render_pkgs(self, pkgs):
        for w in self.apps_frame.winfo_children():
            w.destroy()
        if not pkgs:
            ctk.CTkLabel(self.apps_frame, text="Connect ADB to running Android (or USB phone) to extract/share APKs.",
                         font=FONTS["caption"], text_color=COLORS["text_muted"]).pack(padx=12, pady=12)
            return
        for pkg in pkgs:
            r = ctk.CTkFrame(self.apps_frame, fg_color="transparent")
            r.pack(fill="x", padx=10, pady=3)
            ctk.CTkLabel(r, text=pkg, font=FONTS["body_sm_bold"], text_color=COLORS["text_primary"]).pack(side="left")
            ctk.CTkButton(
                r, text="📤 Extract APK", height=26, width=110, font=FONTS["caption"],
                fg_color=COLORS["accent"], command=lambda p=pkg: self._extract(p),
            ).pack(side="right")

    def _extract(self, pkg):
        def _do():
            ok, msg = AndroidEngine.adb_extract_apk(pkg)
            self.after(0, lambda: self.apk_lbl.configure(
                text=("✅ Saved APK: " if ok else "❌ ") + msg,
                text_color=COLORS["success"] if ok else COLORS["error"],
            ))
        threading.Thread(target=_do, daemon=True).start()
