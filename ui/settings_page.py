"""
UniBox Settings Page — Emulator RAM/CPU, Graphics Tweaks & Desktop Shortcut Creator.
"""
import os
import subprocess
import customtkinter as ctk

from ui.theme import COLORS, DIM, FONTS
from core.system_boost import sys_ram_mb, sys_cores


class SettingsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self._build()

    def _build(self):
        sc = ctk.CTkScrollableFrame(self, fg_color="transparent")
        sc.pack(fill="both", expand=True, padx=22, pady=20)

        ctk.CTkLabel(sc, text="Settings", font=FONTS["heading_lg"],
                     text_color=COLORS["text_primary"]).pack(anchor="w")
        ctk.CTkLabel(sc, text="Tune Android Emulator resources, graphics flags, and Desktop integration",
                     font=FONTS["body_sm"], text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(2, 16))

        # ── Card 1: Android VM Settings ──
        c1 = self._card(sc, "Android VM Resource Limits")

        r_hdr = ctk.CTkFrame(c1, fg_color="transparent")
        r_hdr.pack(fill="x")
        ctk.CTkLabel(r_hdr, text="RAM Allocation:", font=FONTS["body_bold"], text_color=COLORS["text_primary"]).pack(side="left")
        cur_ram = self.app.config.get("ram_mb", 768)
        self.ram_lbl = ctk.CTkLabel(r_hdr, text=f"{cur_ram} MB", font=FONTS["body_bold"], text_color=COLORS["accent"])
        self.ram_lbl.pack(side="right")

        total = sys_ram_mb()
        mx = max(512, min(total - 512, 4096))
        self.ram_sl = ctk.CTkSlider(
            c1, from_=384, to=mx, number_of_steps=max((mx - 384) // 128, 1),
            command=self._ram_chg, progress_color=COLORS["accent"], button_color=COLORS["accent"],
        )
        self.ram_sl.set(min(cur_ram, mx))
        self.ram_sl.pack(fill="x", pady=(6, 12))

        ctk.CTkLabel(c1, text="CPU Cores:", font=FONTS["body_bold"], text_color=COLORS["text_primary"]).pack(anchor="w")
        cores = [str(i) for i in range(1, sys_cores() + 1)]
        self.cores_menu = ctk.CTkOptionMenu(
            c1, values=cores, command=lambda v: self.app.config.set("cpu_cores", int(v)),
            fg_color=COLORS["bg_input"], button_color=COLORS["accent"], text_color=COLORS["text_primary"],
        )
        cur_c = str(self.app.config.get("cpu_cores", 2))
        self.cores_menu.set(cur_c if cur_c in cores else cores[-1])
        self.cores_menu.pack(anchor="w", pady=(4, 12))

        self.fs_var = ctk.BooleanVar(value=self.app.config.get("fullscreen", False))
        ctk.CTkSwitch(
            c1, text="Start Android Emulator in Fullscreen", font=FONTS["body"],
            variable=self.fs_var, command=lambda: self.app.config.set("fullscreen", self.fs_var.get()),
            progress_color=COLORS["accent"],
        ).pack(anchor="w", pady=(0, 8))

        self.mesa_var = ctk.BooleanVar(value=self.app.config.get("mesa_tweaks", True))
        ctk.CTkSwitch(
            c1, text="Enable Mesa Performance Tweaks for PC Games (mesa_glthread + vblank_mode=0)",
            font=FONTS["body"], variable=self.mesa_var,
            command=lambda: self.app.config.set("mesa_tweaks", self.mesa_var.get()),
            progress_color=COLORS["accent"],
        ).pack(anchor="w")

        # ── Card 2: Desktop Shortcut & .ubox File Association ──
        c2 = self._card(sc, "Desktop Shortcut & .ubox File Integration", top_pad=14)
        ctk.CTkButton(
            c2, text="🖥️  Create Desktop Shortcut & Register .ubox Double-Click",
            height=40, font=FONTS["body_bold"], fg_color=COLORS["accent"],
            command=self._make_shortcut,
        ).pack(anchor="w")

        self.short_lbl = ctk.CTkLabel(c2, text="", font=FONTS["body_sm"], text_color=COLORS["text_secondary"])
        self.short_lbl.pack(anchor="w", pady=(8, 0))

    def _card(self, parent, title, top_pad=0):
        outer = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=DIM["card_r"],
                             border_width=1, border_color=COLORS["border"])
        outer.pack(fill="x", pady=(top_pad, 0))
        inner = ctk.CTkFrame(outer, fg_color="transparent")
        inner.pack(fill="x", padx=DIM["card_pad"], pady=DIM["card_pad"])
        ctk.CTkLabel(inner, text=title, font=FONTS["heading_sm"],
                     text_color=COLORS["text_primary"]).pack(anchor="w", pady=(0, 8))
        return inner

    def _ram_chg(self, v):
        r = max(384, round(int(v) / 128) * 128)
        self.ram_lbl.configure(text=f"{r} MB")
        self.app.config.set("ram_mb", r)

    def _make_shortcut(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        sh = os.path.join(root, "create_shortcut.sh")
        try:
            r = subprocess.run(["bash", sh], capture_output=True, text=True)
            if r.returncode == 0:
                self.short_lbl.configure(text="✅ Desktop icon, Start Menu & .ubox association created!", text_color=COLORS["success"])
            else:
                self.short_lbl.configure(text=f"❌ {r.stderr}", text_color=COLORS["error"])
        except Exception as e:
            self.short_lbl.configure(text=f"❌ {e}", text_color=COLORS["error"])
