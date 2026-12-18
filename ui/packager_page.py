"""
UniBox .ubox Packager — Build Single-File Portable Game & App Packages!
"""
import os
import threading
import customtkinter as ctk
from tkinter import filedialog

from ui.theme import COLORS, DIM, FONTS
from core.ubox_format import create_ubox_package


class PackagerPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.source_path = ""
        self.entrypoint = ""
        self._build()

    def _build(self):
        sc = ctk.CTkScrollableFrame(self, fg_color="transparent")
        sc.pack(fill="both", expand=True, padx=22, pady=20)

        ctk.CTkLabel(sc, text="Universal .ubox Packager", font=FONTS["heading_lg"],
                     text_color=COLORS["text_primary"]).pack(anchor="w")
        ctk.CTkLabel(
            sc,
            text="Pack any Windows game folder, Retro ROM, Android APK, or Linux AppImage into a single double-click .ubox file",
            font=FONTS["body_sm"], text_color=COLORS["text_secondary"],
        ).pack(anchor="w", pady=(2, 16))

        outer = ctk.CTkFrame(sc, fg_color=COLORS["bg_card"], corner_radius=DIM["card_r"],
                             border_width=1, border_color=COLORS["border"])
        outer.pack(fill="x")
        c = ctk.CTkFrame(outer, fg_color="transparent")
        c.pack(fill="x", padx=20, pady=20)

        # App Name
        ctk.CTkLabel(c, text="Package Name:", font=FONTS["body_bold"], text_color=COLORS["text_primary"]).pack(anchor="w")
        self.name_entry = ctk.CTkEntry(c, placeholder_text="e.g. GTA San Andreas", height=36,
                                       fg_color=COLORS["bg_input"], border_color=COLORS["border"])
        self.name_entry.pack(fill="x", pady=(4, 12))

        # Type
        ctk.CTkLabel(c, text="Platform Type:", font=FONTS["body_bold"], text_color=COLORS["text_primary"]).pack(anchor="w")
        self.kind_menu = ctk.CTkOptionMenu(
            c, values=["windows", "retro", "android", "linux"],
            fg_color=COLORS["bg_input"], button_color=COLORS["accent"], text_color=COLORS["text_primary"]
        )
        self.kind_menu.set("windows")
        self.kind_menu.pack(anchor="w", pady=(4, 12))

        # Source Picker
        srow = ctk.CTkFrame(c, fg_color="transparent")
        srow.pack(fill="x", pady=(0, 8))
        ctk.CTkButton(srow, text="📁 Choose Game Folder", height=36, fg_color=COLORS["accent"],
                      font=FONTS["body_bold"], command=self._pick_folder).pack(side="left")
        ctk.CTkButton(srow, text="📄 Choose Single File", height=36, fg_color=COLORS["indigo"],
                      font=FONTS["body_bold"], command=self._pick_file).pack(side="left", padx=(8, 0))

        self.src_lbl = ctk.CTkLabel(c, text="No source selected", font=FONTS["body_sm"], text_color=COLORS["text_muted"])
        self.src_lbl.pack(anchor="w", pady=(0, 8))

        # Entrypoint inside folder
        ctk.CTkLabel(c, text="Main Executable / ROM inside Folder (if folder picked):", font=FONTS["body_sm_bold"],
                     text_color=COLORS["text_secondary"]).pack(anchor="w")
        erow = ctk.CTkFrame(c, fg_color="transparent")
        erow.pack(fill="x", pady=(4, 12))
        self.entry_box = ctk.CTkEntry(erow, placeholder_text="e.g. gta_sa.exe", height=34,
                                      fg_color=COLORS["bg_input"], border_color=COLORS["border"])
        self.entry_box.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(erow, text="Browse", width=80, height=34, fg_color="#475569",
                      command=self._pick_entry).pack(side="left", padx=(8, 0))

        # Tweaks Checkbox
        self.mesa_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            c, text="Include Core 2 Duo Mesa & Low-Latency Performance Tweaks",
            variable=self.mesa_var, font=FONTS["body_sm"], text_color=COLORS["text_primary"],
            fg_color=COLORS["accent"],
        ).pack(anchor="w", pady=(0, 14))

        # Build Button
        self.btn_build = ctk.CTkButton(
            c, text="📦  Build Portable .ubox Package", font=FONTS["body_bold"],
            height=42, corner_radius=8, fg_color=COLORS["success"], hover_color=COLORS["success_hover"],
            command=self._build_ubox,
        )
        self.btn_build.pack(anchor="w")

        self.out_lbl = ctk.CTkLabel(c, text="", font=FONTS["body_sm"], text_color=COLORS["text_secondary"])
        self.out_lbl.pack(anchor="w", pady=(10, 0))

    def _pick_folder(self):
        d = filedialog.askdirectory(title="Select Game / App Folder")
        if d:
            self.source_path = d
            self.src_lbl.configure(text=f"Folder: {d}", text_color=COLORS["text_primary"])
            if not self.name_entry.get().strip():
                self.name_entry.insert(0, os.path.basename(d))

    def _pick_file(self):
        f = filedialog.askopenfilename(title="Select Single Game / App File")
        if f:
            self.source_path = f
            self.src_lbl.configure(text=f"File: {f}", text_color=COLORS["text_primary"])
            self.entry_box.delete(0, "end")
            self.entry_box.insert(0, os.path.basename(f))
            if not self.name_entry.get().strip():
                self.name_entry.insert(0, os.path.splitext(os.path.basename(f))[0])

    def _pick_entry(self):
        init = self.source_path if os.path.isdir(self.source_path) else os.path.expanduser("~")
        f = filedialog.askopenfilename(title="Pick Main .exe / ROM inside Folder", initialdir=init)
        if f and self.source_path and os.path.isdir(self.source_path):
            rel = os.path.relpath(f, self.source_path)
            self.entry_box.delete(0, "end")
            self.entry_box.insert(0, rel)

    def _build_ubox(self):
        if not self.source_path:
            self.out_lbl.configure(text="❌ Select a game folder or file first.", text_color=COLORS["error"])
            return
        name = self.name_entry.get().strip() or os.path.basename(self.source_path)
        out = filedialog.asksaveasfilename(
            title="Save .ubox Package",
            initialfile=f"{name}.ubox",
            defaultextension=".ubox",
            filetypes=[("UniBox Package", "*.ubox")],
        )
        if not out:
            return

        kind = self.kind_menu.get()
        entry = self.entry_box.get().strip()
        mesa = self.mesa_var.get()

        self.btn_build.configure(text="⏳ Packaging...", state="disabled")
        self.out_lbl.configure(text="Compressing into portable .ubox container...", text_color=COLORS["text_secondary"])

        def _do():
            ok, msg = create_ubox_package(self.source_path, out, name, kind, entry, mesa_tweaks=mesa)
            self.after(0, lambda: (
                self.btn_build.configure(text="📦  Build Portable .ubox Package", state="normal"),
                self.out_lbl.configure(
                    text=f"✅ Package Ready: {msg} (Double-click anywhere in Linux to play!)" if ok else f"❌ {msg}",
                    text_color=COLORS["success"] if ok else COLORS["error"],
                ),
                self.app.config.add_library_item(name, msg, "UBOX") if ok else None,
            ))

        threading.Thread(target=_do, daemon=True).start()
