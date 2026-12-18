"""
UniBox Multi-Store Hub — Linux Store, Windows Tools, Play Store APKs & Free Games.
"""
import os
import shutil
import subprocess
import customtkinter as ctk
from tkinter import filedialog

from ui.theme import COLORS, DIM, FONTS
from core.store_catalog import STORE_ITEMS, run_store_item
from core.system_boost import open_in_terminal


class StorePage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.active_cat = list(STORE_ITEMS.keys())[0]
        self.cat_buttons = {}
        self._build()

    def _build(self):
        outer = ctk.CTkFrame(self, fg_color="transparent")
        outer.pack(fill="both", expand=True, padx=22, pady=20)

        hdr = ctk.CTkFrame(outer, fg_color="transparent")
        hdr.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(hdr, text="Multi-Store Hub", font=FONTS["heading_lg"],
                     text_color=COLORS["text_primary"]).pack(side="left")

        ctk.CTkButton(
            hdr, text="📦 Install Local .deb File", font=FONTS["body_sm_bold"],
            height=34, corner_radius=8, fg_color=COLORS["indigo"], hover_color=COLORS["indigo_hover"],
            command=self._install_deb,
        ).pack(side="right")

        # Category Filter Bar
        cat_bar = ctk.CTkFrame(outer, fg_color="transparent")
        cat_bar.pack(fill="x", pady=(0, 12))
        for cat in STORE_ITEMS.keys():
            b = ctk.CTkButton(
                cat_bar, text=cat, font=FONTS["body_sm_bold"], height=34, corner_radius=8,
                command=lambda c=cat: self._switch_cat(c),
            )
            b.pack(side="left", padx=(0, 8))
            self.cat_buttons[cat] = b

        self.status_lbl = ctk.CTkLabel(outer, text="", font=FONTS["body_sm"], text_color=COLORS["text_secondary"])
        self.status_lbl.pack(anchor="w", pady=(0, 6))

        self.list_frame = ctk.CTkScrollableFrame(outer, fg_color="transparent")
        self.list_frame.pack(fill="both", expand=True)

        self._switch_cat(self.active_cat)

    def _switch_cat(self, cat):
        self.active_cat = cat
        for name, btn in self.cat_buttons.items():
            if name == cat:
                btn.configure(fg_color=COLORS["accent"], text_color=COLORS["text_white"])
            else:
                btn.configure(fg_color=COLORS["bg_card"], text_color=COLORS["text_primary"],
                              border_width=1, border_color=COLORS["border"])

        for w in self.list_frame.winfo_children():
            w.destroy()

        for item in STORE_ITEMS.get(cat, []):
            card = ctk.CTkFrame(self.list_frame, fg_color=COLORS["bg_card"],
                                corner_radius=DIM["card_r"], border_width=1, border_color=COLORS["border"])
            card.pack(fill="x", pady=(0, 10))
            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(fill="x", padx=16, pady=14)

            left = ctk.CTkFrame(inner, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True)

            title_row = ctk.CTkFrame(left, fg_color="transparent")
            title_row.pack(anchor="w")
            ctk.CTkLabel(title_row, text=item["name"], font=FONTS["heading_sm"],
                         text_color=COLORS["text_primary"]).pack(side="left")
            ctk.CTkLabel(title_row, text=f"  [{item['badge']}]", font=FONTS["caption"],
                         text_color=COLORS["accent"]).pack(side="left")
            ctk.CTkLabel(left, text=item["desc"], font=FONTS["body_sm"],
                         text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(3, 0))

            ctk.CTkButton(
                inner, text="📥 Install / Run", font=FONTS["body_sm_bold"],
                height=34, width=130, corner_radius=8,
                fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
                command=lambda it=item: self._run_item(it),
            ).pack(side="right")

    def _run_item(self, item):
        ok, msg = run_store_item(item)
        self.status_lbl.configure(text=("✅ " if ok else "❌ ") + msg,
                                  text_color=COLORS["success"] if ok else COLORS["error"])

    def _install_deb(self):
        p = filedialog.askopenfilename(title="Select .deb Package", filetypes=[("Debian Package", "*.deb")])
        if not p:
            return
        if shutil.which("gdebi-gtk"):
            subprocess.Popen(["sudo", "gdebi-gtk", p])
            self.status_lbl.configure(text=f"✅ Opened in GDebi: {os.path.basename(p)}", text_color=COLORS["success"])
        else:
            ok, msg = open_in_terminal(f'sudo apt-get update && sudo apt-get install -y "{p}"')
            self.status_lbl.configure(text=("✅ " if ok else "❌ ") + msg)
