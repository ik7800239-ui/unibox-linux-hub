"""
UniBox Home Page — Universal Runner, Quick Apps & Saved Game Library.
"""
import os
import subprocess
import shutil
import customtkinter as ctk
from tkinter import filedialog

from ui.theme import COLORS, DIM, FONTS
from core.system_boost import get_memory_stats, check_mitigations_off
from core.store_catalog import launch_web_app
from core.ubox_format import launch_any_file
from core.retro_runner import launch_rom


class HomePage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self._build()
        self._refresh_stats()
        self._render_library()

    def _build(self):
        sc = ctk.CTkScrollableFrame(self, fg_color="transparent")
        sc.pack(fill="both", expand=True, padx=22, pady=20)

        # Header + System Strip
        top = ctk.CTkFrame(sc, fg_color="transparent")
        top.pack(fill="x", pady=(0, 14))
        ctk.CTkLabel(top, text="Home & Universal Library", font=FONTS["heading_lg"],
                     text_color=COLORS["text_primary"]).pack(side="left")
        self.sys_badge = ctk.CTkLabel(top, text="Checking RAM...", font=FONTS["body_sm_bold"],
                                      text_color=COLORS["accent"])
        self.sys_badge.pack(side="right")

        # ── Card 1: Universal File Runner ──
        c_run = self._card(sc, "Universal Runner — Open Any Game or App Format")
        ctk.CTkLabel(
            c_run,
            text="Pick any .ubox, Windows (.exe), Android (.apk), Retro ROM (.gba/.nes/.iso), or Linux (.AppImage / .deb) file:",
            font=FONTS["body_sm"], text_color=COLORS["text_secondary"],
        ).pack(anchor="w", pady=(0, 10))

        btn_row = ctk.CTkFrame(c_run, fg_color="transparent")
        btn_row.pack(fill="x")

        ctk.CTkButton(
            btn_row, text="▶  Pick & Run Any File", font=FONTS["body_bold"],
            height=DIM["btn_h"], corner_radius=DIM["btn_r"],
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            command=self._pick_and_run,
        ).pack(side="left")

        ctk.CTkButton(
            btn_row, text="➕  Add to Library", font=FONTS["body_bold"],
            height=DIM["btn_h"], corner_radius=DIM["btn_r"],
            fg_color=COLORS["indigo"], hover_color=COLORS["indigo_hover"],
            command=self._add_to_library,
        ).pack(side="left", padx=(8, 0))

        ctk.CTkButton(
            btn_row, text="🛍️  Open Multi-Store", font=FONTS["body_bold"],
            height=DIM["btn_h"], corner_radius=DIM["btn_r"],
            fg_color=COLORS["success"], hover_color=COLORS["success_hover"],
            command=lambda: self.app.show_page("store"),
        ).pack(side="right")

        self.run_status = ctk.CTkLabel(c_run, text="", font=FONTS["body_sm"], text_color=COLORS["text_secondary"])
        self.run_status.pack(anchor="w", pady=(8, 0))

        # ── Card 2: Quick Desktop Essentials ──
        c_quick = self._card(sc, "Quick Launch Essentials", top_pad=14)
        qgrid = ctk.CTkFrame(c_quick, fg_color="transparent")
        qgrid.pack(fill="x")
        for col in range(3):
            qgrid.grid_columnconfigure(col, weight=1)

        quick_items = [
            ("🌐  Google Chrome", lambda: self._launch_browser(), COLORS["accent"]),
            ("▶️  YouTube", lambda: self._launch_youtube(), COLORS["error"]),
            ("💬  WhatsApp", lambda: self._set_msg(launch_web_app("WhatsApp", "https://web.whatsapp.com")), COLORS["success"]),
            ("📱  Android Hub", lambda: self.app.show_page("android"), COLORS["indigo"]),
            ("🕹️  RetroArch (60 FPS)", lambda: self._set_msg(launch_rom(None)), COLORS["info"]),
            ("📁  File Manager", lambda: self._open_fm(), "#475569"),
        ]
        for idx, (label, fn, col_hex) in enumerate(quick_items):
            r, c = divmod(idx, 3)
            ctk.CTkButton(
                qgrid, text=label, font=FONTS["body_bold"], height=38, corner_radius=8,
                fg_color=col_hex, command=fn,
            ).grid(row=r, column=c, sticky="ew", padx=4, pady=4)

        # ── Card 3: My Game & App Library ──
        c_lib = self._card(sc, "My Games & Apps Library", top_pad=14)
        self.lib_frame = ctk.CTkFrame(c_lib, fg_color=COLORS["bg_input"], corner_radius=8)
        self.lib_frame.pack(fill="x")

    def _card(self, parent, title, top_pad=0):
        outer = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=DIM["card_r"],
                             border_width=1, border_color=COLORS["border"])
        outer.pack(fill="x", pady=(top_pad, 0))
        inner = ctk.CTkFrame(outer, fg_color="transparent")
        inner.pack(fill="x", padx=DIM["card_pad"], pady=DIM["card_pad"])
        ctk.CTkLabel(inner, text=title, font=FONTS["heading_sm"],
                     text_color=COLORS["text_primary"]).pack(anchor="w", pady=(0, 8))
        return inner

    def _refresh_stats(self):
        m = get_memory_stats()
        used = max(0, m["mem_total"] - m["mem_avail"])
        mit = "CPU Boost ON ✓" if check_mitigations_off() else "Normal Boot"
        self.sys_badge.configure(
            text=f"RAM: {used}/{m['mem_total']} MB  •  Swap/zRAM: {m['swap_total']} MB  •  {mit}"
        )

    def _set_msg(self, res):
        ok, msg = res
        self.run_status.configure(text=("✅ " if ok else "❌ ") + msg,
                                  text_color=COLORS["success"] if ok else COLORS["error"])

    def _pick_file(self, title):
        return filedialog.askopenfilename(
            title=title,
            filetypes=[
                ("All Supported", "*.ubox *.UBOX *.exe *.EXE *.apk *.APK *.gba *.nes *.sfc *.iso *.bin *.AppImage *.deb *.sh"),
                ("Universal .ubox", "*.ubox *.UBOX"),
                ("Windows Games (.exe)", "*.exe *.EXE"),
                ("Android (.apk)", "*.apk *.APK"),
                ("Retro ROMs", "*.gba *.GBA *.nes *.NES *.sfc *.smc *.bin *.iso *.n64 *.zip"),
                ("Linux AppImage / DEB", "*.AppImage *.deb"),
                ("All Files", "*.*"),
            ],
        )

    def _pick_and_run(self):
        p = self._pick_file("Select Game or App to Run")
        if not p:
            return
        ext = os.path.splitext(p)[1].lower().lstrip(".") or "app"
        self.app.config.add_library_item(os.path.basename(p), p, ext.upper())
        self._render_library()
        self._set_msg(launch_any_file(p, mesa_tweaks=self.app.config.get("mesa_tweaks", True)))

    def _add_to_library(self):
        p = self._pick_file("Add Game or App to Library")
        if not p:
            return
        ext = os.path.splitext(p)[1].lower().lstrip(".") or "app"
        self.app.config.add_library_item(os.path.basename(p), p, ext.upper())
        self._render_library()
        self._set_msg((True, f"Added to library: {os.path.basename(p)}"))

    def _render_library(self):
        for w in self.lib_frame.winfo_children():
            w.destroy()
        items = self.app.config.get("library", [])
        if not items:
            ctk.CTkLabel(
                self.lib_frame,
                text="Library is empty. Click 'Pick & Run Any File' or 'Add to Library' to pin your games here.",
                font=FONTS["body_sm"], text_color=COLORS["text_muted"],
            ).pack(padx=14, pady=14)
            return

        for it in items:
            row = ctk.CTkFrame(self.lib_frame, fg_color="transparent")
            row.pack(fill="x", padx=10, pady=5)
            ctk.CTkLabel(row, text=f"[{it.get('kind', 'APP')}]", font=FONTS["mono_sm"],
                         text_color=COLORS["accent"], width=70, anchor="w").pack(side="left")
            ctk.CTkLabel(row, text=it.get("name", "App"), font=FONTS["body_bold"],
                         text_color=COLORS["text_primary"]).pack(side="left", padx=(6, 0))

            p = it.get("path", "")
            ctk.CTkButton(
                row, text="🗑️", width=32, height=28, fg_color=COLORS["error"],
                hover_color=COLORS["error_hover"], font=FONTS["caption"],
                command=lambda path=p: (self.app.config.remove_library_item(path), self._render_library()),
            ).pack(side="right", padx=(4, 0))
            ctk.CTkButton(
                row, text="▶ Launch", width=84, height=28, fg_color=COLORS["success"],
                hover_color=COLORS["success_hover"], font=FONTS["caption"],
                command=lambda path=p: self._set_msg(launch_any_file(path, mesa_tweaks=self.app.config.get("mesa_tweaks", True))),
            ).pack(side="right")

    def _launch_browser(self):
        for b in ("google-chrome", "chromium", "firefox-esr"):
            if shutil.which(b):
                subprocess.Popen([b])
                self._set_msg((True, f"Opened {b}"))
                return
        self._set_msg((False, "No browser installed yet — install Google Chrome from Multi-Store."))

    def _launch_youtube(self):
        if shutil.which("freetube"):
            subprocess.Popen(["freetube"])
            self._set_msg((True, "Opened FreeTube (Ad-Free YouTube)"))
        else:
            self._set_msg(launch_web_app("YouTube", "https://www.youtube.com"))

    def _open_fm(self):
        for fm in ("spacefm", "pcmanfm", "thunar", "xdg-open"):
            if shutil.which(fm):
                subprocess.Popen([fm, os.path.expanduser("~")])
                return
        self._set_msg((False, "No file manager found."))
